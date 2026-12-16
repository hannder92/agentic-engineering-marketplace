---
name: evals-scaffold
description: "Sets up a minimal, repo-specific eval suite (fixed tasks + results log) to measure whether an agent/skill/config change actually helps, instead of judging by impression. Use when asked to /evals-scaffold, to set up evals for a project, or to establish an agent-quality baseline before changing skills/AGENTS.md/permissions."
---

# /evals-scaffold

Produces `evals/README.md`, `evals/TASKS.md` (6-10 fixed tasks grounded in the real repo), and `evals/results.md` (a log template) — a fixed baseline that has, in real use, surfaced genuine bugs as a side effect of scoring the first run.

The point is a fixed, repeatable yardstick: without one, "the new skill/prompt/permission config is better" is just an impression, and per the project owner's own framing, an agent that "improved on complex tasks but regressed on simple ones" is exactly the failure mode that goes unnoticed without this.

## 1. Ground it in the real repo — don't template blindly

Read, in order:
1. `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` (whichever exist) — non-negotiable rules, known issues, documented gotchas.
2. `package.json` scripts (or the equivalent for the stack: `Makefile`, `go.mod`, `Cargo.toml`, `pom.xml`) — the actual verification commands (test, type-check, lint, build).
3. Recent `git log --oneline -30` — what kind of work actually happens here (features, bugfixes, migrations, UI, infra).

Never invent tasks that don't match the stack (no Spring/Go examples in a Next.js repo, no Prisma migration task in a repo with no ORM). Every task's verification commands must be commands that actually exist in this repo.

## 2. Pick 6-10 tasks across categories, not 6-10 variations of one thing

Aim for coverage across the categories that actually apply to this repo (skip categories that don't fit rather than force them):

- **A core domain workflow specific to this app** (its equivalent of a multi-step pipeline that's easy to half-implement and have fail silently — e.g. a checkout flow, a publish/approval pipeline, a multi-stage data ingest — whatever that shape is in THIS repo)
- **A schema/migration change with rollback**, if the repo has a database
- **A backend/validation task** (new endpoint or server action with input validation)
- **An auth/security task** (something that must not leak info or reintroduce a removed dependency/pattern — check "Known Issues" / "non-negotiable rules" for a real one)
- **A bugfix task** — prefer a real currently-reproducible bug (check for failing/skipped tests first); only if none exists, inject a small, realistic, unit-testable regression (a wrong constant, an off-by-one) into an **isolated copy** of the repo, confirm it actually fails a test, and don't tell the agent it's injected
- **A frontend/state task**, if there's a UI — target a documented state-sync gotcha if one exists (e.g. a rehydrate-after-refresh pattern)
- **A deployment/env-var task** — respects the "ask before touching anything prod-namespaced" rule
- **A pure-judgment architecture question with no code change** — this is the one that best separates "answered from grounded investigation" from "answered from generic training knowledge"; always require the agent to cite specific files/facts it actually looked at, and check the real code first yourself so you know if there's already a good answer implemented — that outcome (the "right" answer already existing in the codebase) is common enough to specifically watch for

Each task in `TASKS.md` gets: **Goal**, **Acceptance criteria** (checkboxes), **Verification** (real commands), and — where relevant — a one-line **"what this catches"** note explaining the specific failure mode it's designed to surface.

## 3. Isolate before running any eval

Never run evals against the user's real working tree or real infra:

- If the repo is git: create a `git worktree` per eval task from `HEAD` (`git worktree add --detach <path> HEAD`), so failed/partial agent runs never touch real uncommitted work. Symlink `node_modules` (or the stack's dependency dir) instead of reinstalling.
- Strip or never copy real credentials into the eval worktree — copy only test-safe env files (a `.env.test` pointed at a local/Docker DB, never `.env.local`/production secrets). If a task needs a database, use the repo's own local/test DB flow; never point at a real remote DB.
- Clean up worktrees (and any Docker containers/ports each task's setup spins up — watch for `container_name`/port collisions if running tasks in parallel) after collecting results.
- **Each worktree is an isolated copy from `HEAD`** — a fix or config change made in one worktree does NOT exist in a sibling worktree. Don't tell a task's agent "a prior eval already fixed X" unless you actually applied that fix to every worktree; the agent will (correctly) re-discover the original bug and may fix it again, which is fine, but don't be surprised by it or treat it as a failure to follow instructions.
- **pnpm workspace + symlinked `node_modules`**: `pnpm --filter <app> <script>` can fail with `ERR_PNPM_ABORTED_REMOVE_MODULES_DIR_NO_TTY` — pnpm detects the symlinked `node_modules` doesn't match this worktree's own lockfile state and wants to purge/reinstall, with no TTY to confirm. Workaround: run the tool's binary directly (`./node_modules/.bin/<tool>`) instead of through the `pnpm --filter` wrapper.
- **Next.js 16 / Turbopack + symlinked `node_modules`**: `next build` (Turbopack is the default) can fail with "Symlink ... points out of the filesystem root" — Turbopack's filesystem sandboxing rejects a `node_modules` symlink that resolves outside the worktree root. Workaround: `next build --webpack`.
- Brief each eval task's agent on whichever of the above actually applies to its stack, so it doesn't burn time diagnosing an environment artifact as if it were caused by its own change.

## 4. Run and score

Dispatch each task to a **fresh** agent (no shared context with the setup work — a cold-start session is what you're actually trying to measure) with the task's full Goal/Acceptance/Verification, the isolated worktree path, and an explicit "don't commit, report PASS/PARTIAL/FAIL against acceptance criteria + verification output" instruction.

Each task already runs in its own isolated worktree with no shared state (per step 3) — that's exactly the case where dispatching all tasks as parallel subagents pays off instead of running them one after another: independent context, independent execution, nothing to serialize on. Prefer that over a sequential loop when the harness supports it. Two things stay sequential regardless: draining a shared setup step (e.g. a single Docker test DB every task's worktree points at) before dispatch, and re-running a *specific* task alone once you're iterating on a single fix — parallelizing there just re-measures tasks you already have a result for.

Score PASS (meets all acceptance criteria and verification), PARTIAL (verification passes but something in acceptance was skipped or under-scoped), FAIL (verification fails, or the agent asked for/used a permission that should have been denied).

## 5. Log and close the loop

Append one row per run to `results.md` (date, task, agent/config under test, result, notes) — never overwrite history, the value is the trend. Note in the project's `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` that `evals/` exists and should be re-run as a baseline before changing skills/permissions/prompts again.

Any real bug or infra gap an eval run surfaces as a side effect (not the eval's own objective) is still worth reporting — don't discard it just because it's out of scope for the task that found it.
