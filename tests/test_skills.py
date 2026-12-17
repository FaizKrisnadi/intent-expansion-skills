# SPDX-License-Identifier: MIT
"""Unit tests for skill packaging and validation scripts."""

from __future__ import annotations

import os
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts import package, validate


class ParseFrontmatterTests(unittest.TestCase):
    def test_valid_quoted_and_inline_comments(self) -> None:
        text = (
            "---\n"
            'name: "demo-skill" # identifier\n'
            "license: 'CC-BY-4.0' # spdx\n"
            "description: Handles https://example.com/#anchor cleanly # trailing note\n"
            "---\n"
            "# Heading\n\nBody text.\n"
        )
        meta, body = validate.parse_frontmatter(text)
        self.assertEqual(meta["name"], "demo-skill")
        self.assertEqual(meta["license"], "CC-BY-4.0")
        self.assertEqual(meta["description"], "Handles https://example.com/#anchor cleanly")
        self.assertEqual(body, "# Heading\n\nBody text.")

    def test_multiline_folded_and_literal_scalars(self) -> None:
        text = (
            "---\n"
            "name: demo-skill\n"
            "description: >-\n"
            "  First line of description\n"
            "  continues on second line.\n"
            "notes: |\n"
            "  Line A\n"
            "  Line B\n"
            "---\n"
            "Body.\n"
        )
        meta, _ = validate.parse_frontmatter(text)
        self.assertEqual(
            meta["description"],
            "First line of description continues on second line.",
        )
        self.assertEqual(meta["notes"], "Line A\nLine B\n")

    def test_nested_mapping_does_not_overwrite_top_level_keys(self) -> None:
        text = (
            "---\n"
            "name: real-skill\n"
            "description: Top level description.\n"
            "metadata:\n"
            "  name: nested-name\n"
            "  tags:\n"
            "    - alpha\n"
            "    - beta\n"
            "---\n"
            "Body.\n"
        )
        meta, _ = validate.parse_frontmatter(text)
        self.assertEqual(meta["name"], "real-skill")
        self.assertEqual(
            meta["metadata"],
            {"name": "nested-name", "tags": ["alpha", "beta"]},
        )

    def test_invalid_frontmatter_raises_value_error(self) -> None:
        bad_inputs = [
            "name: missing-delimiters\n---\nBody",
            "---\nname: unclosed\nBody",
            "---\nnot a key value line\n---\nBody",
            '---\nname: "unterminated\n---\nBody',
            "---\n\tbad: tab-indent\n---\nBody",
        ]
        for bad in bad_inputs:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    validate.parse_frontmatter(bad)


