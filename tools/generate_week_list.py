#!/usr/bin/env python3
"""Generate Psych Engine's weekList.txt when the supplied PC source omits it.

The PC 1.0.4 source release contains week JSON files but may omit the index
that WeekData.reloadWeekFiles() reads before loading either Story Mode or
Freeplay. This build-time step creates the index inside the packaged
base_game/shared/weeks directory, which Project.xml renames to
assets/shared/weeks for the HTML5 build.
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
    parser.add_argument(
        "assets_dir",
        type=Path,
        help="Path to the extracted engine-pc/assets directory",
    )
    args = parser.parse_args()

    candidate_dirs = [
        args.assets_dir / "base_game" / "shared" / "weeks",
        args.assets_dir / "shared" / "weeks",
    ]
    weeks_dir = next((path for path in candidate_dirs if path.is_dir()), None)
    if weeks_dir is None:
        raise SystemExit(
            "Could not find assets/base_game/shared/weeks or assets/shared/weeks"
        )

    week_files = [
        path for path in weeks_dir.iterdir()
        if path.is_file() and path.suffix.lower() == ".json"
    ]
    if not week_files:
        raise SystemExit(f"No week JSON files found in {weeks_dir}")

    index_file = weeks_dir / "weekList.txt"
    if index_file.is_file():
        existing = [
            line.strip()
            for line in index_file.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if existing:
            print(
                f"Keeping existing {index_file} with {len(existing)} entries."
            )
            return 0

    names = sorted((path.stem for path in week_files), key=sort_key)
    index_file.write_text("\n".join(names) + "\n", encoding="utf-8")

    print(f"Generated {index_file} with {len(names)} week entries:")
    for name in names:
        print(f"  - {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
