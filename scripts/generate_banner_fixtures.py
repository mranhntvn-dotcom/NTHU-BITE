"""Create tiny synthetic banner inputs in an empty QA directory, without saved media."""

import argparse
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New or empty disposable fixture directory")
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        parser.error("Fixture output must be empty; existing files are never overwritten")
    first = Image.new("RGB", (48, 32), "orange")
    first.save(output / "banner.png", "PNG")
    first.save(
        output / "banner.gif", "GIF", save_all=True,
        append_images=[Image.new("RGB", (48, 32), "blue")], duration=200, loop=0,
    )
    subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-f", "lavfi", "-i",
         "color=red:size=48x32:duration=0.4", "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-n", str(output / "banner.mp4")],
        check=True, timeout=30,
    )
    print("Created synthetic PNG/GIF/MP4 banner fixtures")


if __name__ == "__main__":
    main()
