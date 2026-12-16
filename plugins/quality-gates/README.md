# Quality Gates (`quality-gates`)

Pre-code design review, read-only PR audit, interactive PR ship/auto-resolve workflow, automated E2E variant testing, diff-coverage gating, and performance audits.

## Included Skills (6)

- `design-gate`
- `feature-e2e-test`
- `perf-audit`
- `pr-create`
- `pr-review`
- `test-gate`

## Install

- **Claude Code:** `/plugin install quality-gates@agentic-engineering`
- **Universal CLI (`skills.sh` / Codex / Gemini CLI / Antigravity):**
  ```bash
  npx skills add hannder92/agentic-engineering-marketplace --skill design-gate
  ```
- **Antigravity local plugin:** copy or symlink `plugins/quality-gates/` into `~/.gemini/config/plugins/quality-gates/` (or workspace `.agents/plugins/quality-gates/`).
