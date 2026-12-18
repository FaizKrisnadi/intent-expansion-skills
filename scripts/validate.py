#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Validate Agent Skills metadata, links, license parity, and .skill archives."""

from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path
from typing import Any

try:
    from scripts.package import collect_skill_files
except ModuleNotFoundError:
    from package import collect_skill_files

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
DIST_DIR = ROOT / "dist"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
HTML_SRC_RE = re.compile(r"""\bsrc=["']([^"']+)["']""")
HTML_SRCSET_RE = re.compile(r"""\bsrcset=["']([^"']+)["']""")
BLOCK_SCALAR_RE = re.compile(r"^([|>])([+-]?)(?:\s+(?:#.*)?|\s*)$")

MAX_DESCRIPTION_CHARS = 200
MAX_SKILL_LINES = 500
EXTERNAL_SCHEMES = ("http://", "https://", "mailto:", "#", "data:")


def _line_indent(line: str) -> int:
    for ch in line:
        if ch == " ":
            continue
        if ch == "\t":
            raise ValueError(f"Tabs are not allowed for indentation in frontmatter: {line!r}")
        break
    return len(line) - len(line.lstrip(" "))


def _next_significant_line(lines: list[str], start_idx: int) -> tuple[int, int, str] | None:
    for idx in range(start_idx, len(lines)):
        stripped = lines[idx].strip()
        if not stripped or stripped.startswith("#"):
            continue
        return idx, _line_indent(lines[idx]), stripped
    return None


def _strip_inline_comment(value: str) -> str:
    for idx, ch in enumerate(value):
        if ch == "#" and (idx == 0 or value[idx - 1] in (" ", "\t")):
            return value[:idx].rstrip()
    return value.rstrip()


def _parse_quoted_scalar(raw: str, line: str) -> str:
    quote = raw[0]
    chars: list[str] = []
    i = 1
    escape_map = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "/": "/"}

    while i < len(raw):
        ch = raw[i]
        if quote == '"':
            if ch == "\\":
                if i + 1 >= len(raw):
                    raise ValueError(f"Unterminated escape in frontmatter line: {line!r}")
                nxt = raw[i + 1]
                chars.append(escape_map.get(nxt, nxt))
                i += 2
                continue
            if ch == '"':
                rest = raw[i + 1 :].strip()
                if rest and not rest.startswith("#"):
                    raise ValueError(f"Unexpected trailing characters in frontmatter line: {line!r}")
                return "".join(chars)
        else:
            if ch == "'":
                if i + 1 < len(raw) and raw[i + 1] == "'":
                    chars.append("'")
                    i += 2
                    continue
                rest = raw[i + 1 :].strip()
                if rest and not rest.startswith("#"):
                    raise ValueError(f"Unexpected trailing characters in frontmatter line: {line!r}")
                return "".join(chars)
        chars.append(ch)
        i += 1

    raise ValueError(f"Unterminated quoted string in frontmatter line: {line!r}")


def _parse_block_scalar(
    lines: list[str],
    start_idx: int,
    parent_indent: int,
    style: str,
    chomp: str,
) -> tuple[str, int]:
    raw_lines: list[str] = []
    idx = start_idx
    while idx < len(lines):
        line = lines[idx]
        if line.strip() == "":
            raw_lines.append("")
            idx += 1
            continue
        indent = _line_indent(line)
        if indent <= parent_indent:
            break
        raw_lines.append(line)
        idx += 1

    first_non_empty = next((ln for ln in raw_lines if ln != ""), None)
    if first_non_empty is None:
        return ("\n" * len(raw_lines) if chomp == "+" else ""), idx

    block_indent = _line_indent(first_non_empty)
    stripped_lines: list[str] = []
    for ln in raw_lines:
        if ln == "":
            stripped_lines.append("")
        elif _line_indent(ln) < block_indent:
            raise ValueError(f"Invalid indentation in block scalar: {ln!r}")
        else:
            stripped_lines.append(ln[block_indent:])

    trailing_empty = 0
    while stripped_lines and stripped_lines[-1] == "":
        stripped_lines.pop()
        trailing_empty += 1

    if style == "|":
        body_text = "\n".join(stripped_lines)
    else:
        parts: list[str] = []
        blank_run = 0
        prev_more_indented = False
        for ln in stripped_lines:
            if ln == "":
                blank_run += 1
                continue
            more_indented = ln.startswith(" ")
            if parts:
                if blank_run > 0:
                    newlines = blank_run + (1 if (prev_more_indented or more_indented) else 0)
                    parts.append("\n" * newlines)
                elif prev_more_indented or more_indented:
                    parts.append("\n")
                else:
                    parts.append(" ")
            parts.append(ln)
            blank_run = 0
            prev_more_indented = more_indented
        body_text = "".join(parts)

    if chomp == "-":
        return body_text, idx
    if chomp == "+":
        return body_text + "\n" * (1 + trailing_empty), idx
    return body_text + "\n", idx


