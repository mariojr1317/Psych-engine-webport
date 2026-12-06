#!/usr/bin/env python3
"""Ensure the HTML5 package has the base-game week index.

Psych Engine reads weekList.txt from assets/shared/weeks, while the base-game
week JSON files live under assets/base_game/shared/weeks before packaging.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


def sort_key(name: str) -> tuple[int, int, str]:
    lowered = name.lower()
    if lowered == "tutorial":
        return (0, 0, "")
    match = re.fullmatch(r"week(\d+)", lowered)
    if match:
        return (1, int(match.group(1)), "")
    match = re.fullmatch(r"weekend(\d+)", lowered)
    if match:
        return (2, int(match.group(1)), "")
    return (3, 0, lowered)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("assets_dir", type=Path)
    args = parser.parse_args()

    candidates = [
        args.assets_dir / "base_game" / "shared" / "weeks",
        args.assets_dir / "shared" / "weeks",
    ]
    weeks_dir = next((path for path in candidates if path.is_dir()), None)
    if weeks_dir is None:
        raise SystemExit("Could not find the packaged base-game weeks directory")

    week_files = [
        path for path in weeks_dir.iterdir()
        if path.is_file() and path.suffix.lower() == ".json"
    ]
    if not week_files:
        raise SystemExit(f"No week JSON files found in {weeks_dir}")

    # The engine asks Paths.getSharedPath('weeks/weekList.txt'), so the index
    # belongs in assets/shared even though the JSON files are in base_game.
    shared_weeks_dir = args.assets_dir / "shared" / "weeks"
    index_dir = shared_weeks_dir if shared_weeks_dir.is_dir() else weeks_dir
    index_dir.mkdir(parents=True, exist_ok=True)
    index_file = index_dir / "weekList.txt"

    names = sorted((path.stem for path in week_files), key=sort_key)
    expected = "\n".join(names) + "\n"
    existing = index_file.read_text(encoding="utf-8") if index_file.is_file() else None
    if existing != expected:
        index_file.write_text(expected, encoding="utf-8")
        action = "Generated"
    else:
        action = "Verified"

    print(f"{action} {index_file} with {len(names)} week entries:")
    for name in names:
        print(f"  - {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
