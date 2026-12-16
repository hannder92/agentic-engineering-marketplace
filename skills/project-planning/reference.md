# Project Planning — Phase Reference

Apply the **critical stance** in every phase: question assumptions, cite weaknesses, assign confidence levels, and flag AI-washing.

Replace `[IDEA]` with the user's idea. Register new assumptions in `assumption-register.md` as `A-NNN`.

---

## Phase 0 — Red Team (pre-discovery)

**Purpose:** Fast sanity check before investing in full documentation.

Deliver in `00-red-team.md`:

- One-sentence problem statement (user's words vs your reframing)
- **Why now?** — timing thesis or "no compelling why now"
- **Why you / why anyone?** — defensibility gap analysis
- Obvious reasons this fails (minimum 5 bullets)
- Competitive "good enough" alternatives users already use
- AI necessity check: *Would this work without AI? Should it?*
- Scores 1–5: Problem clarity, Desirability, Viability, Feasibility, Defensibility, AI fit
- **Recommendation:** Proceed to Phase 1 | Stop (Kill) | Pivot (describe)

---

## Phase 1 — Discovery

Deliver in `01-discovery.md`:

| Item | Required detail |
|------|-----------------|
| Primary problem | Job-to-be-done framing |
| Secondary problems | Ranked by pain frequency |
| Target market | TAM/SAM/SOM with `[ASSUMPTION]` tags |
| ICP | Firmographics, technographics, trigger events |
| Buyer persona | Budget owner, success metrics, objections |
| User persona | Daily workflow, alternatives, switching cost |
| Competitors | Direct, indirect, substitute (spreadsheet, manual) |
| Current solutions | How users solve today without you |
| Differentiators | **Honest** assessment — moat vs feature parity |
| AI differentiation | Real vs marketing; what breaks if models get commoditized |

---

## Phase 2 — Validation

Deliver in `02-validation.md`:

- Business hypotheses (format: *We believe [X] for [Y] will achieve [Z]; we'll know when [metric]*)
- Product hypotheses
- Critical risks (ranked)
- Unverified assumptions → link to `A-NNN`
- Customer interview guide (10–15 questions, no leading questions)
- Validation plan: week-by-week, n≥ interviews, success/fail thresholds
- **Kill criteria** — specific signals that abort the project

---

## Phase 3 — Business Model

Deliver in `03-business-model.md`:

- Lean Canvas (all 9 blocks)
- Business Model Canvas (optional if redundant — summarize deltas only)
- Pricing: value metric, tiers, price anchors, willingness-to-pay assumptions
- Freemium strategy: what's free, conversion hook, abuse prevention
- Premium strategy: upgrade triggers
- Enterprise strategy: SSO, SLA, custom contracts — only if ICP warrants
- Initial projections: conservative / base / optimistic (assumptions explicit)
- Unit economics sketch: CAC, LTV, payback — mark Unknown where needed

---

## Phase 4 — User Experience

Deliver in `04-ux-experience.md`:

- User Journey Map (Mermaid or table: stages, actions, thoughts, pain, opportunities)
- Customer Journey (awareness → advocacy)
- Core user flows (3–5 flows, Mermaid flowcharts)
- Sitemap
- Information architecture
- Textual wireframes for key screens (layout, hierarchy, primary actions)

---

## Phase 5 — UI

Deliver in `05-ui.md`:

- Design system direction (tokens: color, type, spacing — no generic "modern clean")
- Component inventory (reuse vs custom)
- Visual patterns (cards, tables, empty states)
- Main dashboard description
- Screen list with purpose
- Empty states (copy + CTA intent)
- Error states (user-facing messages, recovery paths)

---

## Phase 6 — PRD

Deliver in `06-prd.md`:

- Goals and non-goals
- Scope (in / out)
- Functional requirements (numbered `FR-N`)
- Non-functional requirements (`NFR-N`: performance, availability, compliance)
- KPIs and success metrics
- Dependencies and constraints
- Open questions

---

## Phase 7 — Epics & Features

Deliver in `07-epics-features.md` — **Jira-compatible**:

```markdown
### Epic: [EPIC-1] Title
**Description:** ...
**Features:**
#### [FEAT-1.1] Title
**User Story:** As a ... I want ... so that ...
**Acceptance Criteria:**
- [ ] AC-1.1.1 Given ... When ... Then ...
```

Prioritize MoSCoW. Link stories to PRD `FR-N`.

---

## Phase 8 — MVP

Deliver in `08-mvp.md`:

| Version | Scope | Timeline | Exit criteria |
|---------|-------|----------|---------------|
| MVP v1 | | ≤6 weeks (flag if longer) | |
| MVP v2 | | | |
| MVP v3 | | | |

- **Explicitly NOT building** (defer list with rationale)
- Technical debt accepted in v1
- AI features: v1 vs later (avoid AI in v1 unless core value prop)

---

## Phase 9 — Architecture

Deliver in `09-architecture.md`:

- High-level architecture narrative
- C4 Context diagram (Mermaid C4 or structurizr-style)
- Container diagram
- Component diagram (core domains only)
- Key ADRs (2–3) using ADR-lite format
- Start **modular monolith** unless scale/team boundaries require services

---

## Phase 10 — Backend Domain

Deliver in `10-backend-domain.md` using **Go + DDD + Hexagonal** (or `--stack` override):

- Bounded contexts map
- Per context: Aggregates, Entities, Value Objects
- Domain events (name, payload sketch, producers/consumers)
- Application services (commands/queries)
- Port interfaces (driving/driven)
- Repository contracts

No full code — design-level only.

---

## Phase 11 — API

Deliver in `11-api.md`:

- REST resource model
- OpenAPI 3.1 skeleton (`openapi.yaml` snippet or separate file) for MVP endpoints
- DTOs with validation rules
- Error model (codes, HTTP mapping, client-safe messages)
- Pagination, filtering, idempotency where relevant

---

## Phase 12 — Database

Deliver in `12-database.md`:

- ERD (Mermaid `erDiagram`)
- Table definitions (columns, types, constraints)
- Indexes with rationale
- Migration strategy (tooling, zero-downtime approach)
- Multi-tenancy model if applicable

---

## Phase 13 — Security

Deliver in `13-security.md`:

- Authentication (session vs JWT vs OIDC — recommend one)
- RBAC model (roles, permissions matrix)
- Audit logging requirements
- Rate limiting strategy
- OWASP Top 10 mitigations mapped to this product
- Data classification and PII handling

---

## Phase 14 — DevOps

Deliver in `14-devops.md`:

- CI/CD pipeline stages
- Environments (local, staging, prod)
- Observability: traces, metrics, logs (OpenTelemetry)
- Monitoring and alerting (SLOs, on-call triggers)
- Secrets and config management

---

## Phase 15 — AI & Agents

Deliver in `15-ai-agents.md`:

- AI use cases ranked by ROI and risk
- Agent use cases (or explicit "no agents in v1" with rationale)
- Agentic architecture (tools, memory, guardrails, human-in-the-loop)
- Base prompt contracts (role, output schema, constraints — not full prompts)
- RAG: needed or not; chunk strategy if yes
- Vector DB selection (or skip)
- Quality evaluation: golden sets, regression checks, cost/latency budgets
- **Anti-patterns to avoid** for this product

Cross-reference `ai-engineering` skill patterns.

---

## Phase 16 — Roadmap

Deliver in `16-roadmap.md`:

- 3-month roadmap (themes, milestones)
- 6-month roadmap
- 12-month roadmap
- Dependencies between themes
- Staffing assumption (solo / small team / funded team)

---

## Phase 17 — Risks

Deliver in `17-risks.md`:

| Category | Risk | Likelihood | Impact | Mitigation |
|----------|------|------------|--------|------------|
| Technical | | | | |
| Business | | | | |
| Adoption | | | | |
| Scalability | | | | |
| AI/Model | | | | |

Include residual risk after mitigation.

---

## Phase 18 — Execution Plan

Deliver in `18-execution-plan.md`:

- Week-by-week plan (first 12 weeks)
- Dependencies (critical path)
- Milestones and deliverables
- Validation gates tied to Phase 2 kill criteria
- Definition of Done for MVP v1

---

## Confidence & evidence tags

Use inline tags throughout all phases:

- `[VERIFIED]` — supported by user-provided data or cited source
- `[ASSUMPTION A-NNN]` — unverified; must appear in register
- `[UNKNOWN]` — needs research
- `[AI-GIMMICK-RISK]` — AI proposed but weak justification
