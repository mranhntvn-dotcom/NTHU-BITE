"""Bounded local banner normalization. Source audio/metadata never reaches playback."""

import base64
import binascii
import re
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path
from threading import BoundedSemaphore

import imageio_ffmpeg
from fastapi import HTTPException
from PIL import Image

from app.core.config import settings
from app.core.image_policy import BANNER_MAX_BYTES
from app.core.media import media_path, save_image

MAX_SECONDS = 15
workers = BoundedSemaphore(2)


def banner_path(key: str) -> Path:
    if not re.fullmatch(r"[a-f0-9]{32}\.(jpg|mp4)", key):
        raise HTTPException(404, "Banner unavailable")
    return Path(settings.media_directory).resolve() / "banners" / key


def remove_files(keys):
    for key in set(k for k in keys if k):
        banner_path(key).unlink(missing_ok=True)


def _run(args, timeout=25):
    try:
        return subprocess.run(
            [
                imageio_ffmpeg.get_ffmpeg_exe(),
                "-hide_banner",
                "-nostdin",
                "-max_alloc",
                "67108864",
                *args,
            ],
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        raise HTTPException(422, "Could not process this banner within the local limits") from None


def normalize(encoded: str):
    if not workers.acquire(blocking=False):
        raise HTTPException(429, "Banner processing is busy. Try again shortly.")
    try:
        return _normalize(encoded)
    finally:
        workers.release()


def _normalize(encoded: str):
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error):
        raise HTTPException(422, "Choose a valid image, GIF or video") from None
    if not raw or len(raw) > BANNER_MAX_BYTES:
        raise HTTPException(422, "Choose a banner up to 10 MB")
    if raw.startswith(b"\xff\xd8\xff") or raw.startswith(b"\x89PNG\r\n\x1a\n"):
        key = save_image(encoded, max_input_bytes=BANNER_MAX_BYTES)
        target = banner_path(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        media_path(key).replace(target)
        return {"kind": "image", "media_key": key, "poster_key": key, "duration_ms": None}
    if raw.startswith((b"GIF87a", b"GIF89a")):
        kind, demux = "gif", ["-f", "gif", "-ignore_loop", "1"]
        try:
            import io

            with Image.open(io.BytesIO(raw)) as gif:
                if gif.width * gif.height > 8_294_400:
                    raise ValueError()
                duration = 0
                for i in range(361):
                    try:
                        gif.seek(i)
                    except EOFError:
                        break
                    if i == 360 or (i + 1) * gif.width * gif.height > 120_000_000:
                        raise ValueError()
                    duration += max(10, gif.info.get("duration", 100))
                if duration > MAX_SECONDS * 1000:
                    raise ValueError()
        except (OSError, ValueError, Image.DecompressionBombError):
            raise HTTPException(
                422, "Choose a GIF up to 15 seconds, 360 frames and 4K size"
            ) from None
    elif len(raw) > 12 and raw[4:8] == b"ftyp":
        kind, demux = "mp4", ["-f", "mov", "-enable_drefs", "0", "-use_absolute_path", "0"]
    elif raw.startswith(b"\x1aE\xdf\xa3"):
        kind, demux = "webm", ["-f", "matroska"]
    else:
        raise HTTPException(422, "Use a JPEG, PNG, GIF, MP4 or WebM banner")
    with tempfile.TemporaryDirectory(prefix="bite-banner-") as temp:
        source = Path(temp) / ("source." + kind)
        source.write_bytes(raw)
        input_args = [
            "-protocol_whitelist",
            "file,pipe",
            "-probesize",
            "5000000",
            "-analyzeduration",
            "3000000",
            *demux,
            "-i",
            str(source),
        ]
        probe = _run([*input_args], timeout=10)
        diagnostic = probe.stderr.decode("utf-8", errors="replace")
        clock = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", diagnostic)
        stream = next((s for s in diagnostic.splitlines() if "Video:" in s), "")
        dimensions = re.search(r"\b(\d{2,5})x(\d{2,5})\b", stream)
        if not clock or not dimensions:
            raise HTTPException(422, "Could not read a valid banner animation")
        seconds = int(clock[1]) * 3600 + int(clock[2]) * 60 + float(clock[3])
        width, height = map(int, dimensions.groups())
        if (
            not 0 < seconds <= MAX_SECONDS + 0.05
            or not 16 <= width <= 4096
            or not 16 <= height <= 4096
            or width * height > 8_294_400
        ):
            raise HTTPException(422, "Choose an animation up to 15 seconds and 4K size")
        movie, poster = Path(temp) / "banner.mp4", Path(temp) / "poster.jpg"
        scaled = (
            "scale=w='min(1280,iw)':h='min(720,ih)':"
            "force_original_aspect_ratio=decrease:force_divisible_by=2"
        )
        result = _run(
            [
                "-loglevel",
                "error",
                "-threads",
                "2",
                *input_args,
                "-map",
                "0:v:0",
                "-an",
                "-sn",
                "-dn",
                "-map_metadata",
                "-1",
                "-map_chapters",
                "-1",
                "-t",
                str(MAX_SECONDS),
                "-vf",
                "fps=24," + scaled,
                "-filter_threads",
                "1",
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "26",
                "-maxrate",
                "2M",
                "-bufsize",
                "4M",
                "-threads",
                "2",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-y",
                str(movie),
            ]
        )
        if (
            result.returncode
            or not movie.is_file()
            or not 0 < movie.stat().st_size <= BANNER_MAX_BYTES
        ):
            raise HTTPException(422, "Could not normalize this banner within 10 MB")
        result = _run(
            [
                "-loglevel",
                "error",
                "-i",
                str(movie),
                "-map",
                "0:v:0",
                "-frames:v",
                "1",
                "-map_metadata",
                "-1",
                "-q:v",
                "3",
                "-y",
                str(poster),
            ],
            timeout=10,
        )
        if result.returncode or not poster.is_file():
            raise HTTPException(422, "Could not create a static preview for this banner")
        key = uuid.uuid4().hex
        target = banner_path(key + ".mp4")
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            # Temp files and private media may live on different filesystems.
            for source_file, destination in ((movie, target), (poster, banner_path(key + ".jpg"))):
                with source_file.open("rb") as incoming, destination.open("xb") as outgoing:
                    shutil.copyfileobj(incoming, outgoing)
        except Exception:
            remove_files([key + ".mp4", key + ".jpg"])
            raise
        return {
            "kind": "video",
            "media_key": key + ".mp4",
            "poster_key": key + ".jpg",
            "duration_ms": min(MAX_SECONDS * 1000, round(seconds * 1000)),
        }
