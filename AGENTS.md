# AGENTS.md

Map for coding agents contributing to `agentic-engineering-marketplace`.

## Layout

- `plugins/<bundle>/skills/<name>/SKILL.md` — single canonical source for all 31 skills (self-contained, zero symlinks — safe for Claude Code cache, Antigravity plugins, `npx skills`, and Windows).
- `plugins/<bundle>/plugin.json` — Antigravity manifest (strict allowed top-level fields only).
- `plugins/<bundle>/.claude-plugin/plugin.json` — Claude Code / Codex manifest.
- `.claude-plugin/marketplace.json` — root marketplace catalog.
- `scripts/validate.py` + `tests/test_validate.py` — deterministic validator and unit tests.
- `evals/` — fixed-task trigger and workflow compliance baseline (`E1–E10`).

## Rules

- Never place symlinks inside `plugins/` (Claude Code does not follow outward symlinks when caching installed plugins, and Windows checkouts break).
- Keep all skills English-only, host-neutral (works across Claude Code, OpenAI Codex, and Gemini CLI / Antigravity), under 500 lines, and with trigger descriptions under 260 characters.
- Do not add unknown top-level fields to `plugins/<bundle>/plugin.json` (Antigravity silently discards them).
- Every skill must belong to exactly one bundle in `plugins/` with no duplicate skill names across bundles.

## Verification Gate

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
gitleaks git --staged
```
