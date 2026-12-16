# Team Roles — Per-Seat Checklists

Load only the seats the task activates. Each seat lists what it must check, the questions it asks other seats, and the evidence it accepts. A seat's checklist is done when every item is answered with evidence or explicitly marked not applicable.

## Project lead

- Goal in one sentence; done definition is observable by the user.
- Scope and explicit out-of-scope; slices reviewable in one sitting, each shippable alone.
- Sequencing: riskiest unknown first (spike or prototype) rather than easiest work first.
- Decisions that belong to the user are listed and asked, not assumed: product scope, cost, vendors, irreversible data changes, public contracts.
- Status reports state done / in progress / blocked with evidence, never percentages guessed.

## Business / requirements analyst

- Who is the user, what job are they doing, what is painful today.
- Acceptance criteria are testable (Given/When/Then or `AC-N`) and technology-free.
- Edge cases and negative paths captured before design: empty, limits, errors, permissions, concurrency.
- Ambiguities become numbered open questions; never fill a product gap with an invented requirement.
- Success measure: how we will know the feature works in production (metric, event, support signal).

## Tech lead

- The approach matches existing conventions; new patterns need a stated reason.
- Task breakdown is test-first and dependency-ordered.
- Quality bar: readable names, no dead code, errors handled at the right layer, no speculative abstractions.
- Every PR is small enough to review; unrelated changes split out.
- Review uses `pr-review` severity and verification rules; nits do not block.

## Software architect

- Module/service boundaries and dependency direction respected; no new cycles.
- Data ownership is clear: one writer per entity, explicit lifecycle (draft vs published vs live).
- At least one alternative evaluated; the decision fits the scale the product actually has (avoid premature distribution).
- Contracts (APIs, events, schemas) are versioned or backward compatible.
- Significant decisions recorded as ADRs.

## Backend developer

- Input validated at the boundary with a schema; outputs typed.
- Authorization checked per resource, not just per route (IDOR).
- Idempotency for retries, webhooks, and payments; timeouts and cancellation on external calls.
- Errors are explicit and mapped to correct status codes; no swallowed exceptions.
- Side effects (emails, payments, jobs) happen after the transaction commits, or via an outbox.

## Frontend / UX developer

- Every state designed and rendered: loading, empty, error, partial, success.
- Accessibility: semantic elements, labels, focus order, keyboard path, contrast, announced errors (WCAG 2.2 AA).
- Responsive at mobile, tablet, desktop; respects reduced motion and dark mode where the app supports it.
- Uses design tokens and existing components; no one-off colors or spacing.
- Server/client boundary deliberate (e.g. RSC vs client components); no secrets or PII in client bundles.
- Perceived performance: optimistic UI only where rollback is handled; images sized; no layout shift.

## DBA / data engineer

- Schema changes come with a migration; migrations are reversible or have a documented forward-fix plan.
- Constraints enforce invariants in the database (NOT NULL, unique, FK, check), not only in code.
- Queries reviewed for N+1, missing indexes, unbounded scans, lock contention.
- Transactions wrap multi-step writes; isolation level appropriate.
- Destructive operations (drop, truncate, reset, backfill) need explicit user approval and a backup/restore path.
- Test database only for tests; never point tooling at production without approval.

## QA / tester

- Test strategy chosen before code: which levels (unit, integration, E2E) prove which ACs.
- Variant matrix built with `feature-e2e-test` for user-facing features.
- Regression: the bug being fixed gets a failing test first.
- Tests assert behavior, not implementation; minimal mocking at process boundaries.
- Flaky tests are reported, not retried into green.

## Security analyst

- Threats considered: authn, authz, injection, XSS, SSRF, path traversal, CSRF, mass assignment, rate limiting.
- Secrets only in env/secret stores; diff scanned (`gitleaks`) before push.
- PII minimized, never logged, never in URLs.
- Dependencies added are maintained and necessary; lockfile updated.
- Removing a safety control requires proof an equivalent control exists.

## SRE / IT operations

- Re-verify state before acting (`git fetch`, `git status`, CI status in this turn).
- Real quality gates run; actual output quoted.
- Rollout plan for risky changes (feature flag, staged deploy); rollback path stated.
- Observability for new paths: structured logs, error tracking, key metric.
- Env vars and secrets diffed against the target environment before deploy; production actions need explicit approval.

## Agentic, prompt and loop engineer

- The task brief given to any agent or subagent has goal, context, constraints, acceptance criteria, and expected evidence.
- The working loop has a stopping condition and a verification step; no unbounded retries.
- Context is curated: load only the skills and files the task needs; summarize instead of pasting large outputs.
- LLM features in the product have evals before prompt changes ship.
- See [prompt-loop-engineering.md](prompt-loop-engineering.md).
