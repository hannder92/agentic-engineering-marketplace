---
name: test-gate
description: "Test coverage and quality gate — runs the project's test suite, diffs coverage against changed lines, flags weak tests (implementation-asserting, over-mocked, missing edge cases, flaky patterns). Use before opening a PR or when asked to /test-gate. Gives an explicit Approve / Approve with comments / Request Changes verdict."
---

# /test-gate

Validates that the tests accompanying a diff actually cover and verify the behavior that changed — not just that a test suite exists and passes. Output language matches the current conversation.

## Preflight

```bash
git fetch origin --quiet
BASE=$(git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null || echo origin/main)
git diff --stat "$BASE"...HEAD
git diff "$BASE"...HEAD
```

`BASE` is the remote's default branch (repos here use both `main` and `master`). If it cannot be resolved, use the branch's tracked upstream; if none exists, ask the user for the base ref and stop.

Identify the project's test runner and coverage tool from its config (`package.json` scripts, `go test`, `cargo test`, Gradle test task). Run the full suite plus coverage if a coverage command exists:

```bash
# examples — use whatever the project actually defines
npm test -- --coverage
go test -cover ./...
cargo tarpaulin        # if configured
./gradlew test jacocoTestReport
```

If coverage tooling isn't configured, state that explicitly and fall back to manual inspection of changed-lines-vs-test-coverage from reading the diff.

## Phase 1 — Coverage of the actual change

- Map the changed observable behaviors and their failure modes to tests or other executable checks. Prioritize public contracts, authorization, persistence, concurrency, and regressions. A changed private helper does not require its own test when existing behavior tests cover the risk.
- Coverage percentage alone is not the goal. Confirm that consequential changed paths are exercised by assertions that would fail if the behavior regressed; do not count a line hit as proof of correctness.
- Removed code should have its now-dead tests removed too, not left as passing tests for code that no longer exists.

## Phase 2 — Test quality

For each new/changed test:

- **Behavior vs implementation**: does the assertion describe an outcome a caller would observe (return value, state change, side effect, HTTP response), or does it assert on internal call counts/private state in a way that would break on a harmless refactor? Flag implementation-coupled tests.
- **Mocking discipline**: is every mock/stub necessary? A test that mocks the thing it's supposed to be testing (mocking the function under test's own dependency to always return the expected answer) proves nothing. Prefer real objects/fakes over mocks where the collaborator is cheap to construct.
- **Edge/negative cases**: beyond the happy path — empty input, boundary values, error/failure responses, unauthorized access, concurrent access if relevant. Absence of a negative-path test for a function that has an obvious failure mode (validation, auth, not-found) is a real gap, not a nit.
- **Flaky patterns**: fixed `sleep()`/timeout-based waits instead of proper wait-for-condition; tests sharing mutable global/module state without reset between runs; tests depending on execution order; tests depending on wall-clock time or random values without a fixed seed.
- **Clarity**: test names describe the scenario and expected outcome, not just "test1"/"works". Arrange-Act-Assert (or equivalent) structure is legible without needing to trace through helper indirection.

## Phase 3 — Verdict

Same discipline as `/pr-review`: every finding needs file:line, why it matters, and a concrete recommendation (what test to add, or what assertion to change) — not "add more tests."

### Output format

```
## Test Gate

### Suite result
<pass/fail, coverage summary if available>

### Coverage gaps
🔴/🟠/🟡 file:line — <what changed with no covering test>
Recommendation: <the specific test case to add, described concretely>

### Test quality findings
🔴/🟠/🟡 [category] — file:line
Problem: …
Why it matters: …
Recommendation: …

### Verdict
**Approve** / **Approve with comments** / **Request Changes**
Justification in 2-4 sentences.
```

## Invocation

- `/test-gate` — runs against the current branch's diff against its base.
- `/test-gate <base-ref>` — override the base ref.

## Do NOT

- Do not demand 100% coverage as a blanket rule — judge by whether the changed behavior is actually verified, not by a coverage percentage threshold unless the project has one.
- Do not flag a test for using a mock when the collaborator genuinely can't be exercised for real in a unit test (external paid API, non-deterministic system clock, etc.) — that's correct mocking, not a finding.
- Do not manufacture findings to justify Request Changes when the tests genuinely cover the change well.
