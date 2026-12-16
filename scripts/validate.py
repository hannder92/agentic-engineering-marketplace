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
RETIRED_SKILL_REFS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bfullstack-orchestration\b"),
    re.compile(r"\bpr-resolve\b"),
    re.compile(r"\bproject-planning-(?:product|ux|engineering|ai)\b"),
    re.compile(r"\bsdd-(?:workflow|start|specify|plan|tasks|implement|verify|review|check|signoff)\b"),
    re.compile(r"\bsdt-test-plan\b"),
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
    desc = None
    if desc_match:
        raw = desc_match.group(1).strip().strip("\"'").lstrip(">-| ").strip()
        desc = re.sub(r"\s+", " ", raw)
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


def _validate_skill_dir(skill_dir: Path, *, repo_root: Path) -> list[ValidationError]:
    errors: list[ValidationError] = []
    rel_dir = str(skill_dir.relative_to(repo_root))

    if skill_dir.is_symlink():
        return [
            ValidationError(
                rel_dir,
                "skill directory must be a real directory, not a symlink (breaks Claude Code cache and Windows)",
            )
        ]

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [ValidationError(rel_dir, "missing SKILL.md")]

    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    name, desc = _parse_frontmatter(text)
    rel_md = str(skill_md.relative_to(repo_root))

    if name != skill_dir.name:
        errors.append(
            ValidationError(rel_md, f"frontmatter name {name!r} != folder {skill_dir.name!r}")
        )
    if not desc:
        errors.append(ValidationError(rel_md, "missing frontmatter description"))
    elif len(desc) > MAX_DESCRIPTION_CHARS:
        errors.append(
            ValidationError(
                rel_md, f"description length {len(desc)} exceeds {MAX_DESCRIPTION_CHARS}"
            )
        )
    if len(lines) > MAX_SKILL_LINES:
        errors.append(ValidationError(rel_md, f"{len(lines)} lines exceeds {MAX_SKILL_LINES}"))

    for file_path in sorted(skill_dir.rglob("*")):
        if file_path.is_symlink():
            errors.append(
                ValidationError(
                    str(file_path.relative_to(repo_root)),
                    "symlinks are forbidden inside self-contained plugin bundles",
                )
            )
            continue
        if file_path.suffix != ".md" or not file_path.is_file():
            continue
        content = file_path.read_text(encoding="utf-8")
        rel_file = str(file_path.relative_to(repo_root))
        errors.extend(_check_relative_links(file_path, content))
        for pattern in FORBIDDEN_HOST_LEAKS:
            if pattern.search(content):
                errors.append(
                    ValidationError(rel_file, f"host-specific leak matched {pattern.pattern}")
                )
        for pattern in RETIRED_SKILL_REFS:
            if pattern.search(content):
                errors.append(
                    ValidationError(rel_file, f"stale retired skill ref matched {pattern.pattern}")
                )

    return errors