def _split_mapping_entry(stripped: str, line: str) -> tuple[str, str]:
    colon_idx = stripped.find(":")
    if colon_idx <= 0:
        raise ValueError(f"Invalid frontmatter line: {line!r}")
    after = stripped[colon_idx + 1 :]
    if after and after[0] not in (" ", "\t"):
        raise ValueError(f"Invalid frontmatter line: {line!r}")
    key = stripped[:colon_idx].strip()
    if len(key) >= 2 and key[0] == key[-1] and key[0] in ('"', "'"):
        key = key[1:-1]
    if not key:
        raise ValueError(f"Invalid frontmatter line: {line!r}")
    return key, after.lstrip(" \t")


def _parse_sequence(lines: list[str], start_idx: int, expected_indent: int) -> tuple[list[Any], int]:
    items: list[Any] = []
    idx = start_idx

    while idx < len(lines):
        nxt = _next_significant_line(lines, idx)
        if nxt is None:
            idx = len(lines)
            break
        cur_idx, indent, stripped = nxt
        if indent < expected_indent:
            idx = cur_idx
            break
        if indent > expected_indent:
            raise ValueError(f"Unexpected indentation in frontmatter sequence: {lines[cur_idx]!r}")
        if stripped != "-" and not stripped.startswith("- "):
            idx = cur_idx
            break

        raw_item = "" if stripped == "-" else stripped[2:].lstrip(" \t")
        idx = cur_idx + 1

        if not raw_item or raw_item.startswith("#"):
            child = _next_significant_line(lines, idx)
            if child is None or child[1] <= expected_indent:
                items.append("")
            elif child[2] == "-" or child[2].startswith("- "):
                nested_seq, idx = _parse_sequence(lines, child[0], child[1])
                items.append(nested_seq)
            else:
                nested_map, idx = _parse_mapping(lines, child[0], child[1])
                items.append(nested_map)
        elif raw_item[0] in ('"', "'"):
            items.append(_parse_quoted_scalar(raw_item, lines[cur_idx]))
        else:
            items.append(_strip_inline_comment(raw_item).strip())

    return items, idx


