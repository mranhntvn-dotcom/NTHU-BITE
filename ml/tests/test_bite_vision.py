"""Synthetic numerical and file fixtures; no torch, network or real photographs."""

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pytest
from PIL import Image


def test_softmax_handles_large_logits():
    from ml.bite_vision.train_head import softmax

    probabilities = softmax(np.array([[1000, 1001], [-1000, -1000]], dtype=float))
    np.testing.assert_allclose(probabilities, [[0.26894142, 0.73105858], [0.5, 0.5]])


def test_l2_loss_gradient_matches_finite_differences():
    from ml.bite_vision.train_head import loss_and_gradients

    x = np.array([[1, 0], [0, 2], [-1, 1]], dtype=float)
    y = np.array([0, 1, 0])
    weights = np.array([[0.1, -0.2], [0.3, -0.1]])
    bias = np.array([0.1, 0.2])
    loss, grad_w, grad_b = loss_and_gradients(x, y, weights, bias, l2=0.07)
    epsilon = 1e-6
    assert np.isfinite(loss)
    for parameter, gradient in [(weights, grad_w), (bias, grad_b)]:
        for index in np.ndindex(parameter.shape):
            original = parameter[index]
            parameter[index] = original + epsilon
            positive = loss_and_gradients(x, y, weights, bias, l2=0.07)[0]
            parameter[index] = original - epsilon
            negative = loss_and_gradients(x, y, weights, bias, l2=0.07)[0]
            parameter[index] = original
            assert gradient[index] == pytest.approx((positive - negative) / (2 * epsilon))


def test_training_learns_synthetic_clusters_and_l2_reduces_weights():
    from ml.bite_vision.train_head import softmax, train_head

    x = np.array([[2, 0], [3, 0], [0, 2], [0, 3]], dtype=float)
    y = np.array([0, 0, 1, 1])
    weights, bias = train_head(x, y, classes=2, steps=500, learning_rate=0.1, l2=0.01)
    np.testing.assert_array_equal(softmax(x @ weights + bias).argmax(axis=1), y)
    regularized, _ = train_head(x, y, classes=2, steps=500, learning_rate=0.1, l2=1)
    assert np.linalg.norm(regularized) < np.linalg.norm(weights)
    with pytest.raises(ValueError, match="every class"):
        train_head(x, np.zeros(4, dtype=int), classes=2)


def test_day_split_is_global_and_keeps_calibration_separate_from_test():
    from ml.bite_vision.evaluate import split_by_day

    days = np.array(["2026-11-10", "2026-11-11", "2026-11-12"] * 2)
    train, calibration, test = split_by_day(days)
    assert train.tolist() == [0, 3]
    assert calibration.tolist() == [1, 4]
    assert test.tolist() == [2, 5]
    assert not set(days[train]) & set(days[test])
    with pytest.raises(ValueError, match="three capture days"):
        split_by_day(days[:2])


def test_metrics_top_one_top_three_and_confusion():
    from ml.bite_vision.evaluate import classification_metrics

    probabilities = np.array([[0.8, 0.1, 0.05, 0.05], [0.1, 0.3, 0.2, 0.4],
                              [0.4, 0.3, 0.2, 0.1]])
    result = classification_metrics(probabilities, np.array([0, 1, 3]))
    assert result["top1"] == pytest.approx(1 / 3)
    assert result["top3"] == pytest.approx(2 / 3)
    assert result["confusion_matrix"] == [[1, 0, 0, 0], [0, 0, 0, 1],
                                          [0, 0, 0, 0], [1, 0, 0, 0]]
    assert result["per_class_top1"] == [1.0, 0.0, None, 0.0]


def test_threshold_calibration_uses_unknowns_and_maximizes_known_coverage():
    from ml.bite_vision.evaluate import calibrate_threshold

    known = np.array([[0.95, 0.05], [0.8, 0.2], [0.4, 0.6]])
    unknown = np.array([[0.55, 0.45], [0.65, 0.35]])
    threshold = calibrate_threshold(known, np.array([0, 0, 0]), unknown)
    assert 0.65 < threshold <= 0.8
    assert np.mean(unknown.max(axis=1) < threshold) == 1
    assert np.mean(known.max(axis=1) >= threshold) == pytest.approx(2 / 3)
    with pytest.raises(ValueError, match="No threshold"):
        calibrate_threshold(known, np.array([0, 0, 0]), np.array([[1, 0]]))


