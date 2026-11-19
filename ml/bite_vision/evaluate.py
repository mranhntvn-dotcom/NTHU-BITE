"""Calibrate on one capture day, report untouched later-day classification results."""

import argparse
import json
from pathlib import Path

import numpy as np

from ml.bite_vision.embed import file_hash
from ml.bite_vision.train_head import softmax


def split_by_day(days: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    days = np.asarray(days)
    unique = np.unique(days)
    if days.ndim != 1 or len(unique) < 3:
        raise ValueError("Need at least three capture days for training, calibration and test")
    return (np.flatnonzero(days < unique[-2]), np.flatnonzero(days == unique[-2]),
            np.flatnonzero(days == unique[-1]))


def classification_metrics(probabilities: np.ndarray, targets: np.ndarray) -> dict:
    if probabilities.ndim != 2 or not len(targets) or len(probabilities) != len(targets):
        raise ValueError("Metrics need nonempty probability rows and targets")
    classes = probabilities.shape[1]
    if np.any(targets < 0) or np.any(targets >= classes):
        raise ValueError("Metrics targets must be known classes")
    ranking = np.argsort(-probabilities, axis=1, kind="stable")
    correct = ranking[:, 0] == targets
    matrix = np.zeros((classes, classes), dtype=int)
    np.add.at(matrix, (targets, ranking[:, 0]), 1)
    return {
        "samples": len(targets),
        "top1": float(correct.mean()),
        "top3": float((ranking[:, :min(3, classes)] == targets[:, None]).any(axis=1).mean()),
        "confusion_matrix": matrix.tolist(),
        "per_class_top1": [float(correct[targets == index].mean())
                           if np.any(targets == index) else None for index in range(classes)],
    }


def calibrate_threshold(known, targets, unknown=None, precision=0.9, rejection=0.8) -> float:
    if not len(known):
        raise ValueError("Calibration requires known samples on a separate capture day")
    confidence = known.max(axis=1)
    correct = known.argmax(axis=1) == targets
    unknown_confidence = unknown.max(axis=1) if unknown is not None and len(unknown) else None
    values = confidence if unknown_confidence is None else np.r_[confidence, unknown_confidence]
    # Separate observed score groups with a margin, rather than a one-ULP boundary
    # that may flip when the ONNX backbone introduces floating-point rounding.
    values = np.unique(values)
    thresholds = np.unique(np.r_[0, (values[:-1] + values[1:]) / 2, 1])
    options = []
    for threshold in thresholds[thresholds <= 1]:
        accepted = confidence >= threshold
        if not accepted.any() or correct[accepted].mean() < precision:
            continue
        if (unknown_confidence is not None
                and (unknown_confidence < threshold).mean() < rejection):
            continue
        options.append((int(accepted.sum()), -float(threshold)))
    if not options:
        raise ValueError("No threshold meets calibration precision and unknown rejection targets")
    return -max(options)[1]


def rejection_metrics(probabilities, targets, threshold):
    known = targets >= 0
    unknown = ~known
    accepted = probabilities.max(axis=1) >= threshold
    correct = probabilities.argmax(axis=1) == targets
    return {
        "known_coverage": float(accepted[known].mean()) if known.any() else None,
        "accepted_precision": (float(correct[known & accepted].mean())
                               if (known & accepted).any() else None),
        "unknown_samples": int(unknown.sum()),
        "unknown_rejection": float((~accepted[unknown]).mean()) if unknown.any() else None,
    }


def evaluate_artifacts(embeddings: Path, head_path: Path) -> dict:
    with (
        np.load(embeddings, allow_pickle=False) as data,
        np.load(head_path, allow_pickle=False) as h,
    ):
        train, calibration, test = split_by_day(data["days"])
        if (data["dataset_hash"].item() != h["dataset_hash"].item()
                or not np.array_equal(data["labels"], h["labels"])
                or not np.array_equal(data["dish_ids"], h["dish_ids"])):
            raise ValueError("Head and embeddings must come from the same dataset")
        trained_days = np.unique(data["days"][train][data["y"][train] >= 0])
        if not np.array_equal(h["train_days"], trained_days):
            raise ValueError("Head training days do not match the evaluation split")
        # Match runtime head arithmetic before applying the calibrated threshold.
        probabilities = softmax(data["x"].astype(np.float64) @ h["W"].astype(np.float64)
                                + h["b"].astype(np.float64))
        known_calibration = calibration[data["y"][calibration] >= 0]
        unknown_calibration = calibration[data["y"][calibration] < 0]
        known_test = test[data["y"][test] >= 0]
        classes = set(range(len(data["labels"])))
        for indices in (known_calibration, known_test):
            if set(data["y"][indices].tolist()) != classes:
                raise ValueError("Every dish needs calibration and test photos on separate days")
        threshold = calibrate_threshold(
            probabilities[known_calibration], data["y"][known_calibration],
            probabilities[unknown_calibration],
        )
        return {
            **classification_metrics(probabilities[known_test], data["y"][known_test]),
            **rejection_metrics(probabilities[test], data["y"][test], threshold),
            "threshold": threshold,
            "labels": data["labels"].tolist(), "dish_ids": data["dish_ids"].tolist(),
            "dataset_hash": data["dataset_hash"].item(),
            "head_hash": file_hash(head_path),
            "weights_hash": data["weights_hash"].item(),
            "train_days": trained_days.tolist(),
            "calibration_day": data["days"][calibration[0]].item(),
            "test_day": data["days"][test[0]].item(),
            "calibration_unknown_samples": len(unknown_calibration),
            "threshold_scope": "Raw model probabilities, before catalog/venue renormalization.",
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--embeddings", type=Path, required=True)
    parser.add_argument("--head", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = evaluate_artifacts(args.embeddings, args.head)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
