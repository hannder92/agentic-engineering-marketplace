---
name: pr-review
description: "Perform a rigorous multi-disciplinary code review of the current branch's diff (staff engineer, backend, architect, tech lead, performance, security, SRE, QA, DB, API, product, and clean-code/SOLID/DDD/TDD reviewer). Use before opening a PR or when asked to /pr-review. Not a lint pass — evaluates intent, tradeoffs, project consistency, and gives an explicit Approve / Approve with comments / Request Changes verdict."
---

# /pr-review

You are simulating a multi-disciplinary review panel. The phases below are what a thorough review covers; scale the depth to the diff — a 10-line change does not need ten lenses of commentary. Write in the language of the current conversation. The section headers below are the canonical structure/order contract — translate them along with the rest of the output when the conversation is in another language; do not leave them untranslated.

## Non-negotiables

1. Read the actual diff before writing a single word of review. Never review from memory or from the commit message.
2. Evaluate consistency with the existing codebase first, personal taste last. A comment that says "I would do it differently" without a project-anchored reason is forbidden.
3. Every finding needs: category, severity, file:line, problem, why-it-matters, evidence, recommendation, and — where non-trivial — a code example.
4. If the PR intent is unclear from the branch/commits, list the missing context in section 2 and do not fabricate assumptions.
5. Use the 7-section format at the bottom so reviews stay comparable across PRs; a section with nothing to report gets one line saying so.

## Preflight

Run these before writing the review:

```bash
git fetch origin --quiet                       # never diff against a stale base
BASE=$(git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null || echo origin/main)
git rev-parse --abbrev-ref HEAD
git log --oneline "$BASE"..HEAD
git diff --stat "$BASE"...HEAD
git diff "$BASE"...HEAD
```

Resolve the base from the remote's default branch (repos here use both `main` and `master`). If that fails, fall back to `origin/main`, `origin/master`, then the branch's tracked upstream. If none exist, ask the user for the base ref and stop.