def test_threshold_keeps_margin_from_observed_unknown_scores():
    from ml.bite_vision.evaluate import calibrate_threshold

    known = np.array([[0.9, 0.1], [0.8, 0.2]])
    unknown = np.array([[0.65, 0.35]])
    threshold = calibrate_threshold(known, np.array([0, 0]), unknown)
    assert threshold == pytest.approx(0.725)


def test_capture_day_prefers_exif_then_taiwan_mtime(tmp_path):
    from ml.bite_vision.check_dataset import capture_day

    path = tmp_path / "synthetic.jpg"
    exif = Image.Exif()
    exif[36867] = "2026:11:10 12:00:00"
    Image.new("RGB", (32, 32), "white").save(path, exif=exif)
    assert capture_day(path) == "2026-11-10"
    Image.new("RGB", (32, 32), "white").save(path)
    stamp = datetime(2026, 11, 12, 0, 30, tzinfo=ZoneInfo("Asia/Taipei")).timestamp()
    os.utime(path, (stamp, stamp))
    assert capture_day(path) == "2026-11-12"


def test_dataset_audit_counts_duplicates_dark_blur_and_corrupt(tmp_path):
    from ml.bite_vision.check_dataset import audit_dataset

    folder = tmp_path / "rice"
    folder.mkdir()
    Image.new("RGB", (32, 32), "black").save(folder / "first.jpg")
    (folder / "duplicate.jpg").write_bytes((folder / "first.jpg").read_bytes())
    (folder / "bad.jpg").write_bytes(b"corrupt")
    report = audit_dataset(tmp_path)
    assert report["dish_counts"] == {"rice": 3}
    assert sum(report["day_counts"]["rice"].values()) == 2
    assert len(report["duplicates"]) == 1
    assert len(report["dark"]) == 2
    assert len(report["blurry"]) == 2
    assert len(report["invalid"]) == 1


def test_label_mapping_validation_and_export_metadata(tmp_path):
    from ml.bite_vision.export import write_metadata

    labels = [{"label": "rice", "dish_id": 42}, {"label": "soup", "dish_id": 7}]
    write_metadata(tmp_path, labels, {"threshold": 0.8}, "synthetic-v1")
    assert json.loads((tmp_path / "labels.json").read_text()) == labels
    assert json.loads((tmp_path / "metrics.json").read_text())["model_version"] == "synthetic-v1"
    with pytest.raises(ValueError, match="unique"):
        write_metadata(tmp_path, labels + [labels[0]], {"threshold": 0.8}, "synthetic")


def test_preprocessing_matches_runtime_for_exif_and_grayscale(monkeypatch):
    from ml.bite_vision.embed import preprocess

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "backend"))
    from app.modules.vision.service import preprocess as runtime_preprocess

    rng = np.random.default_rng(4)
    image = Image.fromarray(rng.integers(0, 256, size=(400, 300, 3), dtype=np.uint8))
    image.getexif()[274] = 6
    for sample in (image, Image.new("L", (300, 400), 128)):
        np.testing.assert_array_equal(preprocess(sample), runtime_preprocess(sample))


def test_dataset_records_keep_label_order_and_reject_duplicate_bytes(tmp_path):
    from ml.bite_vision.embed import dataset_records

    labels = [{"label": "soup", "dish_id": 42}, {"label": "rice", "dish_id": 7}]
    for name, color in [("rice", "red"), ("soup", "blue")]:
        (tmp_path / name).mkdir()
        Image.new("RGB", (32, 32), color).save(tmp_path / name / "one.jpg")
    records = dataset_records(tmp_path, labels)
    assert [row["target"] for row in records] == [1, 0]
    (tmp_path / "rice" / "copy.jpg").write_bytes((tmp_path / "soup" / "one.jpg").read_bytes())
    with pytest.raises(ValueError, match="Duplicate photo"):
        dataset_records(tmp_path, labels)


