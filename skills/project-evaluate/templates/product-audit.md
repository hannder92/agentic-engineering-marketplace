# Product Audit Template

## `evaluation.md`

```markdown
# Product Evaluation: {Name}

**Slug:** `{slug}`  
**Repo:** `{path}`  
**Date:** {date}  
**Audit type:** code-only | code + live UI  
**Focus:** {ux | product | engineering | all}

---

## Executive summary

{≤200 words. Current maturity level → target. Top 3 levers. Verdict focus.}

---

## North star & wedge

| | |
|-|-|
| **Stated purpose** | from README / docs |
| **Observed in code** | aligned / drift |
| **Core user loop** | {describe} |
| **Gap to "next level"** | one paragraph |

---

## Scorecard

| Dimension | Current (1–5) | Target (90d) | Evidence |
|-----------|---------------|--------------|----------|
| UX clarity | | | |
| Interaction quality | | | |
| Visual polish | | | |
| Product coherence | | | |
| Code health | | | |
| Client readiness | | | |
| Growth hooks | | | |

**Overall maturity:** {1–5} → **{target}**

---

## What's working (keep)

1.
2.
3.

## Top risks if unchanged

1.
2.
3.

---

## Verdict focus

**{UX-first | Product-first | Engineering-first | Balanced | Pivot}**

---

## Next command

\`\`\`text
{exact slash command for top P0 IMP}
\`\`\`
```

## `ux-interactions.md`

Flows with Mermaid or tables; cite routes and components.

## `code-health.md`

Architecture sketch, test coverage notes, debt items with paths.

## `improvement-backlog.md`

All `IMP-NNN` items sorted P0 → P2.

## `_state.yaml`

```yaml
slug: {slug}
mode: product
repo_path: {absolute path}
focus: all
audit_type: code-only | live
maturity_current: 3
maturity_target: 4
verdict_focus: ux-first
evaluated_at: {ISO8601}
top_imp: IMP-001
```
