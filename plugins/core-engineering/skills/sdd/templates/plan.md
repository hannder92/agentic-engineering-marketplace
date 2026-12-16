---
spec: ./spec.md
size: M
approved: null # YYYY-MM-DD after the single approval
---

# Plan: <feature name>

## Approach

<!-- How it fits the existing architecture: modules touched, data flow, contracts. -->

## Decisions

<!-- Only costly-to-reverse choices. Link an ADR for L. -->

| Decision | Options considered | Chosen and why |
|---|---|---|

## Data and contract changes

<!-- Schema changes + migration (reversible or forward-fix plan), API/event contract changes, env vars. "None" is a valid answer. -->

## AC → test matrix

| AC | Test level | Test (file › name) | Status |
|---|---|---|---|
| AC-1 | unit / integration / E2E / eval | | NOT RUN |

## Tasks

<!-- Ordered, test-first, each finishable and verifiable in one sitting. Tick as you go. -->

- [ ] 1. Failing test(s) for AC-1
- [ ] 2. Implement AC-1
- [ ] 3. …
- [ ] N. Full quality gate + feature-e2e-test (user-facing)

## Risks and rollout

<!-- Only when touching production data, money, auth, or public contracts: risk, mitigation, rollback. -->
