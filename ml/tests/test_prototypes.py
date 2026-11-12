"""Few-shot checks use synthetic vectors/images, never private reference photos."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest


def test_prototypes_average_unit_references_then_score_cosines():
    from ml.bite_vision.prototypes import SCALE, build_prototypes, normalize

    x = np.array([[100, 0], [0, 2], [-2, 0], [-3, 0]])
    w, b = build_prototypes(x, np.array([0, 0, 1, 1]), 2)
    np.testing.assert_allclose(w / SCALE, [[2 ** -0.5, -1], [2 ** -0.5, 0]])
    np.testing.assert_array_equal(b, [0, 0])
    np.testing.assert_allclose(normalize([[3, 4]]) @ w / SCALE + b,
                               [[1.4 / np.sqrt(2), -0.6]])


@pytest.mark.parametrize("x,y,classes", [
    ([[0, 0], [1, 0]], [0, 1], 2),
    ([[float("nan"), 0], [1, 0]], [0, 1], 2),
    ([[1, 0], [-1, 0], [0, 1]], [0, 0, 1], 2),
    ([[1, 0], [0, 1]], [0, 0], 2),
    ([[1, 0], [0, 1]], [0.0, 1.0], 2),
    ([[1, 0], [0, 1]], [0, 2], 2),
    ([[1, 0]], [0], 1),
])
def test_prototypes_reject_invalid_or_degenerate_references(x, y, classes):
    from ml.bite_vision.prototypes import build_prototypes

    with pytest.raises(ValueError):
        build_prototypes(x, np.array(y), classes)


def test_leave_one_out_excludes_query_from_its_own_centroid():
    from ml.bite_vision.prototypes import SCALE, leave_one_out

    x = np.array([[1, 0], [0, 1], [-1, 0], [-1, 0]])
    probabilities = leave_one_out(x, np.array([0, 0, 1, 1]), 2)
    # First held-out photo has cosine 0 with its remaining own reference and -1 with class 1.
    win = 1 / (1 + np.exp(-SCALE))
    np.testing.assert_allclose(probabilities[0], [win, 1 - win])
    # Second held-out photo has cosine 0 with both prototypes, so it is genuinely ambiguous.
    np.testing.assert_allclose(probabilities[1], [0.5, 0.5])
    with pytest.raises(ValueError, match="two photos per dish"):
        leave_one_out(x[:3], np.array([0, 0, 1]), 2)


def test_prototype_cli_calibrates_without_days_and_preserves_export_identity(tmp_path):
    from ml.bite_vision.embed import file_hash

    data, head, metrics = [tmp_path / name for name in ("data.npz", "head.npz", "metrics.json")]
    np.savez(data, x=[[4, 0], [1, 0], [0, 5], [0, 2], [1, 1]], y=[0, 0, 1, 1, -1],
             labels=["rice", "soup"], dish_ids=[42, 7], dataset_hash="synthetic",
             weights_hash="synthetic-checkpoint")
    result = subprocess.run([
        sys.executable, "-m", "ml.bite_vision.prototypes", "--embeddings", str(data),
        "--output", str(head), "--metrics", str(metrics),
    ], capture_output=True, text=True, timeout=20)
    assert result.returncode == 0, result.stderr
    with np.load(head, allow_pickle=False) as artifact:
        np.testing.assert_allclose(artifact["W"], 20 * np.eye(2))
        assert artifact["mode"].item() == "prototype"
        assert artifact["dataset_hash"].item() == "synthetic"
    report = json.loads(metrics.read_text())
    assert report["head_hash"] == file_hash(head)
    assert report["labels"] == ["rice", "soup"]
    assert report["dish_ids"] == [42, 7]
    assert report["reference_counts"] == [2, 2]
    assert report["calibration_method"] == "leave-one-reference-out"
    assert report["known_coverage"] == report["accepted_precision"] == 1
    assert report["unknown_rejection"] == 1
    assert 0.5 < report["threshold"] < 1


def test_known_only_calibration_rejects_chance_and_reports_no_unknown_evidence(tmp_path):
    from ml.bite_vision.prototypes import prototype_artifacts

    data, head, metrics = [tmp_path / name for name in ("data.npz", "head.npz", "metrics.json")]
    np.savez(data, x=[[4, 0], [1, 0], [0, 5], [0, 2]], y=[0, 0, 1, 1],
             labels=["rice", "soup"], dish_ids=[42, 7], dataset_hash="synthetic",
             weights_hash="synthetic-checkpoint")
    prototype_artifacts(data, head, metrics)
    report = json.loads(metrics.read_text())
    assert 0.5 < report["threshold"] < 1
    assert report["unknown_rejection"] is None
    assert report["unknown_samples"] == 0


def test_singleton_calibration_fails_without_publishing_artifacts(tmp_path):
    from ml.bite_vision.prototypes import prototype_artifacts

    data, head, metrics = [tmp_path / name for name in ("data.npz", "head.npz", "metrics.json")]
    np.savez(data, x=[[4, 0], [1, 0], [0, 5]], y=[0, 0, 1],
             labels=["rice", "soup"], dish_ids=[42, 7], dataset_hash="synthetic",
             weights_hash="synthetic-checkpoint")
    with pytest.raises(ValueError, match="two photos per dish"):
        prototype_artifacts(data, head, metrics)
    assert not head.exists()
    assert not metrics.exists()


@pytest.mark.parametrize("prototype", [False, True])
def test_exported_bundle_matches_unchanged_runtime(tmp_path, monkeypatch, prototype):
    # Torch runs only in the separately approved ML environment.
    if Path(sys.prefix).resolve() != (Path(__file__).resolve().parents[1] / ".venv").resolve():
        pytest.skip("Run with ml/.venv for CPU torch/ONNX export integration")
    import torch
    from PIL import Image
    from torchvision.models import mobilenet_v3_large

    from ml.bite_vision.embed import file_hash, load_backbone, preprocess
    from ml.bite_vision.export import export_model
    from ml.bite_vision.train_head import softmax

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "backend"))
    from app.modules.vision.service import OnnxRecognizer

    torch.set_num_threads(1)
    torch.manual_seed(11)
    weights, head, metrics_path, output = [tmp_path / name for name in (
        "synthetic.pth", "head.npz", "metrics.json", "bundle",
    )]
    torch.save(mobilenet_v3_large(weights=None).state_dict(), weights)
    w = np.zeros((960, 2))
    w[0, 0], w[1, 1] = (20, 20) if prototype else (1, 1)
    mode = {"mode": "prototype"} if prototype else {}
    np.savez(head, W=w, b=np.zeros(2), labels=["rice", "soup"], dish_ids=[42, 7],
             dataset_hash="synthetic", weights_hash=file_hash(weights), **mode)
    metrics_path.write_text(json.dumps({
        "dataset_hash": "synthetic", "head_hash": file_hash(head),
        "labels": ["rice", "soup"], "dish_ids": [42, 7], "threshold": 0.6, **mode,
    }))
    export_model(weights, head, metrics_path, output, "synthetic-v1")
    runtime = OnnxRecognizer(output)
    image = Image.fromarray(np.random.default_rng(7).integers(
        0, 256, size=(300, 400, 3), dtype=np.uint8,
    ))
    pixels = preprocess(image)
    with torch.inference_mode():
        raw = load_backbone(weights)(torch.from_numpy(pixels)).numpy()
    expected_embedding = raw / np.linalg.norm(raw, axis=1, keepdims=True) if prototype else raw
    actual_embedding = runtime.session.run(None, {runtime.input_name: pixels})[0]
    np.testing.assert_allclose(actual_embedding, expected_embedding, rtol=1e-4, atol=1e-5)
    predictions = runtime.predict(image)
    assert [row[0] for row in predictions] == [42, 7]
    np.testing.assert_allclose([row[1] for row in predictions],
                               softmax(expected_embedding @ w)[0], atol=1e-6)
    assert runtime.model_version == "synthetic-v1"
    assert runtime.threshold == 0.6


def test_export_refuses_prototype_head_with_unmarked_calibration(tmp_path):
    from ml.bite_vision.embed import file_hash
    from ml.bite_vision.export import export_model

    weights, head, metrics_path, output = [tmp_path / name for name in (
        "synthetic.pth", "head.npz", "metrics.json", "bundle",
    )]
    weights.write_bytes(b"validation must reject before loading torch")
    np.savez(head, W=np.zeros((960, 2)), b=np.zeros(2), labels=["rice", "soup"],
             dish_ids=[42, 7], dataset_hash="synthetic", weights_hash=file_hash(weights),
             mode="prototype")
    metrics_path.write_text(json.dumps({
        "dataset_hash": "synthetic", "head_hash": file_hash(head),
        "labels": ["rice", "soup"], "dish_ids": [42, 7], "threshold": 0.6,
    }))
    with pytest.raises(ValueError, match="mode"):
        export_model(weights, head, metrics_path, output, "synthetic-v1")
    assert not output.exists()


def test_adding_a_dish_rebuilds_all_prototypes_without_optimization():
    from ml.bite_vision.prototypes import build_prototypes

    w, b = build_prototypes(np.eye(3).repeat(3, axis=0), np.repeat([0, 1, 2], 3), 3)
    np.testing.assert_allclose(w, 20 * np.eye(3))
    np.testing.assert_array_equal(b, [0, 0, 0])


def test_uncalibratable_references_fail_without_publishing(tmp_path):
    from ml.bite_vision.prototypes import prototype_artifacts

    data, head, metrics = [tmp_path / name for name in ("data.npz", "head.npz", "metrics.json")]
    np.savez(data, x=[[1, 1]] * 4, y=[0, 0, 1, 1], labels=["rice", "soup"],
             dish_ids=[42, 7], dataset_hash="synthetic", weights_hash="synthetic-checkpoint")
    with pytest.raises(ValueError, match="No threshold"):
        prototype_artifacts(data, head, metrics)
    assert not head.exists()
    assert not metrics.exists()
