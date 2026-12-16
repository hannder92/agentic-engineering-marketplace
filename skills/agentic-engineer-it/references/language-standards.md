# Language standards

Load the standard for each language the change **edits or reviews**, before writing code. Reading a file in passing does not count. Load one per language, not the whole table.

| Files | Language standard | Usually paired with |
|---|---|---|
| `.ts` `.tsx` `.mts` `.js` `.jsx`, scripts in `.vue` / `.astro` | `typescript-standards` | `backend-node`, `frontend-engineering`, `frontend-vue`, `astro` |
| `.py`, `pyproject.toml`, notebooks | `python-standards` | `ai-engineering` |
| `.go`, `go.mod` | `go-standards` | `backend-go` |
| `.java` | `java-standards` | `backend-jvm` |
| `.kt` `.kts` | `kotlin-standards` | `backend-jvm` |
| `.rs`, `Cargo.toml` | `rust-standards` | |
| `.sql`, migrations, `schema.prisma` | `sql-standards` | the backend skill |
| `.sh`, git hooks, CI `run:` steps, Dockerfile `RUN` | `shell-standards` | `deployment` |

## Precedence

1. The repository: its `AGENTS.md`, linter and compiler config, project skills, and established patterns.
2. The framework or runtime skill.
3. The language standard.

When the repository contradicts a standard, follow the repository. Mention it only if it causes a real defect. Do not reformat or modernize code the task does not touch.

## A language without a standard

Work from the repository's conventions and the official docs, and finish the task. Then, if the language will keep being used, propose creating `<language>-standards`; do not create it silently in the middle of other work.

When creating one:

1. Copy the shape of an existing standard: frontmatter, version baseline with the date checked, then design, errors, concurrency, security, testing, gates, and "Flag in review".
2. Verify versions and changed behavior in the official release notes. Do not write them from memory.
3. Include only rules that change a decision. Leave out what the formatter, linter, or compiler already enforces and what any competent developer does anyway.
4. Stay under about 100 lines, with a description that names the file extensions.
5. Add it to the table above and to `INDEX.md`.

## Keeping them current

Version baselines age. If the baseline is more than six months old, or the repository uses a newer version than it names, check the release notes before relying on it, and offer to update the file.
