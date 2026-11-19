"""Build cosine prototype heads and calibrate by leaving each reference photo out."""

import argparse
import json
from pathlib import Path

import numpy as np

from ml.bite_vision.embed import file_hash, validate_labels
from ml.bite_vision.evaluate import (
    calibrate_threshold,
    classification_metrics,
    rejection_metrics,
)
from ml.bite_vision.train_head import softmax

# Cosine logits span only [-1, 1]; unscaled softmax over many dishes stays near uniform
# (about 4% top confidence for 40 dishes), so the reject threshold cannot separate.
# 1/temperature, as in cosine-softmax/prototypical classifiers.
SCALE = 20.0


def normalize(x):
    x = np.asarray(x, dtype=np.float64)
    if (x.ndim != 2 or not all(x.shape) or not np.isfinite(x).all()):
        raise ValueError("Provide nonempty finite embedding rows")
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    if not np.isfinite(norms).all() or np.any(norms <= 1e-12):
        raise ValueError("Cannot normalize zero or degenerate embeddings/prototypes")
    return x / norms


def build_prototypes(x, y, classes):
    x, y = normalize(x), np.asarray(y)
    if (y.shape != (len(x),) or not np.issubdtype(y.dtype, np.integer)
            or classes < 2 or set(y.tolist()) != set(range(classes))):
        raise ValueError("Provide integer targets containing every class (at least two classes)")
    means = np.array([x[y == index].mean(axis=0) for index in range(classes)])
    return SCALE * normalize(means).T, np.zeros(classes, dtype=np.float64)


def leave_one_out(x, y, classes):
    x, y = normalize(x), np.asarray(y)
    build_prototypes(x, y, classes)
    if np.any(np.bincount(y, minlength=classes) < 2):
        raise ValueError("Leave-one-out calibration needs at least two photos per dish")
    probabilities = []
    for index in range(len(x)):
        retained = np.arange(len(x)) != index
        w, b = build_prototypes(x[retained], y[retained], classes)
        probabilities.append(softmax(x[index:index + 1] @ w + b)[0])
    return np.asarray(probabilities)


def prototype_artifacts(embeddings: Path, output: Path, metrics_path: Path):
    if len({path.resolve() for path in (embeddings, output, metrics_path)}) != 3:
        raise ValueError("Embeddings, head and metrics need distinct paths")
    if output.suffix != ".npz":
        raise ValueError("Prototype head output must have a .npz suffix")
    if output.exists() or metrics_path.exists():
        raise ValueError("Choose new head and metrics paths for each prototype release")
    with np.load(embeddings, allow_pickle=False) as data:
        labels = [{"label": str(label), "dish_id": int(identifier)}
                  for label, identifier in zip(data["labels"], data["dish_ids"], strict=True)]
        validate_labels(labels)
        x, y = normalize(data["x"]), data["y"]
        if (y.shape != (len(x),) or not np.issubdtype(y.dtype, np.integer)
                or np.any(y < -1) or np.any(y >= len(labels))):
            raise ValueError("Provide integer known targets or -1 for unknown images")
        known = y >= 0
        w, b = build_prototypes(x[known], y[known], len(labels))
        loo = leave_one_out(x[known], y[known], len(labels))
        unknown = softmax(x[~known] @ w + b) if (~known).any() else None
        threshold = calibrate_threshold(loo, y[known], unknown)
        # Avoid a zero threshold when all LOO predictions are correct.
        threshold = max(threshold, float((1 / len(labels) + loo.max(axis=1).min()) / 2))
        probabilities = loo if unknown is None else np.concatenate([loo, unknown])
        targets = y[known] if unknown is None else np.r_[y[known], y[~known]]
        metrics = {
            **classification_metrics(loo, y[known]),
            **rejection_metrics(probabilities, targets, threshold),
            "mode": "prototype", "threshold": threshold,
            "labels": data["labels"].tolist(), "dish_ids": data["dish_ids"].tolist(),
            "dataset_hash": data["dataset_hash"].item(),
            "weights_hash": data["weights_hash"].item(),
            "reference_counts": np.bincount(y[known], minlength=len(labels)).tolist(),
            "calibration_method": "leave-one-reference-out",
            "threshold_scope": "Softmax of scaled cosine logits, before catalog/venue filtering.",
            "logit_scale": SCALE,
            "evaluation_scope": "Reference LOO calibration only; no independent test set.",
        }
        output.parent.mkdir(parents=True, exist_ok=True)
        np.savez(output, W=w, b=b, mode="prototype", dataset_hash=data["dataset_hash"],
                 weights_hash=data["weights_hash"], labels=data["labels"],
                 dish_ids=data["dish_ids"])
    metrics["head_hash"] = file_hash(output)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(metrics, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--embeddings", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--metrics", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prototype_artifacts(args.embeddings, args.output, args.metrics), indent=2))


if __name__ == "__main__":
    main()
