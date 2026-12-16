---
name: feature-e2e-test
description: Tests one feature end to end across all of its meaningful variants — derives a variant matrix (roles, states, inputs, boundaries, errors, devices, locales, concurrency), automates the highest-value paths as real E2E/integration tests, drives the running app to confirm behavior, and reports a pass/fail matrix with evidence. Use when asked to test a feature "from start to finish", "all its variants/cases", for /feature-e2e-test, before shipping a user-facing feature, or when unit tests pass but nobody has exercised the real flow. Not for coverage-of-diff audits (use test-gate); SDD features seed it with their acceptance criteria (sdd).
---

# Feature E2E Test

**Goal:** prove that a feature works for a real user through the real stack — UI, API, persistence, side effects — in every variant that matters, and leave behind automated tests that keep proving it.

Evidence beats confidence: a variant is PASS only when a test or a recorded run shows it.

## Inputs

| Input | Default |
|---|---|
| Feature | inferred from branch name, `specs/<feature>/spec.md` (or legacy `1-spec.md`), PR description, or the user's words — ask if still ambiguous |
| Acceptance criteria | spec ACs (`AC-N`, or legacy `AC-N.M`) when present; otherwise derive and confirm them in Phase 1 |
| Environment | local dev server + test database. Never run against production; never use production credentials |
| Depth | `standard` (all P0 + P1 automated, P2 listed). `full` on request (automate P2 too) |

## Phase 0 — Discover the test harness

Read before writing anything:

- `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` / `constitution.md` → canonical test, dev, seed commands and test-only env files (e.g. `.env.test`).
- `package.json` / `Makefile` / equivalent → existing E2E runner (Playwright, Cypress, Vitest browser mode, pytest, Go `httptest`…), unit/integration runners.
- Existing E2E tests → fixtures, auth helpers, page objects, data factories, naming, folder layout. **Reuse them**; do not introduce a second runner or style.
- How the app starts and how test data is seeded/reset.

If there is no E2E runner: for web apps propose Playwright (`@playwright/test`) and **ask before adding the dependency**. For APIs, use the existing integration-test runner against a real server instance.

## Phase 1 — Model the feature

Write a short **feature model** (≤15 lines):

- Entry points (routes, screens, API endpoints, jobs, webhooks).
- Actors and roles (anonymous, user, admin, other tenant…).
- Main flow, step by step, ending in an observable outcome.
- State that matters before/after (DB rows, cache, emails, payments, files, analytics events).
- External dependencies and how tests isolate them (test mode keys, mocks at the network boundary only, local emulators).
- Acceptance criteria list (from spec or derived). Derived ACs must be confirmed with the user when they encode a product decision.

## Phase 2 — Build the variant matrix

Walk every dimension in [references/variant-catalog.md](references/variant-catalog.md) and keep only variants that can plausibly behave differently. Combine dimensions with pairwise thinking — not a full cartesian product — and add explicit combos only where risk concentrates (e.g. "admin + expired session + mobile").

Prioritize each row:

- **P0** — main happy path per role, money/data-integrity paths, auth/authorization boundaries, anything an AC names.
- **P1** — validation and error paths, empty/limit states, recoverable failures, responsive breakpoints for UI features.
- **P2** — rare combinations, cosmetic states, exotic locales/devices.

Record the matrix with [templates/test-report.md](templates/test-report.md) (columns: ID, variant, priority, AC, test type, status, evidence). Show it to the user before implementing when it has more than ~25 rows or contains product-decision ACs.

## Phase 3 — Automate

Choose the cheapest test level that still proves the behavior:

| What must be proven | Level |
|---|---|
| User-visible flow, navigation, rendering by role/device | E2E (browser) |
| Contract, status codes, authz, validation, idempotency | API integration against a real server |
| Persistence, constraints, transactions, migrations | Integration with a real test DB |
| Pure branching logic behind many variants | Unit / parameterized tests |

Rules:

- One test per variant **or** a parameterized table; name tests after the variant ID and behavior (`V07 admin cannot refund an already-refunded order`).
- Assert outcomes the user or system observes (visible text, URL, response body, DB row, emitted event), not implementation details.
- Prefer accessible selectors (role, label, text) over CSS/XPath; no fixed `sleep` — wait on conditions.
- Each test creates and cleans its own data; tests must pass in any order and in parallel.
- Mock only at the process boundary (third-party HTTP, payment provider test mode, email sink). Never mock the code under test.
- Follow TDD where the feature is still being built: write the failing variant test first, then the code.

## Phase 4 — Execute and observe

1. Run the new and related tests; then run the project's full quality gate as documented in `AGENTS.md`.
2. Drive the running app for P0 variants that automation cannot fully judge (layout, copy, motion, focus order). Use the host's browser automation when available; capture screenshots or a short recording as evidence. Re-snapshot before every interaction — refs go stale.
3. Re-run any failing test once to separate flaky from failing. A test that fails then passes is **FLAKY**, not PASS; report it and its suspected cause.
4. For each failure, find the root cause before changing anything. A product bug is reported (and fixed only if the user asked for fixes); a wrong test is corrected with the reason stated.

## Phase 5 — Report

Fill [templates/test-report.md](templates/test-report.md) and give the user:

- Matrix summary: counts of PASS / FAIL / FLAKY / BLOCKED / NOT RUN by priority.
- Every FAIL with reproduction steps, expected vs actual, and evidence (test name + output excerpt, screenshot path).
- Gaps: variants left unautomated and why; environment limits (e.g. "payment webhook only simulated").
- Commands run with real results. Never write "should pass".

Verdict: **Ready** (all P0/P1 PASS), **Ready with gaps** (P0 PASS, listed P1 gaps accepted by the user), or **Not ready** (any P0 FAIL/BLOCKED).

## Guardrails

- Test environments only. Stop and ask if the only available target is production or shared staging with real users.
- Never print or commit secrets; use the repo's documented test env files.
- Do not delete or weaken existing tests to get green. Do not add `skip`/`only` without saying so in the report.
- Ask before adding dependencies, changing CI configuration, or seeding shared databases.

## Related skills

| Situation | Skill |
|---|---|
| Coverage vs changed lines, weak-test audit on a diff | `test-gate` |
| Feature has an SDD spec | `sdd` — seed the matrix from its ACs and write statuses back to `plan.md` |
| UI consistency, responsive and a11y review | `design-gate` (Mode B; plus any host-installed a11y skill if available) |
| Starting and driving the app | repo dev-server script (`package.json` / `Makefile` / `AGENTS.md`) + host browser automation |
| Review and ship the branch afterwards | `pr-review`, `pr-create` |
