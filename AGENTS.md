# AGENTS.md

Map for coding agents contributing to `agentic-engineering-marketplace`.

## Layout

- `skills/<name>/SKILL.md` — single source of truth for all skills (Agent Skills open standard).
- `plugins/<bundle>/` — modular bundles exposing `plugin.json` (Antigravity) and `.claude-plugin/plugin.json` (Claude Code / Codex), with relative symlinks in `skills/` pointing to `../../../skills/<name>`.
- `.claude-plugin/marketplace.json` — root marketplace catalog.
- `scripts/validate.py` — deterministic validator (frontmatter, relative links, symlinks, schema fields, 1-to-1 bundle coverage, host-neutrality).

## Rules

- Never duplicate skill files inside `plugins/`; always symlink to `../../../skills/<name>`.
- Keep all skills English-only, host-neutral (works across Claude Code, OpenAI Codex, and Gemini CLI / Antigravity), under 500 lines, and with trigger descriptions under 260 characters.
- Do not add unknown top-level fields to `plugins/<bundle>/plugin.json` (Antigravity silently discards them).
- Every skill under `skills/` must belong to exactly one bundle in `plugins/`.

## Verification Gate

```bash
python3 scripts/validate.py
gitleaks git --staged
```
