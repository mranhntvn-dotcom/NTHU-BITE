"""Audit local dish folders without uploading or modifying photographs."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageOps

TAIWAN = ZoneInfo("Asia/Taipei")


def image_paths(root: Path) -> list[Path]:
    return sorted(path for path in root.glob("*/*")
                  if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg"})


def capture_day(path: Path) -> str:
    """EXIF wall-clock date, falling back to mtime interpreted in Taiwan."""
    with Image.open(path) as image:
        exif = image.getexif()
        original = exif.get_ifd(34665).get(36867) if 34665 in exif else None
        for value in (original, exif.get(36867), exif.get(306)):
            try:
                return datetime.strptime(str(value), "%Y:%m:%d %H:%M:%S").date().isoformat()
            except ValueError:
                continue
    return datetime.fromtimestamp(path.stat().st_mtime, TAIWAN).date().isoformat()


def quality_scores(image: Image.Image) -> tuple[float, float]:
    # Evaluate all images at the same scale so the blur warning is comparable.
    image = ImageOps.exif_transpose(image).convert("L")
    image.thumbnail((256, 256), Image.Resampling.BILINEAR)
    gray = np.asarray(image, dtype=np.float64)
    if min(gray.shape) < 3:
        raise ValueError("Image is too small to audit")
    laplacian = (gray[:-2, 1:-1] + gray[2:, 1:-1] + gray[1:-1, :-2]
                 + gray[1:-1, 2:] - 4 * gray[1:-1, 1:-1])
    return float(gray.mean()), float(laplacian.var())


def audit_dataset(root: Path, dark_below: float = 40, blur_below: float = 50) -> dict:
    counts = Counter()
    per_day = defaultdict(Counter)
    seen = {}
    report = {"duplicates": [], "dark": [], "blurry": [], "invalid": []}
    for path in image_paths(root):
        label = path.parent.name
        relative = path.relative_to(root).as_posix()
        counts[label] += 1
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest in seen:
            report["duplicates"].append([seen[digest], relative])
        else:
            seen[digest] = relative
        try:
            day = capture_day(path)
            with Image.open(path) as image:
                brightness, sharpness = quality_scores(image)
            per_day[label][day] += 1
            if brightness < dark_below:
                report["dark"].append(relative)
            if sharpness < blur_below:
                report["blurry"].append(relative)
        except (OSError, ValueError, Image.DecompressionBombError):
            report["invalid"].append(relative)
    report["dish_counts"] = dict(counts)
    report["day_counts"] = {label: dict(days) for label, days in per_day.items()}
    report["collection_warnings"] = [
        label for label, count in counts.items() if count < 30 or len(per_day[label]) < 2
    ]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path(".local/vision-data"))
    parser.add_argument("--dark-below", type=float, default=40)
    parser.add_argument("--blur-below", type=float, default=50)
    args = parser.parse_args()
    report = audit_dataset(args.data, args.dark_below, args.blur_below)
    print(json.dumps(report, indent=2))
    # Blur/dark are review warnings, not automatic ground-truth judgments.
    return int(not report["dish_counts"] or bool(report["invalid"]) or bool(report["duplicates"]))


if __name__ == "__main__":
    raise SystemExit(main())