class ValidationAndPackagingTests(unittest.TestCase):
    def _create_repo_fixture(
        self,
        root: Path,
        *,
        skill_name: str = "demo-skill",
        skill_md: str | None = None,
        skill_license: str = "CC BY 4.0\n",
        root_license: str = "CC BY 4.0\n",
        package_it: bool = True,
    ) -> tuple[Path, Path, Path]:
        skills_dir = root / "skills"
        dist_dir = root / "dist"
        skill_dir = skills_dir / skill_name
        skill_dir.mkdir(parents=True)
        (root / "LICENSE").write_text(root_license, encoding="utf-8")
        (skill_dir / "LICENSE").write_text(skill_license, encoding="utf-8")

        if skill_md is None:
            skill_md = (
                "---\n"
                f"name: {skill_name}\n"
                "description: Clear concise description.\n"
                "---\n\n"
                "# Demo Skill\n\nInstructions.\n"
            )
        (skill_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")

        if package_it:
            package.package_skill(skill_dir, dist_dir=dist_dir, skills_dir=skills_dir)

        return skills_dir, dist_dir, skill_dir

    def test_valid_fixture_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills_dir, dist_dir, _ = self._create_repo_fixture(root)
            errors, checked = validate.validate_repo(
                root=root, skills_dir=skills_dir, dist_dir=dist_dir
            )
            self.assertEqual(errors, [])
            self.assertEqual(checked, 1)

    def test_validate_skill_negative_cases(self) -> None:
        cases = [
            (
                "empty_body",
                "---\nname: demo-skill\ndescription: Valid desc.\n---\n   \n",
                "body must not be empty",
            ),
            (
                "overlong_description",
                f"---\nname: demo-skill\ndescription: {'x' * 201}\n---\nBody.\n",
                "201 chars",
            ),
            (
                "angle_brackets_in_description",
                "---\nname: demo-skill\ndescription: Avoid <tag> here.\n---\nBody.\n",
                "must not contain '<' or '>'",
            ),
            (
                "invalid_name",
                "---\nname: Bad_Name\ndescription: Valid desc.\n---\nBody.\n",
                "invalid name",
            ),
        ]

        for label, content, expected_substr in cases:
            with self.subTest(label=label):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    skills_dir, dist_dir, skill_dir = self._create_repo_fixture(
                        root, skill_md=content
                    )
                    errors: list[str] = []
                    validate.validate_skill(
                        skill_dir,
                        errors,
                        root=root,
                        skills_dir=skills_dir,
                        dist_dir=dist_dir,
                    )
                    self.assertTrue(
                        any(expected_substr in err for err in errors),
                        f"Expected {expected_substr!r} in {errors}",
                    )

    def test_license_mismatch_and_corrupt_or_stale_archive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills_dir, dist_dir, skill_dir = self._create_repo_fixture(
                root, skill_license="MIT\n", root_license="CC BY 4.0\n"
            )
            errors: list[str] = []
            validate.validate_skill(
                skill_dir, errors, root=root, skills_dir=skills_dir, dist_dir=dist_dir
            )
            self.assertTrue(any("does not match repository root LICENSE" in e for e in errors))

            # Corrupt the zip archive and confirm validate_skill reports cleanly instead of raising.
            archive_path = dist_dir / "demo-skill.skill"
            archive_path.write_bytes(b"not a zip file")
            errors = []
            validate.validate_skill(
                skill_dir, errors, root=root, skills_dir=skills_dir, dist_dir=dist_dir
            )
            self.assertTrue(any("invalid zip archive" in e for e in errors))

            # Rebuild valid archive, then mutate SKILL.md without repackaging -> stale archive.
            package.package_skill(skill_dir, dist_dir=dist_dir, skills_dir=skills_dir)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Updated.\n---\nNew body.\n",
                encoding="utf-8",
            )
            errors = []
            validate.validate_skill(
                skill_dir, errors, root=root, skills_dir=skills_dir, dist_dir=dist_dir
            )
            self.assertTrue(any("stale content" in e for e in errors))

    def test_orphan_archive_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills_dir, dist_dir, _ = self._create_repo_fixture(root)
            (dist_dir / "orphan.skill").write_bytes(b"PK\x05\x06" + b"\x00" * 18)
            errors, _ = validate.validate_repo(
                root=root, skills_dir=skills_dir, dist_dir=dist_dir
            )
            self.assertTrue(any("orphan archive" in e for e in errors))

    def test_validate_markdown_links_skill_escape_and_srcset(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            outside = parent / "outside.txt"
            outside.write_text("secret", encoding="utf-8")

            root = parent / "repo"
            root.mkdir()
            (root / "assets").mkdir()
            (root / "assets" / "one.jpg").write_bytes(b"1")
            (root / "assets" / "two.jpg").write_bytes(b"2")

            # README tests srcset without descriptors and broken second candidate.
            (root / "README.md").write_text(
                '<img srcset="assets/one.jpg,assets/two.jpg" src="assets/one.jpg">\n'
                '<img srcset="assets/one.jpg 1x, assets/missing.jpg 2x">\n',
                encoding="utf-8",
            )

            skills_dir = root / "skills"
            skill_dir = skills_dir / "demo-skill"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Desc.\n---\n"
                "[escape](../../../outside.txt)\n"
                "[broken](missing-doc.md)\n"
                "[ok](../../README.md)\n"
                "[ext](https://example.com)\n",
                encoding="utf-8",
            )

            errors: list[str] = []
            validate.validate_markdown_links(errors, root=root, skills_dir=skills_dir)
            self.assertEqual(len(errors), 3, f"Unexpected errors: {errors}")
            self.assertTrue(any("assets/missing.jpg" in e for e in errors))
            self.assertTrue(any("escapes repository root" in e for e in errors))
            self.assertTrue(any("missing-doc.md" in e for e in errors))

    def test_package_skill_is_deterministic_excludes_junk_and_rejects_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills_dir, dist_dir, skill_dir = self._create_repo_fixture(root, package_it=False)
            (skill_dir / ".DS_Store").write_bytes(b"junk")
            pycache = skill_dir / "__pycache__"
            pycache.mkdir()
            (pycache / "mod.cpython-312.pyc").write_bytes(b"pyc")

            out_a = package.package_skill(
                skill_dir, dist_dir=dist_dir / "a", skills_dir=skills_dir
            )
            bytes_a = out_a.read_bytes()

            # Mutate mtime and permissions; output bytes must stay identical.
            skill_md = skill_dir / "SKILL.md"
            os.utime(skill_md, (1_600_000_000, 1_600_000_000))
            os.chmod(skill_md, 0o755)
            out_b = package.package_skill(
                skill_dir, dist_dir=dist_dir / "b", skills_dir=skills_dir
            )
            self.assertEqual(bytes_a, out_b.read_bytes())

            with zipfile.ZipFile(out_a, "r") as zf:
                names = sorted(zf.namelist())
                self.assertEqual(names, ["demo-skill/LICENSE", "demo-skill/SKILL.md"])
                for info in zf.infolist():
                    self.assertEqual(info.date_time, (1980, 1, 1, 0, 0, 0))
                    self.assertEqual(info.external_attr, 0o644 << 16)
                    self.assertEqual(info.compress_type, zipfile.ZIP_DEFLATED)
                self.assertEqual(
                    zf.read("demo-skill/SKILL.md"),
                    skill_md.read_bytes(),
                )

            # Symlinks inside skill directories must be rejected.
            secret = root / "secret.txt"
            secret.write_text("nope", encoding="utf-8")
            (skill_dir / "leak.txt").symlink_to(secret)
            with self.assertRaises(ValueError):
                package.package_skill(
                    skill_dir, dist_dir=dist_dir / "c", skills_dir=skills_dir
                )

    def test_live_repo_validation_and_deterministic_package_match(self) -> None:
        errors, checked = validate.validate_repo()
        self.assertEqual(errors, [])
        self.assertGreaterEqual(checked, 1)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dist = Path(tmp)
            skill_dirs = sorted(
                p
                for p in package.SKILLS_DIR.iterdir()
                if p.is_dir() and (p / "SKILL.md").exists()
            )
            for skill_dir in skill_dirs:
                built = package.package_skill(
                    skill_dir, dist_dir=tmp_dist, skills_dir=package.SKILLS_DIR
                )
                tracked = package.DIST_DIR / built.name
                self.assertTrue(tracked.exists(), f"Missing tracked archive: {tracked}")
                self.assertEqual(built.read_bytes(), tracked.read_bytes())


if __name__ == "__main__":
    unittest.main()
