#!/usr/bin/env python3
"""Package each skill under skills/ into dist/<skill-name>.skill.

Each archive places files inside a top-level <skill-name>/ folder so it imports
cleanly into platforms expecting standard Agent Skills archives.
"""

from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
DIST_DIR = ROOT / "dist"


def package_skill(skill_dir: Path) -> Path:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DIST_DIR / f"{skill_dir.name}.skill"

    files = sorted(
        p
        for p in skill_dir.rglob("*")
        if p.is_file() and not any(part.startswith(".") for part in p.relative_to(skill_dir).parts)
    )

    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in files:
            arcname = file_path.relative_to(SKILLS_DIR).as_posix()
            zf.write(file_path, arcname)

    return out_path


def main() -> int:
    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and (p / "SKILL.md").exists())
    if not skill_dirs:
        raise SystemExit("No skill directories found under skills/.")

    for skill_dir in skill_dirs:
        out_path = package_skill(skill_dir)
        print(f"Packaged {out_path.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
