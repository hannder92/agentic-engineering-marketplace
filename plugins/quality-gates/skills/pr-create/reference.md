# PR Review Reference (AI-first rubric)

Use in Phase 2 of `pr-create`. Every finding must cite **file path** (and line range when possible). Lens definitions (Architecture, Design, Code, Concurrency, APIs, Database, Performance, Security, Observability, Testing) live in `pr-review`'s Phase 3 — read that instead of a second copy here. This file covers only what's specific to `pr-create`'s interactive fix-and-ship workflow.

## Severity scale

`pr-create` needs an actionable, gate-driving label per finding (does the ship gate in Phase 3 block or not?), not just a descriptive one — that's why it differs from `pr-review`'s 🔴🟠🟡🟢💡 scale, which describes an audit report with no gate to drive. When both skills run on the same diff, map between them like this:

| `pr-create` level | Meaning | Gates Phase 3 ship? | Maps to `pr-review` |
|-------|---------|----------|----------|
| **BLOCKER** | Must fix before merge — security, data loss, broken AC, failing tests | Yes | 🔴 Blocking |
| **ISSUE** | Should fix in this PR — maintainability, missing tests for new behavior | Yes | 🟠 High / 🟡 Medium |
| **NIT** | Style/preference; safe to batch | Optional batch | 🟢 Low / 💡 Nit |
| **PASS** | Explicitly good — note in strengths | No | (noted in Positive aspects) |

## Mapping review → PR template

When filling the project PR template, map evidence as follows:

| Review output | Typical template section |
|---------------|---------------------------|
| Feature brief (what/why) | Description / Summary |
| Commit list & file areas | Changes made |
| Test command results | Testing / Test plan |
| BLOCKER/ISSUE resolved or deferred | Notes for reviewer |
| UI screenshots needed | Screenshots (ask user if not available) |
| Related spec/issue | Related issue / task |

## Remediation option quality bar

Each Phase 3 option must be actionable, scoped (trivial/moderate/large), and trade-offs explicit.