def test_export_rejects_invalid_threshold_without_writing(tmp_path):
    from ml.bite_vision.export import write_metadata

    labels = [{"label": "rice", "dish_id": 1}, {"label": "soup", "dish_id": 2}]
    for value in (float("nan"), -0.1, 1.1, True):
        with pytest.raises(ValueError, match="calibrated threshold"):
            write_metadata(tmp_path / "bundle", labels, {"threshold": value}, "synthetic")
    assert not (tmp_path / "bundle").exists()


@pytest.mark.parametrize("problem", ["head_hash", "dimensions"])
def test_export_rejects_mismatched_artifacts_before_loading_torch(tmp_path, problem):
    from ml.bite_vision.embed import file_hash
    from ml.bite_vision.export import export_model

    weights, head, metrics_path, output = (
        tmp_path / name for name in ("weights.pth", "head.npz", "metrics.json", "bundle")
    )
    weights.write_bytes(b"not a torch checkpoint: validation must reject before loading it")
    np.savez(head, W=np.zeros((2 if problem == "dimensions" else 960, 2)), b=np.zeros(2),
             labels=np.array(["rice", "soup"]), dish_ids=np.array([42, 7]),
             dataset_hash="synthetic-dataset", weights_hash=file_hash(weights))
    metrics_path.write_text(json.dumps({
        "dataset_hash": "synthetic-dataset", "labels": ["rice", "soup"], "dish_ids": [42, 7],
        "head_hash": "stale" if problem == "head_hash" else file_hash(head), "threshold": 0.8,
    }))
    with pytest.raises(ValueError, match="same training run|960-dimensional"):
        export_model(weights, head, metrics_path, output, "synthetic")
    assert not output.exists()


def test_numpy_training_and_evaluation_cli_keep_test_day_untouched(tmp_path):
    from ml.bite_vision.evaluate import evaluate_artifacts

    root = Path(__file__).resolve().parents[2]
    embeddings, head, report = (
        tmp_path / name for name in ("data.npz", "head.npz", "metrics.json")
    )
    arrays = dict(
        x=np.array([[4, 0], [0, 4]] * 3 + [[0, 0], [0, 0]], dtype=np.float32),
        y=np.array([0, 1] * 3 + [-1, -1]),
        days=np.array(["2026-11-10"] * 2 + ["2026-11-11"] * 2 + ["2026-11-12"] * 2
                      + ["2026-11-11", "2026-11-12"]),
        labels=np.array(["rice", "soup"]), dish_ids=np.array([42, 7]),
        dataset_hash="synthetic-dataset", weights_hash="synthetic-checkpoint",
    )
    np.savez(embeddings, **arrays)
    for module, arguments in [
        ("train_head", ["--embeddings", str(embeddings), "--output", str(head)]),
        ("evaluate", ["--embeddings", str(embeddings), "--head", str(head),
                      "--output", str(report)]),
    ]:
        result = subprocess.run(
            [sys.executable, "-m", f"ml.bite_vision.{module}", *arguments],
            cwd=root, capture_output=True, text=True, timeout=20,
        )
        assert result.returncode == 0, result.stderr
    metrics = json.loads(report.read_text())
    assert metrics["top1"] == metrics["top3"] == 1
    assert metrics["unknown_rejection"] == 1
    assert metrics["train_days"] == ["2026-11-10"]
    assert metrics["calibration_day"] == "2026-11-11"
    assert metrics["test_day"] == "2026-11-12"
    assert metrics["labels"] == ["rice", "soup"]
    assert len(metrics["head_hash"]) == 64
    # Changing test-only features must change reported accuracy, never calibration.
    arrays["x"][[4, 5]] = arrays["x"][[5, 4]]
    np.savez(embeddings, **arrays)
    changed = evaluate_artifacts(embeddings, head)
    assert changed["threshold"] == metrics["threshold"]
    assert changed["top1"] == 0
    arrays["dataset_hash"] = "different-dataset"
    np.savez(embeddings, **arrays)
    with pytest.raises(ValueError, match="same dataset"):
        evaluate_artifacts(embeddings, head)