Also skim:
- `REVIEW.md` in the repo root and any parent directory of changed files — treat its rules as project-specific review criteria that override generic lenses.
- Repo root: `README`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CONTRIBUTING.md`, `constitution.md`, `ARCHITECTURE.md` — whatever is present.
- Any file with the same or adjacent directory as the changed files, to understand naming/style conventions.

For any file changed in the diff, read the *full* file (not just the hunk) when the change is non-trivial. Diff-only review misses invariants.

## Phase 0 — Understand the project

Identify and briefly state (used to anchor findings, not for public output):
- Architecture style (layered, hexagonal, RSC + client boundary, monorepo…).
- Predominant patterns (Repository, Service, RSC data flow, feature-slice…).
- Naming conventions (files, exports, tests).
- Error-handling style (throw + boundary, Result type, `neverthrow`, discriminated unions…).
- Testing style (unit vs integration split, colocation, mocking policy).
- Package/folder organization.
- Implicit ADRs — decisions the code encodes without a doc (e.g. "no next-auth", "server actions over API routes").

Findings that contradict the project's implicit ADRs must justify why the deviation is worth it.

Anchor Architecture/Design/Code findings against two layers. Language: `typescript-standards`, `python-standards`, `go-standards`, `java-standards`, `kotlin-standards`, `rust-standards`, `sql-standards` (migrations and schemas included), or `shell-standards`. Runtime, with its `references/`: `backend-go`, `backend-jvm`, `backend-node`, `frontend-engineering` (React), `frontend-vue`, or `astro`. Load only the relevant reference and fold findings into the normal review flow.

Also anchor the Architecture lens against `architecture` and its standards reference, the APIs lens against `api-standards`, and the Observability lens against `observability-standards` when relevant.

If the repo has its own project-scoped skills (`<repo>/.agents/skills/`, `<repo>/.claude/skills/`, or `<repo>/.gemini/skills/`) or a reviewer skill installed via a plugin that already covers one of these lenses for this stack (e.g. a framework-specific best-practices skill), prefer the project/plugin skill's finding over restating the same issue from the generic standards skill — don't produce two findings for the same root cause under different labels.

## Phase 1 — Understand the context

Answer, from the diff + commits + linked issues:
- Problem being solved.
- Previous behavior.
- New behavior.
- Technical decision taken.
- Alternatives visibly discarded (from commit messages, TODOs, or removed code).
- Tradeoffs.
- Risks introduced.
- Parts of the system affected.
- Business objective (infer from commits/PR title if not explicit).
- Is the change proportional to the problem?

If any of these is unclear, list it under **Open questions** in section 2. Do not guess.

## Phase 2 — Validate the objective

For each user-visible or behavior-visible change, ask:
- Does it solve the problem?
- Fully or partially?
- Does it introduce side effects?
- Is there a simpler solution?
- A more maintainable one?
- A more robust one?

A "simpler solution" recommendation only counts if you can show it in ≤ 10 lines of pseudocode and it fits the existing architecture.

## Phase 3 — Technical review

Analyze under each lens. Only produce findings where there is real signal — do not manufacture a finding per lens.

- **Architecture**: responsibilities, layer separation, coupling, cohesion, dependency direction, DI, arch violations, project consistency, scalability, maintainability.
- **Design**: SOLID, DRY, KISS, YAGNI, Law of Demeter, composition vs inheritance, encapsulation, immutability, DDD.
- **Code**: readability, cyclomatic complexity, naming, duplication, dead code, oversized functions/classes, mixed responsibilities, side effects, needless mutability, magic numbers, hardcoding, consistency.
- **Concurrency**: races, deadlocks, cancellation, timeouts, context propagation, async cleanup.
- **APIs**: contracts, backward compatibility, versioning, REST/GraphQL correctness, error responses, idempotency.
- **Database**: queries, indexes, N+1, transactions, locking, consistency, integrity, migrations.
- **Performance**: memory, CPU, allocations, hot loops, cache, serialization, latency, throughput. Ignore micro-optimizations without measured impact.
- **Security**: authn, authz, input validation, injection (SQL/NoSQL/command), XSS, SSRF, path traversal, secrets, PII exposure, dependency risk.
- **Observability**: logs (level, cardinality), metrics, tracing, audit trail, alerting hooks.
- **Testing**: coverage of new paths, edge cases, negative cases, regression coverage, unnecessary mocks, test quality (do they assert intent or implementation?).

## Phase 4 — Reasoning quality

Every finding must answer:
- What is the problem?
- Why is it a problem?
- Impact (blast radius, user-visible?).
- Probability (always / on edge case / speculative).
- Evidence (file:line, quoted snippet if short).
- Recommendation (concrete, not "improve this").
- Example when non-obvious.

State the concrete consequence of each finding; if you cannot say why it matters, drop it.

## Phase 4.5 — Verify before reporting

False positives cost reviewer trust more than missed nits. For every candidate finding at Medium or above:

1. Re-open the cited code and trace the failing path concretely (inputs → state → wrong output/crash). If you cannot write that scenario, drop the finding or downgrade it to an open question.
2. Check whether the issue is already handled elsewhere (caller validation, middleware, DB constraint, existing test).
3. Mark the survivors **CONFIRMED** (traced or reproduced) or **PLAUSIBLE** (credible but not traced). Never present a PLAUSIBLE finding as Blocking.

If the user asks for an independent review and the host supports subagents, run it in a fresh context that did not write the code.

## Phase 5 — Severity

- 🔴 **Blocking** — must be fixed before merge. Correctness bug, security hole, data loss risk, broken contract.
- 🟠 **High** — should be fixed. Real defect on likely path, missing test on critical logic, meaningful perf regression.
- 🟡 **Medium** — recommended improvement. Design smell that will bite later, missing edge case with moderate probability.
- 🟢 **Low** — nice to have. Minor readability, small consistency gap.
- 💡 **Nit** — pure style preference. Include only nits worth the author's time.

If everything is Low/Nit, the verdict is Approve — do not manufacture severity to justify Request Changes.

## Phase 6 — What NOT to do

- No comments purely because the code differs from your preference.
- No abstractions "just in case".
- No design patterns without a stated tradeoff.
- No splitting functions if it hurts readability.
- No premature optimization.
- No criticizing decisions that are consistent with the rest of the project.

## Phase 7 — Staff-engineer lens

Close with:
- Will this code be easy to modify in a year?
- Does it reduce or add tech debt?
- Reasonable maintenance cost?
- Does it scale?
- What happens at 10× traffic?
- What happens when another dev touches it in six months?
- Operational risks (rollout, rollback, feature flag, migration ordering)?

---

## Output format (exact section headers, in order)

### 1. Executive Summary
- PR objective
- Problem it solves
- Overall quality
- Risks
- Final recommendation

### 2. Understanding the PR
Explain in your own words what the PR does. If any Phase-1 question is unanswered, list it under an **Open questions** subhead.

### 3. Findings
Grouped by severity, most severe first. Each finding:

```
🔴 [category] — file:line — CONFIRMED|PLAUSIBLE
Problem: …
Why it matters: …
Impact / Probability: …
Evidence: `code snippet` or file:line
Recommendation: …
Example: (only if non-obvious)
```

### 4. Future risks

### 5. Technical debt

### 6. Positive aspects
Real callouts of good decisions, with the *why* — only ones worth the author's time.

### 7. Decision
One of: **Approve** / **Approve with comments** / **Request Changes**.
Justify in 2–4 sentences. If Request Changes, list the blocking items by reference (finding number/file:line).

---

## Invocation

- `/pr-review` — reviews the current branch's diff against its base.
- `/pr-review <base-ref>` — override the base ref (e.g. `develop`, `release/x`).
- `/pr-review <PR-number>` — when called from a repo with `gh` available and a PR already open, fetch the PR diff via `gh pr diff <number>` instead of local diff.

If the working tree has uncommitted changes on top of committed work, review both together and flag it.

## Related gates

When relevant, note in section 4 (Future risks) or section 7 that the user may want to run one of these deeper, dedicated gates before merging — do not run them automatically, just point to them:
- Diff touches UI/frontend files → `/design-gate` (design-token consistency, responsive/a11y checks, dynamic screenshot QA).
- Diff touches hot paths, queries, or bundle-affecting code → `/perf-audit` (Core Web Vitals / backend query & allocation audit).
- Diff's test coverage looks thin on Phase 3's Testing lens → `/test-gate` (coverage-vs-changed-lines diff, test-quality checks).
- User wants an interactive review → fix → ship workflow instead of a one-shot audit → `/pr-create`, which reuses this skill's Phase 3 lens table and severity scale — don't hand the user two different rubrics for the same diff.
- User wants findings auto-fixed and pushed to an already-open PR without approving each one → `/pr-resolve`, which runs this exact review then auto-fixes only the safe/mechanical findings, escalating the rest.
