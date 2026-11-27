#!/usr/bin/env python3
"""Extract a frame or a small silent GIF from a local film using FFmpeg."""
import argparse
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def seconds(value):
    try:
        parts = [float(p) for p in value.split(":")]
        if not 1 <= len(parts) <= 3 or any(not math.isfinite(p) or p < 0 for p in parts):
            raise ValueError
        if len(parts) > 1 and any(p >= 60 for p in parts[1:]):
            raise ValueError
        return sum(part * 60 ** i for i, part in enumerate(reversed(parts)))
    except ValueError:
        raise argparse.ArgumentTypeError("Use non-negative seconds, MM:SS or HH:MM:SS")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, required=True, help="Local video; URLs are not accepted")
    ap.add_argument("--output", type=Path, required=True, help=".jpg, .png or .gif")
    ap.add_argument("--at", type=seconds, required=True)
    ap.add_argument("--duration", type=seconds, help="Required for GIF, 0 < seconds <= 10")
    ap.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()
    source, output = args.input.resolve(), args.output.resolve()
    extension = output.suffix.lower()
    gif = extension == ".gif"
    if not source.is_file():
        ap.error("Input must be an existing local file")
    if extension not in {".jpg", ".png", ".gif"}:
        ap.error("Output must end with .jpg, .png or .gif")
    if gif and (args.duration is None or not 0 < args.duration <= 10):
        ap.error("GIF needs --duration greater than 0 and at most 10 seconds")
    if not gif and args.duration is not None:
        ap.error("--duration is only used for GIF")
    sidecar = output.with_name(output.name + ".json")
    if source in {output, sidecar}:
        ap.error("Input and output must be different files")
    if not args.overwrite and (output.exists() or sidecar.exists()):
        ap.error("Output or metadata already exists; use a new name or --overwrite")
    ffmpeg = shutil.which(args.ffmpeg)
    if not ffmpeg:
        ap.error("FFmpeg not found. Install it or pass --ffmpeg with its executable path")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="film-excerpt-", dir=output.parent) as scratch:
        rendered = Path(scratch) / ("excerpt" + extension)
        command = [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                   "-ss", str(args.at), "-i", str(source)]
        if gif:
            command += ["-t", str(args.duration), "-an", "-filter_complex",
                        "fps=6,scale=384:-1:flags=lanczos,split[a][b];"
                        "[a]palettegen=max_colors=48:stats_mode=diff[p];"
                        "[b][p]paletteuse=dither=bayer:bayer_scale=5", "-loop", "0"]
        else:
            command += ["-frames:v", "1", "-an", "-vf", "scale=768:-1:flags=lanczos"]
        if extension == ".jpg":
            command += ["-pix_fmt", "yuvj420p"]
        command.append(str(rendered))
        completed = subprocess.run(command, capture_output=True, text=True)
        if completed.returncode != 0:
            ap.exit(1, "FFmpeg failed:\n" + completed.stderr[-3000:] + "\n")
        if not rendered.is_file() or rendered.stat().st_size == 0:
            ap.exit(1, "No frame produced; check that --at is inside the video.\n")
        metadata = {
            "source_filename": source.name,
            "requested_start_seconds": args.at,
            "kind": "silent-gif" if gif else "frame",
            "output_filename": output.name,
            "note": "Requested times are not exact cut points. Inspect the excerpt before citing it."
        }
        if gif:
            metadata.update(requested_duration_seconds=args.duration, fps=6, width=384,
                            palette_colors=48, audio=False, looping=True)
        else:
            metadata.update(width=768)
        # Write to temporary files first; failed decoding never truncates existing outputs.
        meta_tmp = Path(scratch) / "metadata.json"
        meta_tmp.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(rendered, output)
        os.replace(meta_tmp, sidecar)
    print(f"Created {output.name} ({output.stat().st_size:,} bytes) and {sidecar.name}")


if __name__ == "__main__":
    main()
