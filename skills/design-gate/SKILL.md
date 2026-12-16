---
name: design-gate
description: "Design & architecture quality gate. Primary mode: validates a feature's PLAN/spec/decisions before it's built — architecture fit, completeness, tradeoffs, risk, consistency with project conventions — acting as a design analyst against the highest quality bar. Secondary mode (frontend projects only): a pre-PR static + dynamic UI-consistency check on an already-implemented diff. Use before starting a non-trivial feature, before /pr-create on a UI diff, or when asked to /design-gate. Gives an explicit Approve / Approve with comments / Request Changes verdict, like /pr-review."
---

# /design-gate

A design-quality gate with two modes. **Mode A (primary, default)** reviews a proposed
design — a plan, a spec, an architecture decision, a set of tradeoffs — *before* any
code is written, acting as a senior design/architecture analyst validating it against
the highest quality standards. **Mode B (secondary, frontend projects only)** is the
original static + dynamic UI-consistency check against an *already-implemented* diff.
Output language matches the current conversation, same convention as `/pr-review`.

Mode A is not scoped to frontend — it applies to any feature in any kind of project
(backend service, CLI, library, infra). Mode B only ever applies when the project is
frontend (has UI/component code) **and** there is a real diff to inspect.

## Which mode runs

Decide from context, don't ask by default:

- **Nothing has been implemented yet** — there's a plan (from planning mode
  output still in this conversation), a spec/plan file (e.g. `specs/*/spec.md`,
  `specs/*/plan.md`, or legacy `1-spec.md`/`2-plan.md` if the project follows an SDD workflow — check
  `AGENTS.md`/`CLAUDE.md`/`GEMINI.md`/`constitution.md` for the convention), an ADR just drafted, or
  the user describes a decision in the message itself → **run Mode A** on that artifact.
- **There's a diff already on the branch** (`git diff "$BASE"...HEAD` is non-empty)
  → run Mode A against the diff's design/architecture (what Phase 3 of `/pr-review`
  calls Architecture + Design lenses, but from a "does this meet a high design bar"
  angle rather than a bug-hunt), **and**, only if the project is frontend and the diff
  touches UI files, also run Mode B on top.
- **Both a plan and a diff exist** (mid-implementation) → run Mode A against the diff,
  and note any drift from the original plan as a finding.
- **Ambiguous** (no plan visible, no diff, user just typed `/design-gate` with nothing
  to anchor on) → ask the user what to validate: a plan/spec they'll paste or point at,
  or the current diff.

State which mode(s) ran at the top of the output — don't silently narrow scope.

## Preflight

Always:

```bash
git fetch origin --quiet
BASE=$(git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null || echo origin/main)
git diff --stat "$BASE"...HEAD
```

`BASE` is the remote's default branch (repos here use both `main` and `master`). If it cannot be resolved, use the branch's tracked upstream; if none exists, ask the user for the base ref and stop.

