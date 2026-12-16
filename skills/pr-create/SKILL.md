---
name: pr-create
description: "Interactive PR workflow (review -> fix -> gitleaks -> commit/push/PR), plus --resolve mode to auto-fix safe mechanical findings on open PRs. Use for /pr-create, shipping a branch, or auto-fixing a PR."
---

# PR Create (AI-first)

End-to-end **review → fix → ship** workflow. The agent does the analysis; the user approves twice: which fixes to apply, and one ship preview covering commits, push, and PR.

**Review rubric:** [reference.md](reference.md)  
**Review report template:** [templates/review-report.md](templates/review-report.md)  
**Fallback PR template:** [templates/default-pr-template.md](templates/default-pr-template.md)  
**Resolve mode (existing open PR):** [references/resolve.md](references/resolve.md) — load on `/pr-create --resolve` (or "auto-fix this PR and push") to review an open PR, auto-fix safe mechanical findings in small verified commits, push to the PR branch, and escalate Blocking/High/security/contract findings to the user.

## Hard rules

- Commit, push, and open the PR only after the user approves the ship preview (Phase 4). Fixes are applied only after Phase 3 approval.
- **Never** update git config or run destructive git commands (`reset --hard`, force-push to `main`/`master`, etc.) unless the user explicitly requests it.
- **Never** commit secrets (`.env`, credentials, tokens). Warn if they appear in the diff.
- Stage only files tied to approved fixes — no `git add .` / `git add -A` unless the user asks for a full-tree commit.
- Prefer **conventional commits** when the user approves commits (see Phase 4).
- **Always** use the **project's PR template** for the PR body (see PR template policy below).
- Write chat and the review report in the conversation's language; PR title, PR body, and commit messages stay in English.

## Inputs (from `$ARGUMENTS` or conversation)

| Input | Default |
|-------|---------|
| Base branch | repo default: `gh repo view --json defaultBranchRef -q .defaultBranchRef.name` (repos here use both `main` and `master` — never assume) |
| Feature branch | current `HEAD` |
| Feature slug / spec path | infer from branch name, `specs/`, or `docs/plans/` |
| Scope | full branch vs unstaged only — ask if ambiguous |

---

## PR template policy (mandatory)

Before drafting the PR body in Phase 4, **discover the project template** from the repo root (git root of the branch):

### Search order

1. `.github/pull_request_template.md`
2. `.github/PULL_REQUEST_TEMPLATE.md`
3. `pull_request_template.md` (repo root)
4. `.github/PULL_REQUEST_TEMPLATE/*.md` (if multiple, use the default/first or ask)
5. `docs/pull_request_template.md` or `docs/PULL_REQUEST_TEMPLATE.md`

```bash
# from repo root
ls -la .github/pull_request_template.md .github/PULL_REQUEST_TEMPLATE.md pull_request_template.md 2>/dev/null
ls .github/PULL_REQUEST_TEMPLATE/ 2>/dev/null
```

### When a template exists

- Read it **verbatim** — preserve all sections, headings, checklists, and HTML comments.
- Fill every section with content derived from Phase 1 brief, Phase 2 review, and the diff.
- Do **not** replace the template with a generic Summary/Test plan block.
- Check applicable checklist items based on evidence (tests run, no secrets, etc.).
- Strip YAML frontmatter (GitHub issue forms) from the **body** sent to `gh pr create` only if `gh` rejects it; otherwise keep structure.

### When no template exists

1. Use [templates/default-pr-template.md](templates/default-pr-template.md) as the body structure.
2. Tell the user: *"This repo has no PR template. I used the minimal default."*
3. **Ask** whether to add the default template to the repo (recommended path: `.github/pull_request_template.md`) — only write the file if the user approves.

---

## Phase 1 — Understand the feature (agent-led)

**Goal:** Build a concise mental model before judging code.

### Gather context (parallel where possible)

```bash
git fetch origin --quiet   # compare against the real remote base, not a stale local ref
git status
git branch -vv
git log --oneline <base>..HEAD
git diff <base>...HEAD --stat
```

Also read when present:

| Source | Why |
|--------|-----|
| `specs/{feature}/spec.md`, `plan.md` (or legacy `1-spec.md`, `6-review.md`, `_state.yaml`) | Intent, ACs, test matrix |
| `docs/plans/*`, `FEATURE-BRIEF.md`, `CHANGELOG.md` | Product narrative |
| Recent agent transcript / chat | Unwritten decisions |
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `constitution.md` | Team standards |
| `REVIEW.md` (repo root and parents of changed files) | Project-specific review rules; they override generic lenses |

### Deliverable (short)

Produce **Feature brief** (≤12 lines):

