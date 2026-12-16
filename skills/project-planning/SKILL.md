---
name: project-planning
description: "AI-first greenfield SaaS planning pack across product, UX/PRD, architecture/engineering, and AI slices (--product|--ux|--engineering|--ai|--quick). Use for /project-planning or pre-SDD discovery."
---

# Project Planning

AI-first, **critically skeptical** planning for greenfield SaaS ideas. Produces a structured documentation pack ready for customer validation, design, and engineering — or an honest **Kill/Pivot** verdict.

**Evaluate first:** use **`/project-evaluate --product ./repo`** to level up an existing product; **`/project-evaluate --idea`** for go/no-go only.

**Canonical phase details:** [reference.md](reference.md) · **Output skeleton:** [templates/plan-pack-index.md](templates/plan-pack-index.md)

## Domain slices (progressive references)

Load only the domain reference for the phases being executed; orchestrator coordinates handoffs and verdict.

| Slice | Phases | Reference | Invoke |
|---|---|---|---|
| Product & business | 0–3, 7–8, 16–18, 99 | [references/product.md](references/product.md) | `/project-planning --product` |
| UX, UI & PRD | 4–6 | [references/ux.md](references/ux.md) | `/project-planning --ux` |
| Architecture → DevOps | 9–14 | [references/engineering.md](references/engineering.md) | `/project-planning --engineering` |
| AI & agents | 15 | [references/ai.md](references/ai.md) | `/project-planning --ai` |

Direct slice invocation skips orchestrator sequencing but uses the same `output_dir` and `_state.yaml`.

## Invocation

| Command | Behavior |
|---------|----------|
| `/project-evaluate "idea"` | **Go/no-go only** — use before planning |
| `/project-evaluate --plan docs/plans/{slug}/` | Stress-test existing pack |
| `/project-planning "idea"` | Full pack across all slices (Phases 0–18) |
| `/project-planning --quick "idea"` | Product slice only (Phases 0–3 + verdict) |
| `/project-planning --product\|--ux\|--engineering\|--ai` | Run a single domain slice |
| `/project-planning --phase N "idea"` | Route to owning domain slice |
| `/project-planning --continue` | Resume from `_state.yaml` |
| `/project-planning --parallel` | After Phase 8, run engineering + AI slices concurrently |

**Arguments:** idea description (required unless `--continue`). Optional: `--stack go\|node\|jvm`, `--output docs/plans/{slug}/`, `--single-doc`, `--parallel`.

## Orchestration sequence (full pack)

```text
1. references/product.md          → Phases 0–3
   └─ Gate: Kill if viability ≤2 AND desirability ≤2 (unless --force)
2. references/ux.md               → Phases 4–6
3. references/product.md          → Phases 7–8
4. references/engineering.md + references/ai.md → Phases 9–14 + 15
   └─ Sequential default; --parallel uses subagents
5. references/product.md          → Phases 16–18 + 99-verdict
```

When executing as orchestrator: load each slice's reference before its phases; do not duplicate slice rules in chat.

## Persona (internal — do not dump role list in output)

Sub-skills carry domain personas. Orchestrator ensures one coherent pack — no role-play transcript in output.

## Non-negotiables

1. **Be extremely critical** — challenge every assumption; identify business weaknesses.
2. **Do not auto-validate** — label confidence: `High` | `Medium` | `Low` | `Unknown`.
3. **AI-first lens** — in every phase, ask: *Does AI create real value here, or is it a gimmick?* Prefer deterministic code when AI adds no marginal benefit.
4. **Kill criteria** — if the idea is weak, say so explicitly with evidence; recommend Kill, Pivot, or Proceed.
5. **No cheerleading** — feasibility ≠ desirability ≠ viability. Score each separately.

## Default tech stack (override with `--stack`)

Go · DDD · Hexagonal Architecture · PostgreSQL · Redis · OpenTelemetry · Docker · Kubernetes · REST + OpenAPI

Frontend stack: infer from context or default **Next.js + TypeScript** unless user specifies otherwise.

## Workflow

### 1. Intake

Extract from `$ARGUMENTS` or user message:

- **Idea** (one sentence + any context)
- **Slug** — kebab-case, ≤40 chars
- **Scope** — full | quick | phase N | continue
- **Output path** — default `docs/plans/{slug}/`

If idea is missing and not `--continue`, ask once for the idea; do not proceed without it.

### 2. Bootstrap (full / quick / phase)

Create output directory and `README.md` index. Initialize `assumption-register.md` with ID format `A-NNN`.

Write `_state.yaml`:

