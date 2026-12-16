---
name: project-evaluate
description: >-
  Evaluates existing products (code, UX, client interactions) and SaaS ideas —
  improvement backlog IMP-NNN or go/no-go verdict. Use for /project-evaluate,
  product audit, UX review, level-up recommendations, or before /project-planning.
---

# Project Evaluate

**Level-up layer** for products that **already exist**. Reads code and UX surfaces, proposes prioritized improvements — does **not** generate a full planning pack.

**Product audit rubric:** [reference-product.md](reference-product.md)  
**Idea rubric:** [reference-idea.md](reference-idea.md)  
**Templates:** [templates/product-audit.md](templates/product-audit.md) · [templates/evaluation-idea.md](templates/evaluation-idea.md)

## Modes at a glance

| Mode | Trigger | Question |
|------|---------|----------|
| **`--product`** (default) | Path to repo or run inside project | *How do we level this up?* |
| `--idea` | Text description only | *Should we build this?* |
| `--plan` | Path to `docs/plans/{slug}/` | *Is this plan honest?* |
| `--compare` | Two ideas | *Which bet?* |
| `--refresh` | Prior evaluation path | *What changed?* |

If user passes a **directory with code** (or `$ARGUMENTS` is empty in a git repo), default to **`--product`**.

## vs `/project-planning`

| | Evaluate | Planning |
|--|----------|----------|
| **Input** | Existing repo / live product | Idea or validated concept |
| **Output** | Audit + improvement backlog | 19 build artifacts |
| **Goal** | Next level (UX, product, engineering) | Greenfield documentation |

---

## `--product` mode (primary)

### Intake

- **Repo path** — absolute or relative; default: workspace root if manifest detected
- **Slug** — from folder name or `package.json` name
- **Focus optional** — `--focus ux|product|engineering|growth|a11y|all` (default `all`)
- **`--live`** — if dev server reachable, capture UI evidence (browser automation when available)

### Evidence gathering (mandatory — read before judging)

Run exploration; **cite file paths** for every finding.

| Layer | What to read |
|-------|----------------|
| **Context** | `README`, `AGENTS.md`, `constitution.md`, `docs/plans/*`, `specs/*` |
| **Stack** | `package.json`, `go.mod`, `pyproject.toml`, lockfiles |
| **Routing / IA** | Router config, `app/`, `src/views/`, `pages/` |
| **Client UX** | Top 5–10 user-facing views/components (P0 flows) |
| **Interactions** | `e2e/`, `tests/e2e/`, Playwright/Cypress specs |
| **Copy & i18n** | `i18n/`, strings in views — emotional tone, clarity |
| **Design system** | Tailwind config, shared components, tokens |
| **Quality** | Test scripts, CI config, lint; run `npm test` / `go test ./...` if fast |
| **A11y signals** | labels, headings, focus traps in components (code review) |

**Never** claim UI looks bad without evidence (code citation, e2e step, or screenshot).

### Live UI (`--live` optional)

1. Detect dev command from README (`npm start`, etc.)
2. If server not running and user didn't forbid — start dev server in background
3. If **browser automation** is available → open key routes; note layout, hierarchy, friction
4. If no browser → state **"code-only UX audit"** in output; rely on components + e2e

### Skills to load

| Focus | Load |
|-------|------|
| Web UI | `frontend-engineering` |
| Visual / UX quality | `frontend-design` (project skill if present) |
| a11y | `design-gate` (Mode B; or host a11y skill if installed) |
| Backend | `architecture` + matching `backend-*` |
| Full stack | `fullstack-orchestration` |

### Output (`docs/evaluations/{slug}/`)

| File | Content |
|------|---------|
| `evaluation.md` | Executive summary, maturity scores, north-star gap |
| `ux-interactions.md` | Flows, friction, empty/error states, interaction patterns |
| `code-health.md` | Architecture, tests, debt, security smells |
| `improvement-backlog.md` | `IMP-NNN` items P0/P1/P2 with effort S/M/L |
| `_state.yaml` | mode, repo path, scores, focus |

Use [templates/product-audit.md](templates/product-audit.md).

### Product scorecard (1–5)

Score **current** and **target** (level-up in 90 days):

| Dimension | Measures |
|-----------|----------|
| **UX clarity** | Can user complete core job in ≤3 taps/clicks? P0 visible without scroll? |
| **Interaction quality** | Feedback loops, loading/error states, undo |
| **Visual polish** | Hierarchy, consistency, not generic AI slop |
| **Product coherence** | Wedge clear; features support one loop |
| **Code health** | Boundaries, tests on critical paths, no god files |
| **Client readiness** | i18n, mobile, perf signals, a11y basics |
| **Growth hooks** | Share, return, referral — if applicable |

### Verdict (product mode)

Not Kill/Proceed — use **level-up focus**:

| Verdict | Meaning |
|---------|---------|
| **UX-first** | Biggest lift from flows, copy, hierarchy |
| **Product-first** | Scope, loop closure, feature cuts |
| **Engineering-first** | Debt blocks speed or reliability |
| **Balanced** | Parallel P0 across UX + engineering |
| **Pivot** | Code/product diverge from viable wedge — rare; explain |

### Improvement backlog rules

Each `IMP-NNN` entry:

```markdown
### IMP-001 — Title
- **Priority:** P0 | P1 | P2
- **Effort:** S | M | L
- **Layer:** UX | Product | Engineering | Growth | a11y
- **Evidence:** `path:line` or e2e spec
- **Problem:** one sentence
- **Proposal:** concrete change (not "improve UX")
- **Success signal:** observable metric or AC sketch
- **SDD?** yes → suggest `/sdd "slug: …"` | no — direct fix
```

Minimum: **8 items** (≥2 P0, ≥3 P1). At least **3** must cite specific files.

### Handoff

```text
# Single improvement epic
/sdd "{slug}: IMP-001 short title"

# Multiple UX items
/sdd "{slug}: level-up UX sprint from evaluation"

# Engineering-only
/sdd "{slug}: IMP-00N tech debt"

# Re-audit after sprint
/project-evaluate --refresh docs/evaluations/{slug}/
```

Do **not** auto-start SDD for P2 items.

---

## `--idea` mode

Go/no-go for **concepts not yet built**. Use [reference-idea.md](reference-idea.md) and [templates/evaluation-idea.md](templates/evaluation-idea.md).

Verdict: Proceed | Pivot | Kill | Revisit → handoff to `/project-planning`.

---

## `--plan` mode

Stress-test `docs/plans/{slug}/` — agree/disagree with verdict, find gaps. No code required.

---

## Non-negotiables (all modes)

1. **Evidence over opinions** — file paths, test names, component names.
2. **Proposals must be actionable** — no "improve performance" without where/how.
3. **Critical but constructive** — level-up, not demolition unless fatal.
4. **Do not rewrite the whole app** — prioritized backlog, smallest high-impact diffs first.
5. **Respect project rules** — read `AGENTS.md`, `constitution.md`, and relevant project skills before recommending changes.

## Self-check (`--product`)

- [ ] Explored routes + ≥5 user-facing files
- [ ] Read e2e or documented missing e2e as P0 IMP
- [ ] `improvement-backlog.md` with ≥8 IMP items, ≥3 with file citations
- [ ] Scored current vs target on scorecard
- [ ] Stated code-only vs live UI audit
- [ ] Next command points to highest P0 IMP

## Pair with

- `sdd` — implement P0 improvements with specs
- `project-planning` — only if evaluation recommends strategic pivot
- `design-gate` — when visual/responsive/a11y IMP items present (or host a11y skill if installed)
