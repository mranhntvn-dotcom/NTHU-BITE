"""Measure local CPU ONNX backbone + NumPy head latency on a synthetic image."""

import argparse
import json
import os
import platform
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image

from ml.bite_vision.embed import preprocess
from ml.bite_vision.train_head import softmax


def benchmark(directory: Path, runs=100, warmup=10):
    if runs < 1 or warmup < 0:
        raise ValueError("Use runs >= 1 and warmup >= 0")
    import onnxruntime as ort

    ort.disable_telemetry_events()
    image = Image.fromarray(np.random.default_rng(0).integers(
        0, 256, size=(300, 400, 3), dtype=np.uint8,
    ))
    pixels = preprocess(image)
    started = perf_counter()
    with np.load(directory / "head.npz", allow_pickle=False) as head:
        w, b = np.asarray(head["W"], dtype=np.float64), np.asarray(head["b"], dtype=np.float64)
    if (w.ndim != 2 or not all(w.shape) or b.shape != (w.shape[1],)
            or not np.isfinite(w).all() or not np.isfinite(b).all()):
        raise ValueError("Invalid head dimensions or values")
    # Same CPU provider/default session options as the backend, without profiling.
    # https://onnxruntime.ai/docs/api/python/api_summary.html#load-and-run-a-model
    session = ort.InferenceSession(str(directory / "backbone.onnx"),
                                   providers=["CPUExecutionProvider"])
    inputs = session.get_inputs()
    if len(inputs) != 1:
        raise ValueError("Backbone must have one image input")
    input_name = inputs[0].name
    load_ms = (perf_counter() - started) * 1000

    def infer():
        embedding = session.run(None, {input_name: pixels})[0]
        return softmax(np.asarray(embedding, dtype=np.float64).reshape(1, -1) @ w + b)

    first_started = perf_counter()
    probabilities = infer()
    first_ms = (perf_counter() - first_started) * 1000
    if not np.isfinite(probabilities).all():
        raise ValueError("Invalid model probabilities")
    for _ in range(warmup):
        infer()
    elapsed = []
    for _ in range(runs):
        started = perf_counter()
        infer()
        elapsed.append((perf_counter() - started) * 1000)
    return {
        "cold_load_ms": load_ms, "first_inference_ms": first_ms,
        "cold_total_ms": load_ms + first_ms,
        "warm_p50_ms": float(np.percentile(elapsed, 50)),
        "warm_p95_ms": float(np.percentile(elapsed, 95)),
        "runs": runs, "warmup": warmup, "batch_size": 1,
        "input": "synthetic RGB image", "providers": session.get_providers(),
        "cpu": platform.processor() or platform.machine(), "logical_cpus": os.cpu_count(),
        "onnxruntime": ort.__version__,
        "scope": "Session/head load, then backbone + head per image. Excludes imports, "
                 "image decoding/preprocessing, HTTP and catalog lookup. Cold is a fresh "
                 "session, not a cleared OS disk cache. Uses default runtime thread settings.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--runs", type=int, default=100)
    parser.add_argument("--warmup", type=int, default=10)
    args = parser.parse_args()
    print(json.dumps(benchmark(args.model_dir, args.runs, args.warmup), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
