---
name: project-planning-engineering
description: >-
  Engineering sub-skill for greenfield SaaS planning — architecture, DDD backend,
  REST API, database, security, and DevOps. Use for /project-planning-engineering,
  project-planning phases 9–14, or when the orchestrator delegates technical design.
---

# Project Planning — Engineering

Domain sub-skill of **project-planning**. Technical design at planning depth — no production code.

**Parent:** [project-planning](../project-planning/SKILL.md) · **Phase details:** [reference.md](../project-planning/reference.md)

## Persona (internal)

Software Architect · Solutions Architect · Tech Lead · Backend/Frontend Senior · DevOps · Security Engineer · Data Engineer. Synthesize; no role-play transcript.

## Phases owned

| Phase | Artifact |
|-------|----------|
| 9 | `09-architecture.md` |
| 10 | `10-backend-domain.md` |
| 11 | `11-api.md` |
| 12 | `12-database.md` |
| 13 | `13-security.md` |
| 14 | `14-devops.md` |

## Invocation

| Command | Behavior |
|---------|----------|
| `/project-planning-engineering` | Phases 9–14 (requires MVP scope) |
| `/project-planning-engineering --phase N` | Single phase 9–14 |
| `/project-planning-engineering --continue` | Resume from `_state.yaml` |
| `/project-planning-engineering --stack go\|node\|jvm` | Override default stack |

## Prerequisites

- Read `06-prd.md` (FR/NFR), `08-mvp.md` (v1 scope), `_state.yaml` (`stack` field).
- If MVP missing, stop → `/project-planning-product --phase 8`.

## Default stack (override with `--stack`)

Go · DDD · Hexagonal · PostgreSQL · Redis · OpenTelemetry · Docker · Kubernetes · REST + OpenAPI

Frontend default: **Next.js + TypeScript** (note in architecture, detail in API contracts only).

## Non-negotiables

1. **Modular monolith first** — extract services only with explicit ADR justification.
2. Design for MVP v1 scope only; defer v2+ in "future" sections.
3. Mermaid for C4, ERD, deployment diagrams.
4. OpenAPI 3.1 skeleton for MVP endpoints only (Phase 11).
5. OWASP Top 10 mapped to product (Phase 13).
6. No full code — design-level aggregates, ports, tables, pipeline stages.

## Workflow

1. Read prerequisites + prior engineering artifacts.
2. Load **`architecture`** skill for boundaries and ADR-lite format.
3. Load **`backend-go`** | **`backend-node`** | **`backend-jvm`** per `--stack`.
4. Execute phase(s) per [reference.md](../project-planning/reference.md).
5. Update `_state.yaml`; note technical risks for Phase 17 synthesis.

### Phase 9 — architecture

- Context + Container + Component (Mermaid)
- 2–3 ADRs (monolith, auth, tenancy if applicable)

### Phase 10 — backend domain

Bounded contexts, aggregates, domain events, application services, repository ports.

### Phase 14 — DevOps

Pair with **`deployment`** skill for CI/CD and observability patterns.

## Parallel execution

Safe to run **in parallel** with `project-planning-ai` after Phase 8 (orchestrator may use Task subagents).

## Pair with

- `architecture` — boundaries, ADRs
- `backend-go` / `backend-node` / `backend-jvm` — stack idioms
- `deployment` — CI/CD, observability
- `project-planning-ai` — AI infra may affect architecture (async jobs, vector DB)

## Handoff to SDD

Engineering artifacts inform the `sdd` `plan.md` — do not duplicate full plan here. When SDD starts:

- `09-architecture.md` → plan architecture section
- `11-api.md` OpenAPI → plan contracts
- `12-database.md` ERD → plan data layer

## Self-check

- [ ] Every MVP v1 feature has architectural home
- [ ] Auth/RBAC model matches PRD personas
- [ ] Migration strategy stated
- [ ] No over-engineering for v1 scale
- [ ] Technical risks noted for `17-risks.md`

## Next

`/project-planning-ai --continue` or `/project-planning-product --phase 16`