```yaml
slug: {slug}
idea: "{idea}"
scope: full | quick | phase
current_phase: 0
completed_phases: []
verdict: null  # proceed | pivot | kill | pending
output_dir: docs/plans/{slug}/
stack: go
started_at: {ISO8601}
```

### 3. Execute phases

Route each phase to its sub-skill (see table above). **Read [reference.md](reference.md)** for required sections per phase.

**Phase routing:**

| Phase(s) | Load reference + companion skills |
|----------|-----------------------------------|
| 0–3, 7–8, 16–18, 99 | [references/product.md](references/product.md) |
| 4–6 | [references/ux.md](references/ux.md) |
| 9–14 | [references/engineering.md](references/engineering.md) + `architecture` + `backend-*` |
| 15 | [references/ai.md](references/ai.md) + `ai-engineering` |

| Phase | Artifact | Skip when |
|-------|----------|-----------|
| 0 | `00-red-team.md` | never |
| 1 | `01-discovery.md` | `--phase` targets other |
| 2 | `02-validation.md` | |
| 3 | `03-business-model.md` | |
| 4 | `04-ux-experience.md` | `--quick` |
| 5 | `05-ui.md` | `--quick` |
| 6 | `06-prd.md` | `--quick` |
| 7 | `07-epics-features.md` | `--quick` |
| 8 | `08-mvp.md` | `--quick` |
| 9 | `09-architecture.md` | `--quick` |
| 10 | `10-backend-domain.md` | `--quick` |
| 11 | `11-api.md` | `--quick` |
| 12 | `12-database.md` | `--quick` |
| 13 | `13-security.md` | `--quick` |
| 14 | `14-devops.md` | `--quick` |
| 15 | `15-ai-agents.md` | `--quick` |
| 16 | `16-roadmap.md` | `--quick` |
| 17 | `17-risks.md` | `--quick` |
| 18 | `18-execution-plan.md` | `--quick` |
| — | `99-verdict.md` | always (last) |

After each phase: update `_state.yaml`, append assumptions to register, add journal note in `README.md` changelog.

**Phase 0 gate:** If red-team scores **viability ≤ 2/5** AND **desirability ≤ 2/5**, stop after Phase 0, write `99-verdict.md` with **Kill** recommendation, and skip remaining phases unless user passes `--force`.

### 4. Verdict (`99-verdict.md`)

Always produce:

```markdown
## Verdict: Proceed | Pivot | Kill

## Executive summary (≤200 words)

## Scores (1–5)
| Dimension | Score | Rationale |
|-----------|-------|-----------|
| Problem clarity | | |
| Desirability | | |
| Viability | | |
| Feasibility | | |
| Defensibility | | |
| AI fit | | |

## Top 3 strengths
## Top 3 fatal flaws (if any)
## Recommended pivots (if Pivot)
## Kill criteria met? (if Kill)

## Next steps
- [ ] Customer interviews (from Phase 2)
- [ ] `/sdd` when validation passes
- [ ] ...
```

### 5. Handoff

When verdict is **Proceed** or **Pivot**:

- Suggest `/sdd` with extracted brief from PRD + MVP v1 scope.
- List open assumptions (`A-NNN`) blocking sign-off.

## Output quality rules

- Use **Mermaid** for journeys, C4, ERD, and flows where applicable.
- Jira-compatible epics/stories in Phase 7 (Epic → Feature → Story → AC).
- Wireframes: **textual** (ASCII or structured blocks), not images.
- OpenAPI: skeleton YAML in Phase 11 (paths + schemas for MVP endpoints only).
- Mark `[ASSUMPTION A-NNN]` inline where claims are unverified.

## `--single-doc` mode

Merge all artifacts into `plan-pack.md` with TOC; still write `_state.yaml` and `assumption-register.md`.

## Self-check (before finishing)

- [ ] Verdict is explicit, not hedged
- [ ] Every phase artifact exists for scope (or skip documented)
- [ ] Assumption register has ≥5 entries for full pack
- [ ] AI opportunities separated into *must-have*, *nice-to-have*, *skip*
- [ ] MVP v1 is ≤6 weeks for a senior solo/full-stack team (flag if not)
- [ ] Weak ideas received honest Kill/Pivot, not forced optimism
- [ ] README index links all artifacts

## Next

| Verdict | Command |
|---------|---------|
| Proceed | `/sdd "{slug}: {one-line from MVP v1}"` |
| Pivot | Revise idea → `/project-planning "{refined idea}"` |
| Kill | Archive `docs/plans/{slug}/`; do not proceed to SDD |
