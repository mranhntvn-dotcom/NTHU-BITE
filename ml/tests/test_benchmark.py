"""A tiny synthetic ONNX graph exercises actual CPU benchmark execution."""

import json
import subprocess
import sys

import numpy as np
import pytest


def test_benchmark_cli_reports_cold_and_warm_backbone_plus_head(tmp_path):
    onnx = pytest.importorskip("onnx")
    from onnx import TensorProto, helper

    model = helper.make_model(helper.make_graph(
        [helper.make_node("ReduceMean", ["image"], ["embedding"], axes=[2, 3], keepdims=0)],
        "synthetic-benchmark", [helper.make_tensor_value_info("image", TensorProto.FLOAT,
                                                            [1, 3, 224, 224])],
        [helper.make_tensor_value_info("embedding", TensorProto.FLOAT, [1, 3])],
    ), opset_imports=[helper.make_opsetid("", 17)], ir_version=10)
    onnx.save(model, tmp_path / "backbone.onnx")
    np.savez(tmp_path / "head.npz", W=[[1, 0], [0, 1], [0, 0]], b=[0, 0])
    result = subprocess.run([
        sys.executable, "-m", "ml.bite_vision.benchmark", "--model-dir", str(tmp_path),
        "--runs", "5", "--warmup", "2",
    ], capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["runs"] == 5
    assert report["warmup"] == 2
    assert report["batch_size"] == 1
    assert report["providers"] == ["CPUExecutionProvider"]
    assert 0 <= report["warm_p50_ms"] <= report["warm_p95_ms"]
    assert report["cold_load_ms"] > 0
    assert report["first_inference_ms"] > 0
    assert report["cold_total_ms"] >= report["cold_load_ms"]
    assert report["input"] == "synthetic RGB image"


@pytest.mark.parametrize("runs,warmup", [(0, 1), (1, -1)])
def test_benchmark_rejects_invalid_iteration_counts_before_loading(tmp_path, runs, warmup):
    from ml.bite_vision.benchmark import benchmark

    with pytest.raises(ValueError, match="runs|warmup"):
        benchmark(tmp_path, runs=runs, warmup=warmup)
