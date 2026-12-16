#!/usr/bin/env python3
"""Deterministic validator for the Agentic Engineering Marketplace."""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

AGY_ALLOWED_PLUGIN_FIELDS: frozenset[str] = frozenset(
    {
        "name",
        "displayName",
        "description",
        "version",
        "author",
        "homepage",
        "repository",
        "logo",
        "suggestedPrompts",
        "disabled",
    }
)
FORBIDDEN_HOST_LEAKS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bExitPlanMode\b"),
    re.compile(r"\bAskUserQuestion\b"),
    re.compile(r"\bbrowser MCP\b", re.IGNORECASE),
)
MAX_SKILL_LINES = 500
MAX_DESCRIPTION_CHARS = 260


@dataclass(frozen=True, slots=True)
class ValidationError:
    path: str
    message: str


def _parse_frontmatter(text: str) -> tuple[str | None, str | None]:
    match = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    if not match:
        return None, None
    fm = match.group(1)
    name_match = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE)
    desc_match = re.search(
        r"^description:\s*(.+?)(?=\n[a-zA-Z_-]+:|\Z)", fm, re.DOTALL | re.MULTILINE
    )
    name = name_match.group(1).strip().strip("\"'") if name_match else None
    desc = desc_match.group(1).strip().strip("\"'") if desc_match else None
    return name, desc


def _check_relative_links(md_path: Path, text: str) -> list[ValidationError]:
    errors: list[ValidationError] = []
    stripped = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    stripped = re.sub(r"`[^`]+`", "", stripped)
    for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", stripped):
        if link.startswith(("http://", "https://", "#", "mailto:")):
            continue
        target = link.split("#", maxsplit=1)[0]
        if not target:
            continue
        resolved = (md_path.parent / target).resolve()
        if not resolved.exists():
            errors.append(ValidationError(str(md_path), f"broken relative link: {link}"))
    return errors


def validate_skills(repo_root: Path) -> tuple[set[str], list[ValidationError]]:
    skills_dir = repo_root / "skills"
    errors: list[ValidationError] = []
    skill_names: set[str] = set()

    if not skills_dir.is_dir():
        return skill_names, [ValidationError("skills/", "missing canonical skills directory")]

    for entry in sorted(skills_dir.iterdir()):
        if not entry.is_dir():
            continue
        skill_md = entry / "SKILL.md"
        if not skill_md.is_file():
            errors.append(ValidationError(str(entry), "missing SKILL.md"))
            continue

        skill_names.add(entry.name)
        text = skill_md.read_text(encoding="utf-8")
        lines = text.splitlines()
        name, desc = _parse_frontmatter(text)

        if name != entry.name:
            errors.append(
                ValidationError(str(skill_md), f"frontmatter name {name!r} != folder {entry.name!r}")
            )
        if not desc:
            errors.append(ValidationError(str(skill_md), "missing frontmatter description"))
        elif len(desc) > MAX_DESCRIPTION_CHARS:
            errors.append(
                ValidationError(
                    str(skill_md), f"description length {len(desc)} exceeds {MAX_DESCRIPTION_CHARS}"
                )
            )
        if len(lines) > MAX_SKILL_LINES:
            errors.append(
                ValidationError(str(skill_md), f"{len(lines)} lines exceeds {MAX_SKILL_LINES}")
            )

        for file_path in sorted(entry.rglob("*.md")):
            content = file_path.read_text(encoding="utf-8")
            errors.extend(_check_relative_links(file_path, content))
            for pattern in FORBIDDEN_HOST_LEAKS:
                if pattern.search(content):
                    errors.append(
                        ValidationError(
                            str(file_path), f"host-specific leak matched {pattern.pattern}"
                        )
                    )

    return skill_names, errors