Skim repo root docs present: `README`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CONTRIBUTING.md`,
`constitution.md`, `ARCHITECTURE.md` — these carry the project's explicit and implicit
conventions/ADRs that both modes anchor against. A finding that contradicts one of
these must say so and justify why the deviation is worth it, not just assert it.

For Mode B specifically, also identify the design-system source of truth (Tailwind
config/theme, a tokens file, `components/ui/`, Storybook) and read it — UI findings
must be anchored against the project's actual tokens/components, not generic taste.
Load `frontend-engineering` and its standards reference (or the project's equivalent frontend skill) as
the anchor reference for Mode B's component/accessibility/performance conventions.

## Mode A — Pre-implementation design review

The artifact under review is the plan/spec/decision, not code. Read it in full, then
read enough of the existing codebase in the affected area to judge fit (don't review
a plan in a vacuum — a plan that looks fine in isolation can still clash with what's
already there).

Evaluate against each dimension below. Only produce a finding where there's real
signal — don't manufacture one per dimension:

- **Architecture fit**: does the plan follow the project's existing layering,
  boundaries, and dependency direction? Does it reuse existing services/modules where
  one already does the job, instead of introducing a parallel path?
- **Consistency with conventions / implicit ADRs**: does it contradict a documented or
  code-encoded decision (e.g. "no next-auth", "server actions over API routes", a
  documented lessons-learned entry) without justifying the deviation?
- **Completeness**: are edge cases, error handling, data flow, migration/rollback (if
  state or schema changes), and a testing strategy actually addressed — or just
  implied? A plan that only describes the happy path is incomplete.
- **Proportionality (YAGNI/KISS)**: is the scope sized to the actual problem? Flag
  both under-scoping (missing a necessary piece) and over-engineering (abstractions,
  new layers, or config for a need that doesn't exist yet).
- **Tradeoffs**: were alternatives considered and was the choice justified, or is this
  the first idea that came up? A plan doesn't need to enumerate every alternative, but
  a non-obvious choice needs a stated reason.
- **Risk / blast radius**: what breaks if this is wrong — data loss, a public
  contract, a shared module many things depend on? Is the risk proportional to how
  reversible the change is?
- **UI/design-system fit** (only if the project is frontend and the feature touches
  UI): will the planned UI reuse existing tokens/components, or does the plan describe
  something that would need new one-off styling? Has responsive/a11y been considered
  from the start? Keep this check lightweight here — Mode B does the real static/
  dynamic verification once it's built.

Each finding needs: what the gap is, why it matters (concrete failure scenario, not
"could be better"), evidence (quote the relevant part of the plan, or name the
missing section), and a concrete recommendation. Same reasoning-quality bar as
`/pr-review` Phase 4 — no "consider doing X better."

## Mode B — Post-implementation frontend UI gate

Only runs when the project is frontend AND a diff touching UI files exists.

### Phase B1 — Static checklist

For every changed UI file:

- **Design tokens**: colors, spacing, typography, radii, shadows come from the theme/
  tokens, not arbitrary values (`px-[13px]`, raw hex). Flag every arbitrary value;
  confirm whether an existing token should have been used.
- **Component reuse**: a new one-off component that duplicates an existing shared
  component's job (button variant, card, modal) instead of reusing/extending it.
- **Responsive coverage**: layout changes handle at least mobile + desktop; check for
  breakpoint classes present where the component's container width can vary. Flag
  fixed pixel widths that would overflow on small viewports.
- **Dark mode**: if the project has a dark theme, new UI defines both states — don't
  ship a component that's only styled for one.
- **Static accessibility**: semantic elements used correctly, images have `alt`, form
  inputs have associated labels, interactive elements are real `button`/`a` (not `div
  onClick`), color is not the sole signal for state.

### Phase B2 — Dynamic QA (Browser)

Skip this phase with a stated reason if no dev server can be started, no browser automation tool is available, or the changed
routes require auth/data state that can't be reasonably set up. Don't fabricate
results if this phase is skipped — say so explicitly in the output.

1. Start the project's dev server (check `AGENTS.md` / `package.json` / `Makefile`
   first; don't guess a port).
2. For each changed route/page:
   - Navigate with the host's browser automation tool (Playwright MCP, built-in browser agent, or DevTools MCP).
   - Take a screenshot at mobile (375px), tablet (768px), and desktop (1280px+)
     widths.
   - Capture console messages — flag any error/warning introduced by this change
     (compare against a baseline run on the base branch if the noise floor is
     unclear).
   - Check for horizontal overflow / visible layout breakage at each width (elements
     clipped, overlapping, or causing the page to scroll horizontally).
3. If the change is behind auth or requires seeded data, note what setup would be
   needed rather than skipping silently.

## Verdict

Same discipline as `/pr-review`: every finding needs evidence, why it matters, and a
concrete recommendation. No manufactured findings to justify a verdict. If everything
found is Low/Nit, the verdict is Approve.

### Output format

```
## Design Gate

### Mode(s) run
<Mode A (plan review) / Mode B (frontend UI) / both — and why>

### Scope
<what artifact/diff/routes were in scope, what was skipped and why>

### Findings
🔴/🟠/🟡/🟢 [category] — plan section or file:line
Problem: …
Why it matters: …
Evidence: …
Recommendation: …

### Dynamic QA (Mode B only)
<per route: breakpoints checked, console errors found (if any), layout issues found
(if any); or "skipped: <reason>"; omit this section entirely when Mode B didn't run>

### Verdict
**Approve** / **Approve with comments** / **Request Changes**
Justification in 2-4 sentences. If Request Changes, list blocking items by reference.
```

## Relationship to /pr-review and /pr-create

For a diff, `/pr-review`'s Architecture and Design lenses already do a deep,
multi-disciplinary pass (SOLID, DRY, KISS, coupling, layering, etc.) as part of its
full review. Don't duplicate that lens-by-lens here. Mode A on a diff should stay at
the "does this meet a high design bar" altitude and defer exhaustive code-level
findings to `/pr-review`; Mode B stays UI-specific (tokens, responsive, a11y, dynamic
QA) and never re-derives what `/pr-review` already covers. When both `/pr-review` and
`/design-gate` run on the same diff, present them as one combined quality gate rather
than two disconnected reports — that's the point of pairing them.

`/pr-create` calls Mode B directly during its own Phase 2 when the diff touches UI
files, folding this gate's findings into its ship-gate severity scale instead of
re-deriving UI checks. If invoked from within a `/pr-create` run, report findings at
that call site rather than as a standalone output block.

## Invocation

- `/design-gate` — infers the mode from context (see "Which mode runs").
- `/design-gate <plan or spec description / file path>` — force Mode A on that
  artifact.
- `/design-gate <base-ref>` — Mode B (or diff-mode Mode A), override the base ref
  (e.g. `develop`, `release/x`).

## Do NOT

- Do not claim a dynamic check ran if the dev server couldn't be started — state the
  skip plainly.
