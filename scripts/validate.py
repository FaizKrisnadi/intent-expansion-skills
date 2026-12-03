#!/usr/bin/env python3
"""Validate Agent Skills metadata, links, license parity, and .skill archives."""

from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
DIST_DIR = ROOT / "dist"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
HTML_SRC_RE = re.compile(r"""(?:src|srcset)=["']([^"']+)["']""")

MAX_DESCRIPTION_CHARS = 200
MAX_SKILL_LINES = 500


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        raise ValueError("Missing opening YAML frontmatter delimiter '---'.")

    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        raise ValueError("Missing closing YAML frontmatter delimiter '---'.")

    meta: dict[str, str] = {}
    for line in lines[1:end_idx]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in stripped:
            raise ValueError(f"Invalid frontmatter line: {line!r}")
        key, raw_val = stripped.split(":", 1)
        val = raw_val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1]
        meta[key.strip()] = val

    body = "\n".join(lines[end_idx + 1 :])
    return meta, body


def validate_skill(skill_dir: Path, errors: list[str]) -> None:
    rel = skill_dir.relative_to(ROOT)
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        errors.append(f"{rel}: missing SKILL.md")
        return

    text = skill_md.read_text(encoding="utf-8")
    total_lines = len(text.splitlines())
    if total_lines > MAX_SKILL_LINES:
        errors.append(f"{rel}/SKILL.md: {total_lines} lines exceeds limit ({MAX_SKILL_LINES}).")

    try:
        meta, _ = parse_frontmatter(text)
    except ValueError as exc:
        errors.append(f"{rel}/SKILL.md: {exc}")
        return

    name = meta.get("name", "")
    if not name:
        errors.append(f"{rel}/SKILL.md: missing 'name' in frontmatter.")
    elif not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"{rel}/SKILL.md: invalid name {name!r}.")
    elif name != skill_dir.name:
        errors.append(f"{rel}/SKILL.md: name {name!r} does not match folder {skill_dir.name!r}.")

    desc = meta.get("description", "")
    if not desc:
        errors.append(f"{rel}/SKILL.md: missing 'description' in frontmatter.")
    else:
        if len(desc) > MAX_DESCRIPTION_CHARS:
            errors.append(
                f"{rel}/SKILL.md: description is {len(desc)} chars (max {MAX_DESCRIPTION_CHARS})."
            )
        if "<" in desc or ">" in desc:
            errors.append(f"{rel}/SKILL.md: description must not contain '<' or '>'.")

    root_license = ROOT / "LICENSE"
    skill_license = skill_dir / "LICENSE"
    if not skill_license.exists():
        errors.append(f"{rel}: missing LICENSE copy.")
    elif root_license.exists() and skill_license.read_bytes() != root_license.read_bytes():
        errors.append(f"{rel}/LICENSE does not match repository root LICENSE.")

    archive_path = DIST_DIR / f"{skill_dir.name}.skill"
    if not archive_path.exists():
        errors.append(f"Missing packaged archive: {archive_path.relative_to(ROOT)}")
        return

    expected_files = sorted(
        p
        for p in skill_dir.rglob("*")
        if p.is_file() and not any(part.startswith(".") for part in p.relative_to(skill_dir).parts)
    )
    expected_map = {p.relative_to(SKILLS_DIR).as_posix(): p.read_bytes() for p in expected_files}

    with zipfile.ZipFile(archive_path, "r") as zf:
        actual_names = [info.filename for info in zf.infolist() if not info.is_dir()]
        if sorted(actual_names) != sorted(expected_map):
            errors.append(
                f"{archive_path.relative_to(ROOT)}: archive entries {sorted(actual_names)} "
                f"do not match expected {sorted(expected_map)}. Run 'python3 scripts/package.py'."
            )
            return

        for arcname, expected_bytes in expected_map.items():
            if zf.read(arcname) != expected_bytes:
                errors.append(
                    f"{archive_path.relative_to(ROOT)}: stale content for {arcname}. "
                    "Run 'python3 scripts/package.py'."
                )


def validate_markdown_links(errors: list[str]) -> None:
    md_files = [ROOT / "README.md", ROOT / "CONTRIBUTING.md", ROOT / "examples" / "intent-cases.md"]
    for md_path in md_files:
        if not md_path.exists():
            continue
        text = md_path.read_text(encoding="utf-8")
        for pattern in (MD_LINK_RE, HTML_SRC_RE):
            for match in pattern.finditer(text):
                target = match.group(1).strip().split()[0]
                if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target_path = (md_path.parent / target.split("#", 1)[0]).resolve()
                if not target_path.exists():
                    errors.append(f"{md_path.relative_to(ROOT)}: broken local link '{target}'.")


def main() -> int:
    errors: list[str] = []

    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    if not skill_dirs:
        errors.append("No skill directories found under skills/.")
    for skill_dir in skill_dirs:
        validate_skill(skill_dir, errors)

    validate_markdown_links(errors)

    if errors:
        print("Validation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"Validation passed ({len(skill_dirs)} skill checked, archive parity and local links OK).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
