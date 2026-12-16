"""Unit tests for scripts/validate.py."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

from scripts.validate import validate_repo


def _make_minimal_repo(root: Path) -> Path:
    (root / ".claude-plugin").mkdir(parents=True)
    pdir = root / "plugins" / "demo-bundle"
    (pdir / ".claude-plugin").mkdir(parents=True)
    sdir = pdir / "skills" / "demo-skill"
    sdir.mkdir(parents=True)

    (root / ".claude-plugin" / "marketplace.json").write_text(
        json.dumps(
            {
                "name": "demo",
                "version": "1.0.0",
                "owner": {"name": "Test"},
                "plugins": [
                    {
                        "name": "demo-bundle",
                        "version": "1.0.0",
                        "source": "./plugins/demo-bundle",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    (pdir / "plugin.json").write_text(
        json.dumps(
            {
                "name": "demo-bundle",
                "description": "Demo bundle",
                "version": "1.0.0",
                "suggestedPrompts": ["Try demo"],
            }
        ),
        encoding="utf-8",
    )
    (pdir / ".claude-plugin" / "plugin.json").write_text(
        json.dumps({"name": "demo-bundle", "version": "1.0.0"}),
        encoding="utf-8",
    )
    (sdir / "SKILL.md").write_text(
        '---\nname: demo-skill\ndescription: "Short trigger description."\n---\n\n# Demo\n',
        encoding="utf-8",
    )
    return root


class ValidateMarketplaceTests(unittest.TestCase):
    def test_real_repository_passes(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        skills, plugins, errors = validate_repo(repo_root)
        self.assertEqual(errors, [])
        self.assertEqual(plugins, 6)
        self.assertEqual(skills, 31)

    def test_rejects_symlink_inside_plugin(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_minimal_repo(Path(tmp))
            ext = root / "external-skill"
            ext.mkdir()
            (ext / "SKILL.md").write_text(
                '---\nname: linked\ndescription: "External."\n---\n', encoding="utf-8"
            )
            os.symlink(ext, root / "plugins" / "demo-bundle" / "skills" / "linked")
            _, _, errors = validate_repo(root)
            self.assertTrue(any("not a symlink" in e.message for e in errors), errors)

    def test_rejects_overlong_description(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_minimal_repo(Path(tmp))
            sfile = root / "plugins" / "demo-bundle" / "skills" / "demo-skill" / "SKILL.md"
            sfile.write_text(
                f'---\nname: demo-skill\ndescription: "{"x" * 261}"\n---\n', encoding="utf-8"
            )
            _, _, errors = validate_repo(root)
            self.assertTrue(any("exceeds 260" in e.message for e in errors), errors)

    def test_rejects_unknown_antigravity_plugin_field(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_minimal_repo(Path(tmp))
            pjson = root / "plugins" / "demo-bundle" / "plugin.json"
            data = json.loads(pjson.read_text(encoding="utf-8"))
            data["unsupportedField"] = True
            pjson.write_text(json.dumps(data), encoding="utf-8")
            _, _, errors = validate_repo(root)
            self.assertTrue(any("unknown top-level fields" in e.message for e in errors), errors)

    def test_rejects_retired_skill_reference(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_minimal_repo(Path(tmp))
            sfile = root / "plugins" / "demo-bundle" / "skills" / "demo-skill" / "SKILL.md"
            sfile.write_text(
                '---\nname: demo-skill\ndescription: "Short."\n---\nUse `pr-resolve` here.\n',
                encoding="utf-8",
            )
            _, _, errors = validate_repo(root)
            self.assertTrue(any("stale retired skill ref" in e.message for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
