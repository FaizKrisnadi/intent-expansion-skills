#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Package each skill under skills/ into dist/<skill-name>.skill.

Each archive places files inside a top-level <skill-name>/ folder so it imports
cleanly into platforms expecting standard Agent Skills archives.
"""

from __future__ import annotations

import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
DIST_DIR = ROOT / "dist"

IGNORED_PARTS = {"__pycache__"}
IGNORED_SUFFIXES = {".pyc", ".pyo"}
DETERMINISTIC_DATE_TIME = (1980, 1, 1, 0, 0, 0)
DETERMINISTIC_FILE_ATTR = 0o644 << 16


def collect_skill_files(skill_dir: Path) -> list[Path]:
    """Collect regular, non-ignored files inside a skill directory, rejecting symlinks."""
    if skill_dir.is_symlink():
        raise ValueError(f"Symlinks are not allowed in skill directories: {skill_dir}")

    files: list[Path] = []
    for path in sorted(skill_dir.rglob("*"), key=lambda p: p.relative_to(skill_dir).as_posix()):
        rel_parts = path.relative_to(skill_dir).parts
        if any(part.startswith(".") or part in IGNORED_PARTS for part in rel_parts):
            continue
        if path.is_symlink():
            raise ValueError(f"Symlinks are not allowed in skill directories: {path}")
        if path.is_file():
            if path.suffix in IGNORED_SUFFIXES:
                continue
            files.append(path)
    return files


def package_skill(
    skill_dir: Path,
    dist_dir: Path = DIST_DIR,
    skills_dir: Path | None = None,
) -> Path:
    """Build a deterministic .skill ZIP archive atomically in dist_dir."""
    target_skills_dir = skill_dir.parent if skills_dir is None else skills_dir
    dist_dir.mkdir(parents=True, exist_ok=True)
    out_path = dist_dir / f"{skill_dir.name}.skill"

    files = collect_skill_files(skill_dir)

    with tempfile.NamedTemporaryFile(
        dir=dist_dir,
        prefix=f".{skill_dir.name}.",
        suffix=".skill.tmp",
        delete=False,
    ) as tmp:
        tmp_path = Path(tmp.name)

    try:
        with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for file_path in files:
                arcname = file_path.relative_to(target_skills_dir).as_posix()
                info = zipfile.ZipInfo(arcname, date_time=DETERMINISTIC_DATE_TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = DETERMINISTIC_FILE_ATTR
                zf.writestr(info, file_path.read_bytes())
        tmp_path.replace(out_path)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise

    return out_path


def main() -> int:
    if not SKILLS_DIR.is_dir():
        raise SystemExit("No skill directories found under skills/.")
    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and (p / "SKILL.md").exists())
    if not skill_dirs:
        raise SystemExit("No skill directories found under skills/.")

    for skill_dir in skill_dirs:
        try:
            out_path = package_skill(skill_dir)
        except ValueError as exc:
            raise SystemExit(str(exc)) from exc
        print(f"Packaged {out_path.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