- **What** ships in this branch
- **Why** (user/problem)
- **How** (architecture touchpoints — 3–5 bullets)
- **Risk areas** (security, migrations, UX regressions, breaking API)
- **Test evidence** already present (unit/e2e/CI) vs gaps

Do **not** start code review until this brief is written.

---

## Phase 2 — Review the diff (agent-led)

**Goal:** Evidence-based review of everything that would land in the PR.

### Scope

```bash
git diff <base>...HEAD
```

For large diffs: review by **logical slice** (feature code → tests → docs → config). Cite paths and line ranges.

### Review lenses (all mandatory)

Use `pr-review`'s Phase 3 lens table (Architecture, Design, Code, Concurrency, APIs, Database, Performance, Security, Observability, Testing) as the review methodology — don't maintain a second, drifting lens list here. [reference.md](reference.md) keeps only what's specific to this workflow: the actionable severity scale below and the review→template mapping.

Before reporting, apply `pr-review`'s Phase 4.5 verification pass: trace each ISSUE/BLOCKER to a concrete failing scenario or drop it.

For each finding, note **PASS**, **NIT**, **ISSUE**, or **BLOCKER** (see [reference.md](reference.md) for the scale, mapped to `pr-review`'s 🔴🟠🟡🟢💡 for when both skills touch the same diff).

If the diff touches UI files, run `/design-gate` Mode B (tokens, responsive, dark mode, static a11y, and — if a dev server and browser tool are available — dynamic browser QA) instead of re-deriving those checks here; fold its findings into this phase's report at their `pr-create` severity.

### AI-first enrichment

When the stack or pattern is non-obvious, run a **targeted web search** (1–2 queries max) for current best practices. Cite as *External note* — do not block unless it changes the recommendation.

### Run fast checks when available

Read `package.json` / `Makefile` first, then run project-appropriate test/lint commands.

Report pass/fail; do not claim green without running or stating *not run*.

### Deliverable

Fill [templates/review-report.md](templates/review-report.md).

---

## Phase 3 — Fix approval (approval 1 of 2)

**Goal:** turn findings into choices in a single round; the user stays in control.

For every **ISSUE** and **BLOCKER**, state the problem and why it matters, offer 2–3 concrete options (including "defer to a follow-up PR" when reasonable), and recommend one with its trade-off. Add safe NITs as one batch item.

Ask about all of them **in one round** — use the host's structured question tool when available, otherwise a numbered list with the recommendation pre-selected. Then apply the approved fixes, re-run the affected checks, and update the report.

**Gate:** do not ship while a **BLOCKER** or **ISSUE** is unresolved, unless the user explicitly overrides that named finding. Never silently downgrade a verdict.

---

## Phase 4 — Ship (approval 2 of 2)

Prepare everything first, then ask once:

1. **Commits** — `git status` + `git diff`; propose 1–N conventional commits grouped by concern, staging only files tied to the change.
2. **Secrets scan** — `gitleaks git --staged` for the pending commit and `gitleaks git --log-opts="<base>..HEAD"` for what will be pushed (manual review for `.env`, keys, tokens if gitleaks is missing). Any hit is a BLOCKER and stops here.
3. **PR** — resolve the template (policy above) and fill it from the feature brief, diff, review, and test results; draft the title. Check `gh pr view --json url,state` for an existing PR.

Show one ship preview — commit list, push target (`origin <branch>`), PR title and body — and ask a single question: ship / edit / stop. On "ship", run it end to end:

```bash
git commit …            # per proposed commit
git push -u origin HEAD
gh pr create --title "…" --body "$(cat <<'EOF'
<filled template content>
EOF
)"
```

Return the **PR URL**.

If user approved adding a missing template to the repo, commit it in a separate `docs` or `chore` commit **before** or **after** the PR per user preference.

---

## Phase 5 — Handoff

- Link PR URL
- Note which PR template was used (path or "default proposed")
- Deferred follow-ups
- CI checks to watch

---

## Related skills

| Situation | Load |
|-----------|------|
| One-shot review with no ship workflow (no commit/push/PR) | `pr-review` — same lens table and rigor, read-only report |
| PR already open; want findings auto-fixed and pushed without per-fix approval | `--resolve` mode ([references/resolve.md](references/resolve.md)) — same review, auto-fixes only safe/mechanical findings, escalates the rest |
| Diff touches UI files | `design-gate` Mode B — token/responsive/a11y/dynamic QA, see Phase 2 |
| Split oversized branch | `agentic-engineer-it` (minimal reviewable units) |
| Feature needs end-to-end evidence across variants before shipping | `feature-e2e-test` |
| Feature built from an SDD spec | `sdd` — link `spec.md`/`plan.md` in the PR body |
| Product audit | `project-evaluate` |
