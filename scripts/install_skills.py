"""Copy SceneSmith's 94 Agent Skills into a target workspace or agent skill directory."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_SKILLS = ROOT / ".agents" / "skills"


def main() -> int:
    parser = argparse.ArgumentParser(description="Install SceneSmith's 94 Agent Skills into a target directory.")
    parser.add_argument(
        "target",
        type=Path,
        help="Destination directory (e.g. /path/to/project/.agents/skills)",
    )
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing skill folders")
    args = parser.parse_args()

    if not SRC_SKILLS.is_dir():
        print(f"Source skills directory not found: {SRC_SKILLS}", file=sys.stderr)
        return 1

    target: Path = args.target.expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)

    copied = 0
    for skill_dir in sorted(p for p in SRC_SKILLS.iterdir() if p.is_dir()):
        dest = target / skill_dir.name
        if dest.exists():
            if not args.overwrite:
                continue
            shutil.rmtree(dest)
        shutil.copytree(skill_dir, dest)
        copied += 1

    print(f"Installed {copied} skill directories into {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