def _parse_mapping(lines: list[str], start_idx: int, expected_indent: int) -> tuple[dict[str, Any], int]:
    mapping: dict[str, Any] = {}
    idx = start_idx

    while idx < len(lines):
        nxt = _next_significant_line(lines, idx)
        if nxt is None:
            idx = len(lines)
            break
        cur_idx, indent, stripped = nxt
        if indent < expected_indent:
            idx = cur_idx
            break
        if indent > expected_indent:
            raise ValueError(f"Unexpected indentation in frontmatter: {lines[cur_idx]!r}")
        if stripped == "-" or stripped.startswith("- "):
            raise ValueError(f"Unexpected sequence item in mapping: {lines[cur_idx]!r}")

        key, raw_val = _split_mapping_entry(stripped, lines[cur_idx])
        idx = cur_idx + 1

        block_match = BLOCK_SCALAR_RE.match(raw_val)
        if block_match:
            val, idx = _parse_block_scalar(
                lines, idx, expected_indent, block_match.group(1), block_match.group(2)
            )
        elif not raw_val or raw_val.startswith("#"):
            child = _next_significant_line(lines, idx)
            if child is None or child[1] <= expected_indent:
                val = ""
            elif child[2] == "-" or child[2].startswith("- "):
                val, idx = _parse_sequence(lines, child[0], child[1])
            else:
                val, idx = _parse_mapping(lines, child[0], child[1])
        elif raw_val[0] in ('"', "'"):
            val = _parse_quoted_scalar(raw_val, lines[cur_idx])
        else:
            parts = [_strip_inline_comment(raw_val).strip()]
            while True:
                cont = _next_significant_line(lines, idx)
                if cont is None or cont[1] <= expected_indent:
                    break
                cont_idx, _, cont_stripped = cont
                parts.append(_strip_inline_comment(cont_stripped).strip())
                idx = cont_idx + 1
            val = " ".join(part for part in parts if part)

        mapping[key] = val

    return mapping, idx


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        raise ValueError("Missing opening YAML frontmatter delimiter '---'.")

    end_idx = None
    for i in range(1, len(lines)):
        if not lines[i].startswith((" ", "\t")) and lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        raise ValueError("Missing closing YAML frontmatter delimiter '---'.")

    meta, _ = _parse_mapping(lines[1:end_idx], 0, 0)
    body = "\n".join(lines[end_idx + 1 :])
    return meta, body


def validate_skill(
    skill_dir: Path,
    errors: list[str],
    *,
    root: Path = ROOT,
    skills_dir: Path = SKILLS_DIR,
    dist_dir: Path = DIST_DIR,
) -> None:
    rel = skill_dir.relative_to(root)
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        errors.append(f"{rel}: missing SKILL.md")
        return

    text = skill_md.read_text(encoding="utf-8")
    total_lines = len(text.splitlines())
    if total_lines > MAX_SKILL_LINES:
        errors.append(f"{rel}/SKILL.md: {total_lines} lines exceeds limit ({MAX_SKILL_LINES}).")

    try:
        meta, body = parse_frontmatter(text)
    except ValueError as exc:
        errors.append(f"{rel}/SKILL.md: {exc}")
        return

    if not body.strip():
        errors.append(f"{rel}/SKILL.md: body must not be empty.")

    name = meta.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append(f"{rel}/SKILL.md: missing 'name' in frontmatter.")
    elif not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"{rel}/SKILL.md: invalid name {name!r}.")
    elif name != skill_dir.name:
        errors.append(f"{rel}/SKILL.md: name {name!r} does not match folder {skill_dir.name!r}.")

    desc = meta.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errors.append(f"{rel}/SKILL.md: missing 'description' in frontmatter.")
    else:
        desc_clean = desc.strip()
        if len(desc_clean) > MAX_DESCRIPTION_CHARS:
            errors.append(
                f"{rel}/SKILL.md: description is {len(desc_clean)} chars (max {MAX_DESCRIPTION_CHARS})."
            )
        if "<" in desc_clean or ">" in desc_clean:
            errors.append(f"{rel}/SKILL.md: description must not contain '<' or '>'.")

    root_license = root / "LICENSE"
    skill_license = skill_dir / "LICENSE"
    if not skill_license.exists():
        errors.append(f"{rel}: missing LICENSE copy.")
    elif root_license.exists() and skill_license.read_bytes() != root_license.read_bytes():
        errors.append(f"{rel}/LICENSE does not match repository root LICENSE.")

    archive_path = dist_dir / f"{skill_dir.name}.skill"
    if not archive_path.exists():
        errors.append(f"Missing packaged archive: {archive_path.relative_to(root)}")
        return

    try:
        expected_files = collect_skill_files(skill_dir)
    except ValueError as exc:
        errors.append(f"{rel}: {exc}")
        return

    expected_map = {p.relative_to(skills_dir).as_posix(): p.read_bytes() for p in expected_files}

    try:
        with zipfile.ZipFile(archive_path, "r") as zf:
            actual_names = [info.filename for info in zf.infolist() if not info.is_dir()]
            if sorted(actual_names) != sorted(expected_map):
                errors.append(
                    f"{archive_path.relative_to(root)}: archive entries {sorted(actual_names)} "
                    f"do not match expected {sorted(expected_map)}. Run 'python3 scripts/package.py'."
                )
                return

            for arcname, expected_bytes in expected_map.items():
                if zf.read(arcname) != expected_bytes:
                    errors.append(
                        f"{archive_path.relative_to(root)}: stale content for {arcname}. "
                        "Run 'python3 scripts/package.py'."
                    )
    except zipfile.BadZipFile as exc:
        errors.append(f"{archive_path.relative_to(root)}: invalid zip archive ({exc}).")


