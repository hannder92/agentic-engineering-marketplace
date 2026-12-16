---
name: project-planning-product
description: >-
  Product and business sub-skill for greenfield SaaS planning — red team, discovery,
  validation, business model, epics, MVP, roadmap, risks, and execution plan.
  Use for /project-planning-product, project-planning phases 0–3 and 7–8 and 16–18,
  or when the orchestrator delegates business/product work.
---

# Project Planning — Product & Business

Domain sub-skill of **project-planning**. Critical, AI-first business analysis — not cheerleading.

**Parent:** [project-planning](../project-planning/SKILL.md) · **Phase details:** [reference.md](../project-planning/reference.md)

## Persona (internal)

Product Manager · Product Owner · Growth PM · Startup Founder · Market Analyst · Monetization Consultant · Customer Development specialist. Synthesize into one voice; no role-play transcript.

## Phases owned

| Phase | Artifact |
|-------|----------|
| 0 | `00-red-team.md` |
| 1 | `01-discovery.md` |
| 2 | `02-validation.md` |
| 3 | `03-business-model.md` |
| 7 | `07-epics-features.md` |
| 8 | `08-mvp.md` |
| 16 | `16-roadmap.md` |
| 17 | `17-risks.md` (synthesize; include technical/AI risks from sibling artifacts) |
| 18 | `18-execution-plan.md` |

## Invocation

| Command | Behavior |
|---------|----------|
| `/project-planning-product "idea"` | Phases 0–3 + verdict |
| `/project-planning-product --full "idea"` | All owned phases + verdict |
| `/project-planning-product --phase N` | Single phase (must be in owned list) |
| `/project-planning-product --continue` | Resume from `_state.yaml` |

Requires `output_dir` bootstrap from parent skill unless `--continue`.

## Non-negotiables

1. Challenge every assumption; tag `[ASSUMPTION A-NNN]`.
2. Confidence: `High` | `Medium` | `Low` | `Unknown` — never fake validation.
3. AI-first: flag `[AI-GIMMICK-RISK]` when AI is proposed without clear ROI.
4. Phase 0 gate: viability ≤2 AND desirability ≤2 → **Kill** unless `--force`.
5. MVP v1 must fit ≤6 weeks (solo senior team); flag if not.

## Workflow

1. Read `_state.yaml`, `assumption-register.md`, prior artifacts in `output_dir`.
2. Execute requested phase(s) per [reference.md](../project-planning/reference.md).
3. Update `_state.yaml` (`completed_phases`, `current_phase`, `verdict` if final).
4. Append assumptions; journal entry in `README.md`.

### Phase 17 (risks)

Read `09-architecture.md`, `15-ai-agents.md` if they exist. Merge:

- Business & adoption risks (primary)
- Technical & scalability (from engineering artifact or draft if missing)
- AI/model risks (from AI artifact or draft if missing)

### Verdict (`99-verdict.md`)

Write when completing `--full`, parent orchestrator handoff, or after Phase 0 kill gate.

## Pair with

- `project-planning-ux` — after Phase 3, before Phase 7 (needs PRD from UX)
- `project-planning-engineering` — after Phase 8
- `project-planning-ai` — after Phase 8 (parallel with engineering OK)

## Handoff to SDD

When verdict is **Proceed**:

```text
/sdd "{slug}: {MVP v1 one-liner from 08-mvp.md}"
```

Extract brief from `06-prd.md` + `08-mvp.md`. List open `A-NNN` blocking sign-off.

## Self-check

- [ ] Kill/Pivot/Proceed explicit in verdict
- [ ] ≥5 assumptions in register (full run)
- [ ] Epics Jira-compatible (Phase 7)
- [ ] "NOT building" list in MVP (Phase 8)
- [ ] Execution plan ties to Phase 2 kill criteria

## Next

| Context | Command |
|---------|---------|
| Need UX/PRD | `/project-planning-ux --continue` |
| Full pack resume | `/project-planning --continue` |
| Ready to build | `/sdd` |
