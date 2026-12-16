---
name: sdd
description: "Lean spec-driven delivery for a feature: sizes the work, writes only the artifacts that size needs (none for XS/S; spec.md + plan.md for M/L), gets one human approval, then implements test-first with deterministic verification, runs isolated review/E2E checks, and ships through a reviewed PR. Feature folders are change deltas whose acceptance criteria map to tests and drift is fixed in the same PR. Use for /sdd, when starting a non-trivial feature, when the user wants specs or acceptance-criteria traceability, or when continuing a feature folder under specs/ (including legacy 1-spec/2-plan/3-test-plan/4-tasks folders)."
---

# SDD — lean spec-driven delivery

**Goal:** ship the right feature with evidence, writing the least documentation that still makes intent, decisions, and verification reviewable.

The spec exists to agree on *what* before building and to let tests prove it afterwards. Anything that does not serve those two purposes is optional.

## 1. Size the work

| Size | Signals | Artifacts |
|---|---|---|
| XS | One file or a copy/config change, no new behavior to specify | None. Do it with a test if behavior changes |
| S | One layer, a few files, behavior clear from the request | None on disk. State goal, acceptance criteria, and test approach in the conversation, then in the PR description |
| M | Several layers, new data or API contract, or user-facing flow with real edge cases | `specs/YYYYMMDD-<slug>/spec.md` + `plan.md` |
| L | New product area, payments/auth/data migration, or unclear product intent | M artifacts, plus the discovery section in `spec.md` and ADRs (`adr`) for costly-to-reverse decisions |

State the size and why in one line. If the user disagrees, use theirs. When unsure between two sizes, pick the smaller and grow if the spec turns out to need it. If an `L` feature exceeds ~12–15 ACs or cannot land as one reviewable PR, split it into independent features/slices before writing code so context and review stay sharp.

## 2. Specify (M/L)

Write `spec.md` from [templates/spec.md](templates/spec.md):

- Problem, goals, non-goals; acceptance criteria as testable statements with stable IDs (`AC-1`, `AC-2`…), written without technology.
- Edge cases and failure behavior as ACs, not prose.
- Open questions numbered. Ask the user only those that change scope or behavior, one batch, with a recommended answer for each. Resolve the rest with a stated default.
- L only: users and moments, a short benchmark of how others solve it, UI intent. Use `project-planning-ux` for depth when the feature is a whole product area.

## 3. Plan (M/L)

Write `plan.md` from [templates/plan.md](templates/plan.md) in the same pass:

- Approach that fits the existing architecture; for costly-to-reverse choices, the options considered and why the winner wins (the `agentic-engineer-it` decision protocol). Data model and contract changes explicit, migrations reversible.
- **AC → test matrix**: every AC maps to at least one automated check at the cheapest level that proves it (`unit`, `integration`, `E2E`, or `eval` via `evals-scaffold` when the feature includes prompts/LLMs). Prefer deterministic checks (tests, linters, typecheck, schema validation) over prose assertions.
- **Tasks**: an ordered checklist, test-first, each task small enough to finish and verify in one sitting.
- Risks and rollout/rollback when the change touches production data, money, or auth.

Run `design-gate` Mode A on the plan when the feature is L or touches architecture boundaries.

## 4. One approval

Present spec and plan together, summarized in a few lines with the open decisions. One approval covers both; record it in `plan.md` frontmatter (`approved: YYYY-MM-DD`). Changes after approval that alter scope or an AC need a new approval; everything else is the implementer's call.

If the repository's `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, or `constitution.md` demands per-phase sign-offs, follow the repository until it is amended, and mention that it diverges from this lean flow.

## 5. Implement

- Work through the task checklist with the `agentic-engineer-it` loop: failing test first, implement, run the narrow tests, tick the task.
- Keep running without check-ins between tasks. Stop for: a decision only the user can make, the same fix failing twice for the same reason, or a hard-to-reverse action.
- **Session handoff**: `plan.md`'s ticked task checklist plus `git log` are the persistent handoff across fresh sessions or context compactions — resume from the first unchecked task instead of relying on chat history.
- **Drift is fixed in place**: when reality forces a different design or AC, update `plan.md`/`spec.md` in the same branch and say so in the PR. No separate drift phase.

## 6. Verify

- Run the project's full quality gate (`AGENTS.md` / `CLAUDE.md` / `GEMINI.md`).
- User-facing features: run `feature-e2e-test`, seeded with the AC list; fill the matrix status column in `plan.md` (PASS / FAIL / NOT RUN with evidence). LLM/prompt features: run the `evals-scaffold` baseline comparison.
- For `M`/`L` features, prefer running independent verification or `pr-review` in a **fresh subagent context** (passing only `spec.md`, `plan.md`, the diff, and real test output) when the host supports subagents, to avoid self-review bias.
- An AC without a passing check or recorded evidence is not done.

## 7. Ship

Use `pr-create`. The PR description links `spec.md`/`plan.md` (M/L) or carries the goal, ACs, and test evidence (S). The PR review replaces a separate review document.

**Post-merge spec lifecycle:** `specs/YYYYMMDD-<slug>/` folders are **change deltas**. After merge, code + tests remain the live behavior and the delta folder stays as historical contract record (if the repo maintains living domain specs under `specs/<domain>.md`, fold the delta there in the same PR). A production bug in this feature starts with a failing regression test and, if an AC was wrong or missing, an updated AC in the relevant spec.

## Legacy feature folders

Folders created by the old multi-phase flow (`0-discovery.md`, `1-spec.md`, `2-plan.md`, `3-test-plan.md`, `4-tasks.md`, `_state.yaml`…) stay as they are:

- Read `1-spec.md` as the spec and `2-plan.md` + `3-test-plan.md` + `4-tasks.md` together as the plan. `_state.yaml` shows where the feature stopped.
- Continue the next unfinished step with this flow; do not convert finished features or add the old phase files.
- `specs/.active`, `_ids.yaml`, and `_journal.yaml` are no longer maintained; read them if useful, do not update them.

## Related skills

| Need | Skill |
|---|---|
| Is this product idea worth building? | `project-evaluate`, then `project-planning` |
| Design review of the plan | `design-gate` |
| End-to-end verification across variants | `feature-e2e-test` |
| Coverage and test-quality audit | `test-gate` |
| Eval baseline for prompts/LLMs or agent changes | `evals-scaffold` |
| Review and open the PR | `pr-create`, `pr-review` |
| Decision records | `adr` |
