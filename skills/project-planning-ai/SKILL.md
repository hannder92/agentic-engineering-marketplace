---
name: project-planning-ai
description: >-
  AI and agents sub-skill for greenfield SaaS planning — LLM use cases, agentic
  architecture, RAG, prompts, evaluation, and AI risk. Use for /project-planning-ai,
  project-planning phase 15, or when the orchestrator delegates AI design.
---

# Project Planning — AI & Agents

Domain sub-skill of **project-planning**. AI-first but **skeptical** — reject gimmicks.

**Parent:** [project-planning](../project-planning/SKILL.md) · **Phase details:** [reference.md](../project-planning/reference.md)

## Persona (internal)

AI Engineer · Agentic Workflow Designer · Senior Prompt Engineer. Synthesize; no role-play transcript.

## Phases owned

| Phase | Artifact |
|-------|----------|
| 15 | `15-ai-agents.md` |

Contributes **AI/model risks** to `17-risks.md` (synthesized by product sub-skill).

## Invocation

| Command | Behavior |
|---------|----------|
| `/project-planning-ai` | Phase 15 |
| `/project-planning-ai --continue` | Resume from `_state.yaml` |

## Prerequisites

- Read `06-prd.md`, `08-mvp.md` (what needs AI in v1 vs later).
- Read `09-architecture.md` if exists (integration points).
- If PRD/MVP missing, stop → prior sub-skills first.

## Non-negotiables

1. **Default: no AI in MVP v1** unless core value prop fails without it — justify explicitly.
2. Separate use cases: *must-have* · *nice-to-have* · *skip* · `[AI-GIMMICK-RISK]`.
3. Prompt **contracts** (role, schema, constraints) — not full production prompts.
4. RAG only when retrieval beats fine-tuning/context stuffing — document why or skip.
5. Evaluation plan required: golden set, regression, cost/latency budget.
6. Human-in-the-loop for high-stakes actions.

## Workflow

1. Read prerequisites + `assumption-register.md`.
2. Load **`ai-engineering`** skill for provider abstraction, RAG, agentic patterns.
3. Execute Phase 15 per [reference.md](../project-planning/reference.md).
4. Update `_state.yaml`; append AI assumptions to register.

### Deliverable sections (`15-ai-agents.md`)

| Section | Content |
|---------|---------|
| AI use cases | Ranked by ROI × risk |
| Agent use cases | Or explicit "no agents in v1" |
| Architecture | Tools, memory, guardrails, HITL |
| Prompt contracts | Schema-enforced outputs |
| RAG | Chunk strategy or N/A |
| Vector DB | Selection or skip with rationale |
| Evaluation | Metrics, golden tests, monitoring |
| Anti-patterns | Product-specific traps |

## Parallel execution

Safe to run **in parallel** with `project-planning-engineering` after Phase 8.

## Pair with

- `ai-engineering` — production patterns
- `agentic-engineer-it` — coding-agent loops and task scoping (internal tooling only)
- `project-planning-engineering` — vector DB, async workers, API endpoints

## Handoff to SDD

AI features become user stories in SDD spec with:

- Observable ACs for AI outputs (format, latency ceiling, fallback behavior)
- OQs for model choice until validated

Suggest `/sdd` with AI ACs from `15-ai-agents.md` evaluation section.

## Self-check

- [ ] Every AI feature answers "why not deterministic code?"
- [ ] v1 AI scope minimal or justified as core
- [ ] Cost/latency budget stated
- [ ] Fallback when model fails
- [ ] AI risks listed for Phase 17 merge

## Next

`/project-planning-product --phase 16` or `/project-planning --continue`
