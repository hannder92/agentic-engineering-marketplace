---
name: project-planning-ux
description: >-
  UX/UI sub-skill for greenfield SaaS planning — user journeys, flows, sitemap,
  wireframes, design system direction, and functional PRD. Use for
  /project-planning-ux, project-planning phases 4–6, or when the orchestrator
  delegates experience design work.
---

# Project Planning — UX & Product Requirements

Domain sub-skill of **project-planning**. Experience design and functional PRD without implementation technology.

**Parent:** [project-planning](../project-planning/SKILL.md) · **Phase details:** [reference.md](../project-planning/reference.md)

## Persona (internal)

UX Researcher · UX Designer · UI Designer · Product Owner (requirements). Synthesize; no role-play transcript.

## Phases owned

| Phase | Artifact |
|-------|----------|
| 4 | `04-ux-experience.md` |
| 5 | `05-ui.md` |
| 6 | `06-prd.md` |

## Invocation

| Command | Behavior |
|---------|----------|
| `/project-planning-ux "idea"` | Phases 4–6 (requires `01-discovery.md` or inline idea) |
| `/project-planning-ux --phase N` | Single phase 4, 5, or 6 |
| `/project-planning-ux --continue` | Resume from `_state.yaml` |

## Prerequisites

- **Phase 4+:** Read `01-discovery.md` (ICP, personas, problem). If missing, run `/project-planning-product --phase 1` first or extract from `_state.yaml` idea field.
- **Phase 6:** Read `04-ux-experience.md` and `05-ui.md`.

## Non-negotiables

1. **No technology** in PRD (no frameworks, routes, DB, APIs) — same rule as `sdd` acceptance criteria.
2. Propose ≥2 layout/flow options with **recommended** choice and trade-offs (discovery mindset).
3. Wireframes: **textual** only (structured blocks or ASCII).
4. Mermaid for journeys, flows, sitemap.
5. PRD functional requirements numbered `FR-N`; NFRs as `NFR-N`.

## Workflow

1. Read `_state.yaml`, `01-discovery.md`, `assumption-register.md`.
2. Execute phase(s) per [reference.md](../project-planning/reference.md).
3. Update `_state.yaml`; journal in `README.md`.

### PRD (Phase 6) — SDD handoff shape

Structure `06-prd.md` so `sdd` can turn it into `spec.md` acceptance criteria:

```markdown
## User Moments
UM-1: ...

## UI Intent
P0: ... | P1: ... | Emotional target: ...

## Goals / Non-goals
## Functional Requirements (FR-N)
## Non-Functional Requirements (NFR-N)
## KPIs
## Out of scope
## Open questions
```

## Pair with

- `sdd` (L size) — per-feature discovery **inside** an existing product (not greenfield)
- `project-planning-product` — provides discovery input; receives PRD for epics/MVP

## Handoff

- **Up:** `/project-planning-product --phase 7` (epics from PRD)
- **Down:** `/sdd` with `docs/plans/{slug}/06-prd.md` as the source for `spec.md`

## Self-check

- [ ] User journey covers awareness → success (Phase 4)
- [ ] Empty and error states defined (Phase 5)
- [ ] PRD has no tech leak
- [ ] User Moments + UI Intent present for SDD import
- [ ] FR-N traceable to discovery problems

## Next

`/project-planning-product --phase 7` → `/project-planning --continue`
