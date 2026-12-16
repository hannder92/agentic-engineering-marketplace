# Marketplace Evals

Fixed-task evaluation suite to verify that skill trigger descriptions (`<=260` chars) and workflow consolidation (`31` skills) preserve or improve activation recall, precision, and output discipline across **Claude Code**, **OpenAI Codex**, and **Google Gemini / Antigravity**.

## Protocol

1. Run tasks from [TASKS.md](TASKS.md) in a **fresh session** (cold start, no prior conversation context) on each target host.
2. Score each task strictly as `PASS`, `PARTIAL`, or `FAIL` against its acceptance criteria.
3. Append one row per run to [results.md](results.md) — never overwrite historical baselines.
4. Re-run the same tasks before and after any `description` trim, skill merge, or instruction refactor.
