#!/usr/bin/env python3
"""Create browser-target audio assets for Psych Engine HTML5 builds.

Psych Engine selects MP3 for web builds (Paths.SOUND_EXT == "mp3"). Some
source-release OGG files have no MP3 twin, so those assets would otherwise
be omitted from the HTML5 package. This script adds MP3 equivalents only
when the matching file does not already exist; originals remain untouched.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def convert_audio(source: Path, target: Path, ffmpeg: str) -> None:
    temporary = target.with_name(target.stem + ".webport-converting.mp3")
    if temporary.exists():
        temporary.unlink()

    command = [
        ffmpeg,
        "-hide_banner",
        "-loglevel", "error",
        "-y",
        "-i", str(source),
        "-map", "0:a:0",
        "-vn",
        "-map_metadata", "0",
        "-c:a", "libmp3lame",
        "-q:a", "2",
        "-id3v2_version", "3",
        str(temporary),
    ]
    try:
        subprocess.run(command, check=True)
        if not temporary.is_file() or temporary.stat().st_size == 0:
            raise RuntimeError(f"FFmpeg produced an empty file for {source}")
        temporary.replace(target)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assets_dir", type=Path, help="Psych Engine assets folder")
    parser.add_argument("--ffmpeg", default="ffmpeg", help="FFmpeg executable")
    parser.add_argument("--dry-run", action="store_true", help="List conversions without writing files")
    args = parser.parse_args()

    assets_dir = args.assets_dir.resolve()
    if not assets_dir.is_dir():
        parser.error(f"assets folder does not exist: {assets_dir}")

    ffmpeg = shutil.which(args.ffmpeg)
    if ffmpeg is None:
        print(f"ERROR: FFmpeg executable not found: {args.ffmpeg}", file=sys.stderr)
        return 2

    ogg_files = sorted(assets_dir.rglob("*.ogg"))
    to_convert = [
        source for source in ogg_files
        if not source.with_suffix(".mp3").exists()
    ]

    print(f"Found {len(ogg_files)} OGG audio files.")
    print(f"{len(to_convert)} have no same-name MP3 counterpart and need conversion.")

    converted = 0
    for source in to_convert:
        target = source.with_suffix(".mp3")
        if args.dry_run:
            print(f"WOULD CONVERT: {source.relative_to(assets_dir)} -> {target.name}")
            continue
        try:
            convert_audio(source, target, ffmpeg)
        except (subprocess.CalledProcessError, OSError, RuntimeError) as exc:
            print(f"ERROR converting {source}: {exc}", file=sys.stderr)
            return 1
        converted += 1
        print(f"Converted: {source.relative_to(assets_dir)} -> {target.name}")

    print(f"Audio conversion complete. Created {converted} MP3 files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
