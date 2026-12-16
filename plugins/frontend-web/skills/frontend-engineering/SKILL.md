---
name: frontend-engineering
description: Use when building UI components, pages, state management, data fetching, or client-side logic with React, Next.js App Router, TypeScript, TailwindCSS, TanStack Query, or Zustand.
---

# Frontend Engineering

Use for UI and client-side logic. For Next.js API routes and Server Actions domain logic, coordinate with `backend-node` when non-trivial.

## Stack Defaults

- Next.js App Router + React 19 when present
- TypeScript strict: no `any`, no implicit any
- Tailwind + shadcn/ui when project already uses them
- TanStack Query for server state; Zustand for client-only state
- Do not use `useEffect` for data fetching when Query or RSC exists

## Server vs Client (Next.js)

| Need | Use |
|------|-----|
| Static/read-mostly | Server Component |
| Interactivity, hooks, browser APIs | `"use client"` |
| Mutations | Server Actions or API + Query mutation |

Keep client bundles small; lazy-load heavy client components.

## Component Rules

- Separate presentation from business logic
- Named prop interfaces
- **Always** loading, error, and empty states
- ~200 line soft limit per component—extract subcomponents

## Data Fetching

- Query owns cache, retries, stale time
- Optimistic updates only with rollback path
- Route-level error boundaries minimum
- Prefetch on hover for critical navigation paths

## Performance

- `next/image` for images in Next.js
- Dynamic `import()` for heavy charts/editors
- Question dependencies >50kb gzip before adding

## Accessibility

- Semantic HTML first
- Keyboard reachable interactive elements
- Labels on icon-only buttons
- WCAG AA contrast minimum

## Verification Loop

```bash
npm run lint          # or pnpm/yarn
npm run type-check    # when configured
npm test              # unit/component
npm run build         # before release-touching changes
```

## Agent Rules

- Read existing components for patterns before creating new primitives
- Do not introduce a second styling system
- Do not fetch in `useEffect` if the repo already uses Query/RSC

## Stop / Re-spec

- New global state for server-fetched data
- Breaking public component API without caller update plan

For React/Next.js review judgments, read [references/standards.md](references/standards.md) when the changed UI needs details on component boundaries, forms, styling, accessibility, or testing.
