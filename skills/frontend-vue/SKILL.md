---
name: frontend-vue
description: Designs and implements Vue 3 frontend applications using the Composition API, script setup, Pinia state management, and Vite tooling. Use when the codebase has .vue Single-File Components, a Vue/Nuxt package.json, or Pinia stores, and there is no React/Next.js primary runtime — for React/Next.js work use frontend-engineering instead.
---

# Frontend Vue

Use for Vue 3 component, composable, and store work. Not for React/Next.js — that is `frontend-engineering`. Not for a project's own business/domain conventions layered on top of Vue — check for a project-scoped Vue skill first (e.g. `<repo>/.agents/skills/`) and prefer its rules where the two would conflict; this skill covers the framework mechanics that hold regardless of project.

## Default shape

Composition API + `<script setup>` + Single-File Components (SFC) is the current official default — it groups code by logical concern (not by options-API section) and gives composables a natural home for logic reuse. Reach for the Options API only when the codebase already uses it consistently; don't mix the two styles within one component.

```vue
<script setup lang="ts">
import { ref, computed } from 'vue'

const props = defineProps<{ status: string }>()
const count = ref(0)
const doubled = computed(() => count.value * 2)
</script>
```

## Reactivity

- Default to `ref()` for state, including objects — it composes better with destructuring, function args, and `computed`/`watch` than `reactive()`.
- Reach for `reactive()` only for a genuinely deep, always-together object where `.value` noise would hurt readability more than the destructuring loss costs.
- Keep template expressions simple — an inline expression doing real logic belongs in a `computed` or a named function, not the template.

## Components (official style guide — Priority A, treat as non-negotiable)

- Multi-word component names, except the root `App` (prevents collision with current/future native HTML elements).
- Declare every prop's type; add validation for anything with real constraints. Never accept untyped/unvalidated props.
- Always key `v-for`, especially on components — unkeyed lists break state/identity across re-renders.
- Never put `v-if` and `v-for` on the same element — `v-if` runs first and can't see the loop variable. Filter with a `computed` or move `v-if` to a wrapping `<template>`.
- Scope component styles (`<style scoped>`, CSS modules, or a consistent BEM-style convention) — leave global styles to the root `App` and layout components only.

## Components (strongly recommended)

- One component per file when a build step exists.
- PascalCase component names in SFCs/JS; kebab-case only in in-DOM templates.
- Prefix base/presentational components consistently (`Base*`, `App*`, or `V*`) so they're easy to spot.
- Name tightly-coupled child components with their parent as a prefix (`TodoListItem` under `TodoList`), and order name words from general to specific (`SearchButtonClear`, not `ClearSearchButton`).
- camelCase prop names in JS; kebab-case when passed in an in-DOM template.

## Pinia (official state management)

- One store per file, defined with `defineStore('name', ...)`; the exported composable is named `use<Name>Store`.
- Prefer setup-style stores (`ref`/`computed`/`function` inside the `defineStore` callback) for Composition-API codebases — closer to component code, supports watchers/composables directly. Option-style stores (`state`/`getters`/`actions` object) are fine for simpler stores or teams more comfortable with that shape; don't mix both styles across sibling stores without a reason.
- Destructuring a store's reactive state directly breaks reactivity. Use `storeToRefs(store)` for state/getters; actions can be destructured directly since they're already bound.
- Organize stores by feature/domain, not by data shape — a store should own one cohesive slice of state, not mirror a database table 1:1.
- Type state and action return values explicitly in TypeScript stores; don't let them fall back to inferred `any` through an untyped API call.

## Testing

```bash
npm test          # or pnpm test / yarn test — Vitest is the current default
npm run type-check # vue-tsc, when present
```

- Test composables and store logic independent of component mounting where possible — they're plain functions/Pinia instances, not tied to rendering.
- Initialize a fresh Pinia instance per test; don't share store state across tests.

## Stop / Re-spec

- A component mixing Options API and Composition API in the same file
- `v-if` and `v-for` on the same element
- A store destructured without `storeToRefs`, then reactivity bugs blamed elsewhere
- Untyped or unvalidated props on a component with real constraints

## Related

Read [references/standards.md](references/standards.md) for composables, SSR/Nuxt notes, and TypeScript patterns in more depth. For a project's own domain/architecture conventions layered on Vue, defer to that project's own skill — this one stays framework-generic.