def validate_marketplace(
    repo_root: Path, canonical_skills: set[str]
) -> list[ValidationError]:
    errors: list[ValidationError] = []
    mkt_path = repo_root / ".claude-plugin" / "marketplace.json"
    if not mkt_path.is_file():
        return [ValidationError(str(mkt_path), "missing marketplace.json")]

    try:
        mkt = json.loads(mkt_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        return [ValidationError(str(mkt_path), f"invalid JSON: {err}")]

    for field in ("name", "version", "owner", "plugins"):
        if field not in mkt:
            errors.append(ValidationError(str(mkt_path), f"missing required field: {field}"))

    plugins = mkt.get("plugins")
    if not isinstance(plugins, list) or not plugins:
        errors.append(ValidationError(str(mkt_path), "plugins must be a non-empty list"))
        return errors

    seen_plugins: set[str] = set()
    assigned_skills: dict[str, list[str]] = {}

    for entry in plugins:
        if not isinstance(entry, dict):
            errors.append(ValidationError(str(mkt_path), "plugin entry must be an object"))
            continue
        pname = entry.get("name")
        source = entry.get("source")
        if not isinstance(pname, str) or not pname:
            errors.append(ValidationError(str(mkt_path), "plugin entry missing string name"))
            continue
        if pname in seen_plugins:
            errors.append(ValidationError(str(mkt_path), f"duplicate plugin name: {pname}"))
        seen_plugins.add(pname)

        if not isinstance(source, str):
            errors.append(ValidationError(str(mkt_path), f"plugin {pname}: source must be a path string"))
            continue

        pdir = (repo_root / source).resolve()
        if not pdir.is_dir():
            errors.append(ValidationError(str(mkt_path), f"plugin {pname}: missing source dir {source}"))
            continue

        # Antigravity plugin.json strict validation
        agy_path = pdir / "plugin.json"
        if not agy_path.is_file():
            errors.append(ValidationError(str(agy_path), "missing Antigravity plugin.json"))
        else:
            agy = json.loads(agy_path.read_text(encoding="utf-8"))
            unknown = set(agy.keys()) - AGY_ALLOWED_PLUGIN_FIELDS
            if unknown:
                errors.append(
                    ValidationError(str(agy_path), f"unknown top-level fields: {sorted(unknown)}")
                )
            if agy.get("name") != pname:
                errors.append(
                    ValidationError(str(agy_path), f"name {agy.get('name')!r} != {pname!r}")
                )
            prompts = agy.get("suggestedPrompts", [])
            if len(prompts) > 3:
                errors.append(ValidationError(str(agy_path), "suggestedPrompts exceeds 3 items"))

        # Claude Code / Codex .claude-plugin/plugin.json
        claude_path = pdir / ".claude-plugin" / "plugin.json"
        if not claude_path.is_file():
            errors.append(ValidationError(str(claude_path), "missing .claude-plugin/plugin.json"))
        else:
            claude = json.loads(claude_path.read_text(encoding="utf-8"))
            if claude.get("name") != pname:
                errors.append(
                    ValidationError(str(claude_path), f"name {claude.get('name')!r} != {pname!r}")
                )
            if claude.get("version") != entry.get("version"):
                errors.append(
                    ValidationError(str(claude_path), "version mismatch with marketplace.json")
                )

        # Validate plugin skill symlinks
        pskills_dir = pdir / "skills"
        if not pskills_dir.is_dir():
            errors.append(ValidationError(str(pskills_dir), "missing skills/ directory"))
            continue
        for item in sorted(pskills_dir.iterdir()):
            target = item.resolve()
            if not (target / "SKILL.md").is_file():
                errors.append(ValidationError(str(item), "symlink does not resolve to a valid skill"))
                continue
            assigned_skills.setdefault(item.name, []).append(pname)

    # Check 1-to-1 coverage between canonical skills/ and bundles
    orphans = canonical_skills - set(assigned_skills.keys())
    for orphan in sorted(orphans):
        errors.append(ValidationError(f"skills/{orphan}", "skill is not included in any plugin bundle"))

    for sname, owners in sorted(assigned_skills.items()):
        if len(owners) > 1:
            errors.append(
                ValidationError(f"skills/{sname}", f"skill assigned to multiple bundles: {owners}")
            )

    return errors


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    canonical_skills, skill_errors = validate_skills(repo_root)
    mkt_errors = validate_marketplace(repo_root, canonical_skills)
    all_errors = [*skill_errors, *mkt_errors]

    if all_errors:
        print(f"FAILED: {len(all_errors)} validation error(s) found:")
        for err in all_errors:
            print(f"  - {err.path}: {err.message}")
        return 1

    print(
        f"OK: validated {len(canonical_skills)} canonical skills across "
        f"{len(list((repo_root / 'plugins').iterdir()))} plugin bundles "
        "(Antigravity + Claude Code + Codex + skills.sh manifests)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