def _extract_link_targets(text: str) -> list[str]:
    targets: list[str] = []

    for match in MD_LINK_RE.finditer(text):
        raw = match.group(1).strip()
        if raw.startswith("<") and ">" in raw:
            targets.append(raw[1 : raw.index(">")].strip())
        elif raw:
            targets.append(raw.split()[0])

    for match in HTML_SRC_RE.finditer(text):
        target = match.group(1).strip()
        if target:
            targets.append(target)

    for match in HTML_SRCSET_RE.finditer(text):
        for candidate in match.group(1).split(","):
            parts = candidate.strip().split()
            if parts:
                targets.append(parts[0])

    return targets


def validate_markdown_links(
    errors: list[str],
    *,
    root: Path = ROOT,
    skills_dir: Path = SKILLS_DIR,
) -> None:
    root_resolved = root.resolve()
    candidates = [
        root / "README.md",
        root / "CONTRIBUTING.md",
        root / "examples" / "intent-cases.md",
    ]
    if skills_dir.exists():
        candidates.extend(sorted(skills_dir.rglob("*.md")))

    seen: set[Path] = set()
    for md_path in candidates:
        if not md_path.exists():
            continue
        md_resolved = md_path.resolve()
        if md_resolved in seen:
            continue
        seen.add(md_resolved)

        text = md_path.read_text(encoding="utf-8")
        for target in _extract_link_targets(text):
            if not target or target.startswith(EXTERNAL_SCHEMES):
                continue
            local_part = target.split("#", 1)[0].split("?", 1)[0]
            if not local_part:
                continue
            target_path = (md_resolved.parent / local_part).resolve()
            if not target_path.is_relative_to(root_resolved):
                errors.append(f"{md_path.relative_to(root)}: local link '{target}' escapes repository root.")
                continue
            if not target_path.exists():
                errors.append(f"{md_path.relative_to(root)}: broken local link '{target}'.")


def validate_repo(
    *,
    root: Path = ROOT,
    skills_dir: Path = SKILLS_DIR,
    dist_dir: Path = DIST_DIR,
) -> tuple[list[str], int]:
    errors: list[str] = []

    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
    if not skill_dirs:
        errors.append("No skill directories found under skills/.")
    for skill_dir in skill_dirs:
        validate_skill(skill_dir, errors, root=root, skills_dir=skills_dir, dist_dir=dist_dir)

    if dist_dir.exists():
        expected_archives = {f"{d.name}.skill" for d in skill_dirs}
        for archive_path in sorted(dist_dir.glob("*.skill")):
            if archive_path.name not in expected_archives:
                errors.append(
                    f"{archive_path.relative_to(root)}: orphan archive has no matching skill under "
                    f"{skills_dir.relative_to(root)}/."
                )

    validate_markdown_links(errors, root=root, skills_dir=skills_dir)
    return errors, len(skill_dirs)


def main() -> int:
    errors, checked = validate_repo()

    if errors:
        print("Validation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"Validation passed ({checked} skill checked, archive parity and local links OK).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
