"""Export the frozen CPU backbone and validated head/label/evaluation artifacts."""

import argparse
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from ml.bite_vision.embed import file_hash, load_backbone, validate_labels


def write_metadata(output: Path, labels: list[dict], metrics: dict, model_version: str):
    validate_labels(labels)
    threshold = metrics.get("threshold")
    if (type(threshold) not in (float, int) or not math.isfinite(threshold)
            or not 0 <= threshold <= 1 or not isinstance(model_version, str)
            or not model_version.strip()):
        raise ValueError("Export needs a calibrated threshold and a nonempty model version")
    output.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps({**metrics, "model_version": model_version}, indent=2, allow_nan=False)
    (output / "labels.json").write_text(json.dumps(labels, indent=2) + "\n", encoding="utf-8")
    (output / "metrics.json").write_text(serialized + "\n", encoding="utf-8")


def export_model(weights: Path, head_path: Path, metrics_path: Path,
                 output: Path, model_version: str):
    if output.exists():
        raise ValueError("Choose a new output directory for each model release")
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    with np.load(head_path, allow_pickle=False) as head:
        labels = [{"label": str(label), "dish_id": int(identifier)}
                  for label, identifier in zip(head["labels"], head["dish_ids"], strict=True)]
        validate_labels(labels)
        if (head["dataset_hash"].item() != metrics.get("dataset_hash")
                or head["weights_hash"].item() != file_hash(weights)
                or metrics.get("head_hash") != file_hash(head_path)
                or head["labels"].tolist() != metrics.get("labels")
                or head["dish_ids"].tolist() != metrics.get("dish_ids")):
            raise ValueError("Checkpoint, head and evaluation must describe the same training run")
        mode = head["mode"].item() if "mode" in head else "softmax"
        if mode not in {"softmax", "prototype"} or mode != metrics.get("mode", "softmax"):
            raise ValueError("Head and calibration must describe the same supported mode")
        w, b = head["W"], head["b"]
        if (w.shape != (960, len(labels)) or b.shape != (len(labels),)
                or not np.isfinite(w).all() or not np.isfinite(b).all()):
            raise ValueError("Head must match the 960-dimensional MobileNetV3-Large backbone")
        model = load_backbone(weights)
        import onnx
        import onnxruntime as ort
        import torch

        if mode == "prototype":
            from ml.bite_vision.prototypes import SCALE

            if not np.allclose(np.linalg.norm(w, axis=0), SCALE) or np.any(b != 0):
                raise ValueError("Cosine prototype heads need scaled unit columns and zero bias")

            class UnitEmbedding(torch.nn.Module):
                def forward(self, embedding):
                    # https://docs.pytorch.org/docs/2.9/generated/torch.nn.functional.normalize.html
                    return torch.nn.functional.normalize(embedding, dim=1)

            model = torch.nn.Sequential(model, UnitEmbedding()).eval()

        # Publish a complete bundle at once; retain earlier releases for reproducibility.
        output.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix=".vision-export-", dir=output.parent) as temporary:
            staging = Path(temporary)
            with torch.inference_mode():
                sample = torch.linspace(-2, 2, 3 * 224 * 224).reshape(1, 3, 224, 224)
                expected = model(sample).cpu().numpy()
                torch.onnx.export(
                    model, (sample,), str(staging / "backbone.onnx"),
                    input_names=["image"], output_names=["embedding"], opset_version=17,
                    dynamic_axes={"image": {0: "batch"}, "embedding": {0: "batch"}},
                    dynamo=False,
                )
            onnx.checker.check_model(str(staging / "backbone.onnx"))
            ort.disable_telemetry_events()
            session = ort.InferenceSession(
                str(staging / "backbone.onnx"), providers=["CPUExecutionProvider"],
            )
            actual = session.run(None, {"image": sample.numpy()})[0]
            np.testing.assert_allclose(actual, expected, rtol=1e-4, atol=1e-5)
            np.savez(staging / "head.npz", W=w, b=b)
            write_metadata(staging, labels, metrics, model_version)
            os.replace(staging, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--head", type=Path, required=True)
    parser.add_argument("--metrics", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path(".local/vision-model"))
    parser.add_argument("--model-version", required=True)
    args = parser.parse_args()
    export_model(args.weights, args.head, args.metrics, args.output, args.model_version)
    print(f"Model bundle saved: {args.output}")


if __name__ == "__main__":
    main()
