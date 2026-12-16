# Product Audit Rubric (`--product`)

Apply when evaluating an **existing codebase**.

## Exploration checklist

Copy and complete:

```
- [ ] README + product intent understood
- [ ] Router / sitemap mapped
- [ ] Core user loop identified (input → feedback → decision)
- [ ] P0 screen(s) read in source
- [ ] E2E / critical path tests read or gap noted
- [ ] Error + empty states found (or missing)
- [ ] i18n / copy tone reviewed
- [ ] Test + lint commands run (or skip reason)
- [ ] constitution / project rules checked
```

## UX & interaction lenses

Evaluate from **client perspective** (end user, not admin-only):

| Lens | Questions |
|------|-----------|
| **First 10 seconds** | What job does the screen communicate? Hero clear? |
| **Loop closure** | Does action → feedback → next action exist? |
| **Friction** | Unnecessary steps, modals, jargon, scroll to act |
| **Trust** | Loading states, errors, data clarity, destructive confirm |
| **Mobile** | 390px layout from code (responsive classes, e2e viewports) |
| **Empty states** | Alivio / neutro / alerta — copy + CTA |
| **Power user** | Keyboard, shortcuts, batch — if B2B |

## Code health lenses

| Lens | Red flags |
|------|-----------|
| **Boundaries** | Business logic in views; cross-layer imports |
| **Tests** | No e2e on money/critical path; AC untraceable |
| **Duplication** | Copy-paste flows; 3 similar modals |
| **Secrets / PII** | Hardcoded keys; logs with sensitive data |
| **Performance** | N+1 in UI data fetch; huge bundles on landing |

## Maturity model

| Level | Description |
|-------|-------------|
| 1 | Works for builder; fragile UX |
| 2 | Core loop works; rough edges |
| 3 | **Production-ready SMB** — consistent UX, tested paths |
| 4 | Delight + metrics; optimized loops |
| 5 | Category leader polish |

Target for "level-up" sprint: **+1 level in 90 days** on weakest dimension.

## IMP priority guide

| Priority | When |
|----------|------|
| **P0** | Blocks core job, trust, or data integrity |
| **P1** | Clear ROI on retention/conversion/dev speed |
| **P2** | Polish, nice-to-have |

## Live UI protocol (`--live`)

1. Identify URL from dev script (e.g. `localhost:5173`)
2. Visit: landing/login → core dashboard → one create/edit flow
3. Capture: layout hierarchy, broken states, console errors if visible
4. If browser unavailable: document limitation; max depth from code + e2e

## Anti-patterns in audit output

- Generic "add dark mode" without user evidence
- Recommending rewrite in another framework
- Listing 50 items without priority
- Ignoring what already works well (include **Keep** section)
