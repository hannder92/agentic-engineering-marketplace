# React / Next.js frontend standards

Reference checklist for React/Next.js (App Router) frontend code — components, hooks, styling, accessibility, performance.

## Relationship to other installed skills

If a dedicated React best-practices plugin/skill is installed (covering generic component structure, hooks, accessibility, and TypeScript hygiene), let it own generic React findings and use this skill for the Server/Client Component boundary, Tailwind/shadcn conventions, forms, and i18n — don't restate the same finding under both skills.

If framework-specific Next.js or shadcn plugins/skills are installed, defer to them for exact framework API or CLI mechanics — this skill stays at the "what's the right call and why" level, not framework API reference.

## Server/Client Component boundary

- Default to Server Components. Add `"use client"` only when the component genuinely needs interactivity (event handlers, state, effects, browser-only APIs) — not preemptively.
- Push `"use client"` as far down the tree as possible: a client-only leaf (e.g. one button with an `onClick`) shouldn't force its entire parent subtree to become client components. Pass server-rendered children through as `props.children` into a thin client wrapper instead.
- Data fetching happens in Server Components (or Server Actions) wherever possible — don't fetch client-side with `useEffect` when the data is available at render time on the server.
- Never pass secrets, unfiltered DB rows, or server-only values as props into a Client Component — anything passed across the boundary is serialized to the client.

## Component composition

- Components should have one clear responsibility — presentational vs. container/data-fetching split when a component is doing both nontrivially.
- Prefer composition (`children`, slots, compound components) over prop-drilling a growing list of configuration flags into one component.
- Colocate a component with what it belongs to (feature folder) rather than a single flat `components/` dump, unless the project's existing convention is otherwise — match what's already there.

## Naming

- Component files/exports in `PascalCase`; hooks in `camelCase` prefixed with `use` (`useUserSession`) — this is also what lets the Rules of Hooks lint correctly identify hook calls.
- Boolean props read as a predicate (`isOpen`, `hasError`), event-handler props as `onX` (`onSubmit`, `onSelect`) — matches native DOM/React convention so consumers can guess the API.
- Match the project's existing file-naming convention (co-located `Component.tsx` + `Component.test.tsx`, or a `kebab-case` folder-per-component pattern) rather than introducing a second one.

## Hooks discipline

- Rules of Hooks: no conditional/looped hook calls. `eslint-plugin-react-hooks` should be clean, not suppressed.
- `useEffect` is for synchronizing with an external system (subscriptions, DOM APIs, non-React widgets) — not for computing derived state (use a plain computation or `useMemo`) and not for responding to a prop change that a plain render-time calculation could handle.
- Custom hooks extracted when logic (not just JSX) is reused across 2+ components, or when a component's hook calls need a name to be understandable on their own.
- Stable dependency arrays: missing deps hide bugs, arbitrarily suppressed lint warnings (`// eslint-disable-next-line react-hooks/exhaustive-deps`) need a stated reason.

## Styling (Tailwind + shadcn/ui)

- Use the project's `cn()` utility (clsx + tailwind-merge) for conditional/merged class names instead of string concatenation or template literals with manual dedup.
- Prefer existing design tokens (spacing scale, color tokens, typography scale from the Tailwind config/theme) over one-off arbitrary values (`px-[13px]`, hardcoded hex colors) — an arbitrary value in a diff is a signal to check whether an existing token should have been used instead.
- Extend shadcn/ui components via their variant system (`cva` variants) rather than overriding with ad hoc classes at every call site when the same override repeats more than once — that repetition belongs in the component's variant definition.
- Dark mode (if the project supports it): new UI must define both states, not just default/light.

## Accessibility

- Semantic HTML first (`button`, `nav`, `header`, `label` associated with its input) before reaching for ARIA — ARIA supplements semantics, it doesn't replace them.
- Every interactive element is keyboard-operable and has a visible focus state; a `div onClick` without `role`/`tabIndex`/keyboard handling is not accessible.
- Images have meaningful `alt` (or `alt=""` if purely decorative, explicitly).
- Color is never the only signal (error states, required fields, status indicators need a text/icon cue alongside color).
- Form inputs have associated labels (not just placeholder text as the only label).

## Performance

- Avoid unnecessary client-side re-renders: memoize expensive computations (`useMemo`) and stable callbacks passed to memoized children (`useCallback`), but don't reach for these preemptively on cheap components — measure or reason about the actual render cost first.
- Images through `next/image` (automatic sizing/lazy-loading/format negotiation) rather than a bare `<img>`, unless there's a specific reason not to.
- Code-split heavy client-only widgets (charts, editors, maps) with `next/dynamic` and `ssr: false` where they're not needed for first paint.
- Avoid importing an entire library for one function — check for a tree-shakeable import path.

## Forms

- `react-hook-form` + `zod` (via `zodResolver`) as the default pattern where the project already uses this combination — validate on both client (UX) and server (Server Action/API route re-validates, see `backend-node`).
- Disable the submit control and show pending state during submission; handle and surface server-side validation errors distinctly from client-side ones.

## i18n

- Route all user-facing strings through the project's localization helper (e.g. a `getLocalizedString`-style function) rather than hardcoding strings inline, if the project has i18n infrastructure.

## Testing

- React Testing Library: test what the user sees/does (queries by role/label text), not implementation details (no querying by class name or internal state).
- Playwright for end-to-end flows spanning multiple pages/interactions that RTL component tests can't cover.

## Anti-patterns to flag in review

- `"use client"` on a component that does no client-only work.
- `useEffect` used to derive state from props/state that could be computed inline.
- Arbitrary Tailwind values duplicating an existing token.
- `div`/`span` with `onClick` and no keyboard/role/focus handling.
- Fetching data client-side in `useEffect` when it was available server-side.
- Inline styles or ad hoc CSS bypassing the design system without a stated reason.