def validate_repo(repo_root: Path) -> tuple[int, int, list[ValidationError]]:
    """Validate marketplace manifest, plugin bundles, and skills.

    Returns (skill_count, plugin_count, errors).
    """
    errors: list[ValidationError] = []
    mkt_path = repo_root / ".claude-plugin" / "marketplace.json"
    plugins_root = repo_root / "plugins"

    if not mkt_path.is_file():
        return 0, 0, [ValidationError(".claude-plugin/marketplace.json", "missing marketplace.json")]
    if not plugins_root.is_dir():
        return 0, 0, [ValidationError("plugins/", "missing plugins directory")]

    try:
        mkt = json.loads(mkt_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        return 0, 0, [ValidationError(".claude-plugin/marketplace.json", f"invalid JSON: {err}")]

    for field in ("name", "version", "owner", "plugins"):
        if field not in mkt:
            errors.append(
                ValidationError(".claude-plugin/marketplace.json", f"missing required field: {field}")
            )

    plugins = mkt.get("plugins")
    if not isinstance(plugins, list) or not plugins:
        errors.append(
            ValidationError(".claude-plugin/marketplace.json", "plugins must be a non-empty list")
        )
        return 0, 0, errors

    resolved_root = repo_root.resolve()
    seen_plugins: set[str] = set()
    skill_owners: dict[str, list[str]] = {}
    disk_plugin_dirs = {p.name for p in plugins_root.iterdir() if p.is_dir()}

    for entry in plugins:
        if not isinstance(entry, dict):
            errors.append(
                ValidationError(".claude-plugin/marketplace.json", "plugin entry must be an object")
            )
            continue
        pname = entry.get("name")
        source = entry.get("source")
        if not isinstance(pname, str) or not pname:
            errors.append(
                ValidationError(".claude-plugin/marketplace.json", "plugin entry missing string name")
            )
            continue
        if pname in seen_plugins:
            errors.append(
                ValidationError(".claude-plugin/marketplace.json", f"duplicate plugin name: {pname}")
            )
        seen_plugins.add(pname)

        if not isinstance(source, str) or not source.startswith("./"):
            errors.append(
                ValidationError(
                    ".claude-plugin/marketplace.json",
                    f"plugin {pname}: source must be a relative './...' path",
                )
            )
            continue

        pdir = (repo_root / source).resolve()
        if not pdir.is_relative_to(resolved_root) or not pdir.is_dir():
            errors.append(
                ValidationError(
                    ".claude-plugin/marketplace.json",
                    f"plugin {pname}: source {source} does not resolve inside repository",
                )
            )
            continue

        # Antigravity plugin.json strict validation
        agy_path = pdir / "plugin.json"
        rel_agy = str(agy_path.relative_to(resolved_root))
        if not agy_path.is_file():
            errors.append(ValidationError(rel_agy, "missing Antigravity plugin.json"))
        else:
            agy = json.loads(agy_path.read_text(encoding="utf-8"))
            unknown = set(agy.keys()) - AGY_ALLOWED_PLUGIN_FIELDS
            if unknown:
                errors.append(
                    ValidationError(rel_agy, f"unknown top-level fields: {sorted(unknown)}")
                )
            if agy.get("name") != pname:
                errors.append(ValidationError(rel_agy, f"name {agy.get('name')!r} != {pname!r}"))
            prompts = agy.get("suggestedPrompts", [])
            if not isinstance(prompts, list) or len(prompts) > 3 or any(
                not isinstance(item, str) or not item.strip() for item in prompts
            ):
                errors.append(
                    ValidationError(rel_agy, "suggestedPrompts must be a list of <=3 non-empty strings")
                )

        # Claude Code / Codex .claude-plugin/plugin.json
        claude_path = pdir / ".claude-plugin" / "plugin.json"
        rel_claude = str(claude_path.relative_to(resolved_root))
        if not claude_path.is_file():
            errors.append(ValidationError(rel_claude, "missing .claude-plugin/plugin.json"))
        else:
            claude = json.loads(claude_path.read_text(encoding="utf-8"))
            if claude.get("name") != pname:
                errors.append(
                    ValidationError(rel_claude, f"name {claude.get('name')!r} != {pname!r}")
                )
            if claude.get("version") != entry.get("version"):
                errors.append(
                    ValidationError(rel_claude, "version mismatch with marketplace.json")
                )

        pskills_dir = pdir / "skills"
        if not pskills_dir.is_dir():
            errors.append(
                ValidationError(str(pskills_dir.relative_to(resolved_root)), "missing skills/ dir")
            )
            continue

        for item in sorted(pskills_dir.iterdir()):
            if not item.is_dir() and not item.is_symlink():
                continue
            skill_owners.setdefault(item.name, []).append(pname)
            errors.extend(_validate_skill_dir(item, repo_root=resolved_root))

    unlisted_dirs = disk_plugin_dirs - seen_plugins
    for unlisted in sorted(unlisted_dirs):
        errors.append(
            ValidationError(f"plugins/{unlisted}", "plugin directory missing from marketplace.json")
        )

    for sname, owners in sorted(skill_owners.items()):
        if len(owners) > 1:
            errors.append(
                ValidationError(f"skill:{sname}", f"duplicate skill across bundles: {owners}")
            )

    return len(skill_owners), len(seen_plugins), errors


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    skill_count, plugin_count, errors = validate_repo(repo_root)

    if errors:
        print(f"FAILED: {len(errors)} validation error(s) found:")
        for err in errors:
            print(f"  - {err.path}: {err.message}")
        return 1

    print(
        f"OK: validated {skill_count} self-contained skills across {plugin_count} plugin bundles "
        "(zero symlinks; Claude Code + Codex + Antigravity + skills.sh compliant)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
