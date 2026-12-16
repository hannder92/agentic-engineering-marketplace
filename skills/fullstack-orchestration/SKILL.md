---
name: fullstack-orchestration
description: Routes multi-layer engineering work across backend, frontend, architecture, deployment, and AI skills. Use when a task spans more than one layer, when planning full-stack implementation, or when the user asks which skills or verification steps apply.
---

# Full-Stack Orchestration

Use this skill first for non-trivial work that crosses layers or runtimes.

## When to Use

- New features touching API + UI + data model
- Refactors affecting contracts between services and clients
- Releases involving app code and infrastructure
- User asks for "full stack", "end to end", or "implement feature"

## Skill Loading Matrix

Load **at most 3 domain skills** unless the user requests a full audit.

| Task signal | Load first | Then | Verify |
|-------------|------------|------|--------|
| **Greenfield SaaS idea** | `project-evaluate --idea` → `project-planning` (on Proceed) | `sdd` | evaluation + planning pack |
| **Existing product level-up** | `project-evaluate --product` | `sdd` on P0 IMP | IMP backlog → SDD |
| New feature in an SDD repo, or with traceable specs requested | `sdd` | `architecture` if boundaries change + touched layer skill(s) | project test/lint/build |
| Go API / workers | `backend-go` | `architecture` if boundaries change | `go test ./...` |
| Java / Kotlin service | `backend-jvm` | `architecture` if boundaries change | `./gradlew test` or `mvn test` |
| Node / TS API or BFF | `backend-node` | `architecture` if boundaries change | `npm test` / `pnpm test` |
| React/Next.js UI, pages, components | `frontend-engineering` | — | lint + component tests |
| Any stack without a matching skill above | project-scoped skill under `.agents/skills/` if the repo has one | path-scoped project rules | project test/typecheck/lint/build |
| CI/CD, Docker, release | `deployment` | `architecture` if new service | pipeline + health check |
| LLM, RAG, agents | `ai-engineering` | `agentic-engineer-it` | eval + schema validation |
| Coding-agent workflow / task scoping | `agentic-engineer-it` | task-specific skill | user-defined done criteria |

## Routing sequence (when applicable)

```
0. project-evaluate  → only for an unvalidated product/idea decision
1. project-planning  → only for greenfield SaaS ideas after Proceed
2. sdd              → only when the repository uses SDD or the task requires traceable specs
3. architecture     → when boundaries or contracts change
4. layer skill(s)   → implementation for touched runtimes
5. deployment       → only when shipping or changing runtime/CI
```

**Planning sub-skills** (when `/project-planning` delegates): `project-planning-product` · `project-planning-ux` · `project-planning-engineering` · `project-planning-ai`.

**Stop and re-spec** if: wrong assumption about stack, missing env/secrets, breaking migration without rollback, or ambiguous API contract.

## Cross-Cutting Done Checklist

Copy and complete before marking done:

```
- [ ] Spec acceptance criteria met
- [ ] Smallest correct diff (no drive-by refactors)
- [ ] Tests run (narrow during dev, full gate before done)
- [ ] Lint / typecheck pass for touched stack
- [ ] No secrets or credentials in code
- [ ] Breaking changes documented
- [ ] Observability considered (logs, traces, health) for backend/infra
```

## Stack Detection (read repo first)

| Signal in repo | Layer skill |
|----------------|-------------|
| `go.mod`, `*.go` | `backend-go` |
| `pom.xml`, `build.gradle.kts`, `*.kt`, `*.java` | `backend-jvm` |
| `package.json` + Express/Nest/Fastify/Hono | `backend-node` |
| `next.config.*`, `app/`, React `*.tsx` | `frontend-engineering` |
| Vue `*.vue` / Pinia | `frontend-vue` |
| `Dockerfile`, `.github/workflows`, `terraform/` | `deployment` |

If multiple runtimes exist, apply one skill per runtime touched—do not merge Go and JVM rules into one implementation pass.

## Progressive Disclosure

- Language rules: the `<language>-standards` skill for each language edited
- Go frameworks: `backend-go` → `references/patterns.md`
- JVM stack choice: `backend-jvm` → `references/patterns.md`
- Agent execution: `agentic-engineer-it`

