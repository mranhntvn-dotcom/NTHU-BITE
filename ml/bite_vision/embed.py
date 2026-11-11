"""Extract CPU MobileNetV3 embeddings from local photos and an existing checkpoint."""

import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from ml.bite_vision.check_dataset import capture_day, image_paths


def validate_labels(labels: list[dict]) -> list[dict]:
    if not isinstance(labels, list) or len(labels) < 2:
        raise ValueError("Supply at least two labels with catalog dish IDs")
    names, identifiers = set(), set()
    for row in labels:
        if (not isinstance(row, dict) or set(row) != {"label", "dish_id"}
                or not isinstance(row["label"], str)
                or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", row["label"]) is None
                or type(row["dish_id"]) is not int or row["dish_id"] <= 0):
            raise ValueError("Labels need safe folder slugs and positive integer dish IDs")
        if row["label"] in names or row["dish_id"] in identifiers:
            raise ValueError("Labels and dish IDs must be unique")
        names.add(row["label"])
        identifiers.add(row["dish_id"])
    return labels


def file_hash(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def preprocess(image: Image.Image) -> np.ndarray:
    """Match runtime preprocessing; the parity test guards this training boundary."""
    image = ImageOps.exif_transpose(image).convert("RGB")
    width, height = image.size
    scale = 256 / min(width, height)
    width, height = int(width * scale), int(height * scale)
    image = image.resize((width, height), Image.Resampling.BILINEAR)
    left, top = (width - 224) // 2, (height - 224) // 2
    pixels = np.asarray(image.crop((left, top, left + 224, top + 224)), dtype=np.float32) / 255
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    return np.ascontiguousarray(((pixels - mean) / std).transpose(2, 0, 1)[None])


def load_backbone(weights: Path):
    if not weights.is_file():
        raise ValueError("Provide a local pretrained MobileNetV3-Large state-dict checkpoint")
    # Deliberately lazy: NumPy tools and --help work without training dependencies.
    import torch
    from torchvision.models import mobilenet_v3_large

    model = mobilenet_v3_large(weights=None)
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True), strict=True)
    model.classifier = torch.nn.Identity()
    return model.cpu().eval().requires_grad_(False)


def dataset_records(data: Path, labels: list[dict], unknown: Path | None = None) -> list[dict]:
    validate_labels(labels)
    indices = {row["label"]: index for index, row in enumerate(labels)}
    records, hashes, found = [], set(), set()
    roots = [(data, "known")]
    if unknown is not None:
        roots.append((unknown, "unknown"))
    for root, kind in roots:
        if not root.is_dir():
            raise ValueError(f"Dataset directory does not exist: {root}")
        for path in image_paths(root):
            label = path.parent.name
            if kind == "known" and label not in indices:
                raise ValueError(f"Dataset folder has no catalog label mapping: {label}")
            digest = file_hash(path)
            if digest in hashes:
                raise ValueError("Duplicate photo bytes found; remove duplicates before embedding")
            hashes.add(digest)
            target = indices[label] if kind == "known" else -1
            if target >= 0:
                found.add(target)
            records.append({
                "path": path, "key": f"{kind}/{path.relative_to(root).as_posix()}",
                "target": target, "day": capture_day(path), "hash": digest,
            })
    if found != set(indices.values()):
        raise ValueError("Every mapped dish needs photos")
    return records


def embed_dataset(data: Path, labels: list[dict], weights: Path, output: Path,
                  unknown: Path | None = None):
    records = dataset_records(data, labels, unknown)
    model = load_backbone(weights)
    import torch

    vectors = []
    with torch.inference_mode():
        for record in records:
            with Image.open(record["path"]) as image:
                pixels = preprocess(image)
            vectors.append(model(torch.from_numpy(pixels)).cpu().numpy()[0])
    checkpoint_hash = file_hash(weights)
    identity = {"labels": labels, "weights_hash": checkpoint_hash, "records": [
        {key: value for key, value in row.items() if key != "path"} for row in records
    ]}
    dataset_hash = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    output.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        output, x=np.asarray(vectors, dtype=np.float32),
        y=np.array([row["target"] for row in records], dtype=np.int64),
        days=np.array([row["day"] for row in records]),
        labels=np.array([row["label"] for row in labels]),
        dish_ids=np.array([row["dish_id"] for row in labels], dtype=np.int64),
        dataset_hash=dataset_hash, weights_hash=checkpoint_hash,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path(".local/vision-data"))
    parser.add_argument("--labels", type=Path, required=True)
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--unknown", type=Path, help="Optional non-food/unknown-dish folders")
    args = parser.parse_args()
    labels = validate_labels(json.loads(args.labels.read_text(encoding="utf-8")))
    embed_dataset(args.data, labels, args.weights, args.output, args.unknown)
    print(f"Embeddings saved: {args.output}")


if __name__ == "__main__":
    main()
