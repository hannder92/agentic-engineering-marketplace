---
name: perf-audit
description: "Performance audit for web (Core Web Vitals, bundle size, caching) and backend (queries, allocations, hot paths) code. Use before merging performance-sensitive changes or when asked to /perf-audit. Produces a prioritized action list, not a wall of micro-optimizations."
---

# /perf-audit

Performance audit against the current diff (or a named scope). Picks the web lens, the backend lens, or both, based on what changed. Output language matches the current conversation.

## Relationship to other installed skills

If a platform-specific performance optimizer or CDN caching plugin/agent is installed for the deployment target, prefer it for production Core Web Vitals and platform-specific caching mechanics — it reads real platform analytics, which beats static or browser-estimated numbers. Use this skill's web lens pre-merge, before production data exists, or on any hosting platform.

## Scope selection

```bash
git fetch origin --quiet
BASE=$(git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null || echo origin/main)
git diff --stat "$BASE"...HEAD
```

`BASE` is the remote's default branch (repos here use both `main` and `master`). If it cannot be resolved, use the branch's tracked upstream; if none exists, ask the user for the base ref and stop.

- Files under UI/frontend paths (`.tsx`, `.jsx`, client components, pages) → **web lens**.
- Files under API routes, services, repositories, database access, `.go`/`.rs`/`.kt`/`.java` backend code → **backend lens**.
- Both, if the diff spans both. State which lens(es) apply before starting.

Do not run a lens against code it doesn't apply to — an audit with zero backend findings because there were no backend changes is correct; don't invent findings to fill the section.

## Web lens

- **Core Web Vitals**: identify anything that could regress LCP (large above-the-fold images not using `next/image`/priority loading, render-blocking resources, slow server data fetch on the critical path), INP (heavy synchronous work in event handlers, unnecessarily large client bundles delaying hydration), CLS (images/embeds without reserved dimensions, content injected above existing content without a placeholder).
- **Bundle size**: check whether new dependencies are tree-shakeable and whether heavy client-only libraries (charts, editors, rich text, maps) are code-split with `next/dynamic`. Run the build if feasible and compare output size against the base branch.
- **Caching**: confirm cache headers / revalidation strategy (`fetch` cache options, route segment config, CDN caching per the project's `cdn-caching` conventions if applicable) are intentional, not accidentally `no-store` on cacheable data or accidentally cached on user-specific data.
- **Network waterfall**: if a dev server and browser automation or DevTools inspection tool are available, load the changed route and inspect network requests — look for sequential fetches that could be parallelized, oversized payloads, missing compression.

## Backend lens

- **N+1 queries**: any loop issuing one query per iteration instead of a batched query or an eager-loaded relation. This is almost always the highest-impact finding when present — call it out first.
- **Missing indexes**: a new query filtering/sorting/joining on a column with no supporting index, especially on a table expected to grow.
- **Algorithmic complexity**: nested loops over collections that scale with request size or data volume where a map/set lookup would make it linear.
- **Allocations / hot-path overhead**: unnecessary copies or allocations inside a loop or a frequently-called function (language-specific — see the matching `<language>-standards` skill).
- **Blocking I/O on hot paths**: synchronous/blocking calls inside an async or concurrent context that stall the event loop / worker thread.
- **Cache opportunities**: repeated identical expensive computation or query within a request or across requests that has no caching, where the data is safe to cache (bounded staleness is acceptable for the use case).
- **Connection pooling**: a new code path that opens its own DB/HTTP connection instead of using the shared pool/client.

## Prioritization

Rank findings by **impact × likelihood of being hit**, not by how easy they are to explain. A single N+1 query on a hot list endpoint outranks five micro-optimizations on a rarely-called admin route. Do not include changes with no measurable or reasoned impact — no micro-optimizations justified only by "it's technically faster."

### Output format

```
## Performance Audit

### Scope
<web / backend / both, and which files/routes were in scope>

### Findings (priority order)
🔴 High impact — file:line
Problem: …
Why it matters: … (expected impact: latency/throughput/bundle size, with a rough magnitude if estimable)
Evidence: …
Recommendation: … (concrete fix, with a code sketch if non-obvious)

### Not flagged
<call out anything that looks like a perf issue at a glance but isn't, so it's not re-litigated later>

### Action plan
Ordered list of what to fix, cheapest-high-impact first.
```

## Invocation

- `/perf-audit` — audits the current branch's diff against its base; lens auto-selected from changed files.
- `/perf-audit <base-ref>` — override the base ref.
- `/perf-audit --web` / `/perf-audit --backend` — force a single lens instead of auto-detecting from the diff.

## Do NOT

- Do not recommend a rewrite/major refactor as the only fix when a targeted change (add an index, batch a query, memoize a computation) solves it.
- Do not flag micro-optimizations without a stated, reasoned impact.
- Do not guess at metrics — state "estimated" vs "measured" explicitly, and measure via `next build` output / browser or DevTools network timing / `EXPLAIN` on a query when feasible instead of guessing.
