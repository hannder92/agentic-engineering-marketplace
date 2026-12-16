---
name: pr-resolve
description: Runs a pr-review-grade audit against an open PR's diff, then automatically fixes and pushes the findings that are safe and mechanical to auto-resolve (lint/type errors, dead code, missing straightforward tests, naming, docs/type drift, well-scoped correctness bugs) — while always escalating Blocking/High-severity findings and anything touching security, secrets, auth, migrations, or a public API contract to the user instead of auto-fixing them. Use for /pr-resolve, "auto-fix this PR", "resolve the review findings and push", or when the user wants a review that closes its own loop instead of stopping at a report. Requires an existing open PR on a non-default branch; never pushes to main/master and never force-pushes.
---

# PR Resolve (review → auto-fix → push)

Closes the loop that `/pr-review` deliberately leaves open: instead of stopping at a
report, this skill triages the findings, auto-fixes and pushes the ones that are safe
to fix without a human deciding the approach, and hands the rest to the user in the
normal review format. It does not replace `/pr-review` or `/pr-create` — it's a third
mode for when the user wants automation on the mechanical tail of a review instead of
approving every finding one by one.

**Governing discipline:** this skill pushes to a shared branch, which `agentic-engineer-it`
classifies as an outward-facing action. Read it if you haven't — the auto-fix
eligibility rule below is that discipline applied concretely to this workflow, not a
substitute for it.

## Inputs

| Input | Default |
|-------|---------|
| PR | current branch's open PR (`gh pr view --json number,headRefName,baseRefName`); or a PR number passed as an argument |
| Mode | interactive (default) — one confirmation before the push; `--auto` — no confirmation, for unattended/CI use. The auto-fix eligibility rule below applies identically in both modes; `--auto` only skips the pre-push confirmation, it never widens what's eligible for auto-fix. |

## Preflight

```bash
gh pr view <PR> --json number,state,headRefName,baseRefName,mergeable,mergeStateStatus
git fetch origin
git log --oneline origin/<base>..origin/<head>
```

Stop and report, do not proceed, if any of these is true:
- The PR is closed or merged.
- `headRefName` is the repo's default branch (this skill only ever pushes to a PR's
  own feature branch, never to main/master directly).
- `mergeStateStatus` is `DIRTY`/`CONFLICTING` — resolve the conflict first; this skill
  does not do conflict resolution.
- The local working tree has uncommitted changes on the PR branch — `git status` first
  per `agentic-engineer-it`; ask before doing anything that would touch them.

## Step 1 — Review

Run `/pr-review`'s full pipeline (Preflight through Phase 5) unchanged against
`<base>...<head>` — same lenses, same severity scale, same reasoning-quality bar. Don't
re-derive a lighter review here; a fix is only as good as the finding behind it.

## Step 2 — Triage

Sort every finding into exactly one bucket. When a finding could plausibly fit either,
put it in **Human review** — the cost of an unnecessary escalation is a few seconds of
the user's time; the cost of a wrong auto-fix is a bad change shipped under their name.

### Auto-fix eligible

- 💡 Nit and 🟢 Low severity, always.
- 🟡 Medium severity **only** when the fix is mechanical and local: dead code removal,
  naming, docs/type drift (types don't match runtime behavior, or a comment is stale),
  a straightforward missing test for behavior that already exists and is easy to
  assert, an obvious null/undefined/empty-case guard with one unambiguous correct fix.
- Never Nit/Low/Medium if the finding is in the Security, Observability, or Database
  lens, or if applying it would touch an env var, credential, migration file, or auth
  code path — severity alone doesn't clear those, the lens does.

### Human review only (never auto-fixed, regardless of mode)

- Every 🔴 Blocking and 🟠 High finding.
- Every finding in the Security lens, regardless of severity.
- Every finding that changes a public API contract, a database schema, or an auth flow.
- Every finding where a correct fix requires a judgment call between more than one
  reasonable approach (the review said *what's* wrong but not a single obvious *how*).
- Every finding you are not highly confident about. "Probably right" is not a bar for
  code that pushes itself.

## Step 3 — Apply and verify

For the auto-fix-eligible set, group by logical concern (mirror `agentic-engineer-it`'s
minimum-blast-radius rule) and apply in small batches, not one giant commit:

1. Apply one batch.
2. Run the project's real gates (lint, type-check, tests, build — read `package.json`/
   `Makefile`/`AGENTS.md` for the actual commands, don't assume).
3. If gates pass: commit with a message naming the finding(s) fixed (conventional
   commits if the repo uses them).
4. If gates fail: revert that batch's changes, move the finding(s) back to **Human
   review** with a note that an automated fix was attempted and didn't verify clean —
   do not retry with a different approach, that's a judgment call now.

Repeat until every auto-fix-eligible finding has been applied-and-verified or
reverted-and-escalated.

## Step 4 — Push

- Interactive mode: show the batch of commits (`git log --oneline <base>..HEAD`) and
  ask once — "push these N verified fixes to PR #<X>?" — before pushing. This mirrors
  `/pr-create`'s single ship-gate confirmation rather than a per-fix ask, since every
  fix was already gated on passing the real test suite.
- `--auto` mode: push without that confirmation. Invoking `/pr-resolve --auto` is
  itself the user's standing authorization for this run's pushes — it is not license to
  loosen the auto-fix eligibility rule above, which stays identical in both modes.
- Always: `git push origin HEAD` (plain push to the existing PR branch). Never
  `--force`, never push to the base/default branch, never rewrite history that's
  already on the remote.
- If nothing was auto-fix eligible, or nothing survived verification, skip the push
  and say so — don't push an empty or no-op commit.

## Step 5 — Report

Comment on the PR (`gh pr comment <PR> --body "..."`) and summarize in chat:

```markdown
## /pr-resolve summary

### Auto-fixed and pushed (<N>)
- [severity] finding — file:line — one-line description — commit <sha>

### Left for human review (<M>)
- [severity] finding — file:line — why it wasn't auto-fixed (lens/severity/judgment-call)

### Gates run
- `<command>` → pass/fail, per batch
```

For the "Left for human review" list, keep the full finding detail (problem, why it
matters, evidence, recommendation) from `/pr-review`'s Phase 3 format — the user should
be able to act on it without re-running the review.

## Related skills

| Situation | Load instead |
|-----------|------|
| Want a read-only report, no auto-fix or push | `pr-review` |
| Want to approve every fix individually before it's applied | `pr-create` |
| Diff touches UI files | `design-gate` Mode B runs as part of Step 1's review; its findings are triaged the same way as any other lens |
| General push/merge/secrets discipline | `agentic-engineer-it` — this skill is that discipline applied to one specific workflow |

## Do NOT

- Do not widen the auto-fix eligibility rule based on the `--auto` flag — that flag
  only removes the pre-push confirmation, never the triage boundary.
- Do not batch unrelated fixes into one commit — small, individually revertable
  commits are the point.
- Do not retry a failed auto-fix with a different approach — one failed verification
  moves the finding to human review, full stop.
- Do not force-push, rewrite PR branch history, or push to the default branch.
- Do not fabricate a "gates passed" result — if a gate can't be run (missing tooling,
  no test DB), say so and escalate the affected findings instead of skipping
  verification silently.
