# Vue 3 standards (deeper reference)

Grounded in the official Vue.js style guide (vuejs.org/style-guide), the official Pinia docs (pinia.vuejs.org), and the official composables guide. Load this when the SKILL.md body doesn't have enough detail for the decision at hand.

## Composables

- Name with camelCase starting with `use` — `useMouse`, `useFetch`, `useIncomeTotals`.
- Accept a ref, a getter function, or a raw value as input — never assume a plain value. Normalize with `toValue()` at the top of the function so callers can pass any of the three without the composable caring.
- If the composable reacts to a changing input, track it explicitly with `watch()`, or call `toValue()` inside a `watchEffect()` — don't read the input once at setup time and expect it to stay current.
- Return a plain object of refs, not a `reactive()`-wrapped object. Destructuring a plain object of refs preserves reactivity (`const { x, y } = useMouse()`); destructuring a `reactive()` object does not. If a caller wants dot-access without `.value`, they can wrap the whole return in `reactive()` themselves at the call site.
- Composables should use `ref()`, not `reactive()`, for their own internal state — same reasoning as component state.
- Composables must be called synchronously during `<script setup>` or `setup()` — the exceptions are `onMounted()` and code after an `await` inside `<script setup>` (Vue's compiler preserves the injection context across that specific await).
- Clean up side effects (event listeners, intervals, subscriptions) in `onUnmounted()`. For anything DOM-dependent, do the setup itself in `onMounted()` so it's SSR-safe.

## Pinia in depth

- Setup-style store:

```ts
export const useCounterStore = defineStore('counter', () => {
  const count = ref(0)
  const doubled = computed(() => count.value * 2)
  function increment() { count.value++ }
  return { count, doubled, increment }
})
```

- Option-style store (equivalent, more familiar if the team knows the Options API):

```ts
export const useCounterStore = defineStore('counter', {
  state: () => ({ count: 0 }),
  getters: { doubled: (state) => state.count * 2 },
  actions: { increment() { this.count++ } },
})
```

- A store only instantiates when a component or another store first calls its `use*Store()` function — don't worry about eagerly "registering" stores somewhere.
- Access properties directly on the store instance inside script code (`store.count`, no `.value` needed even though it's a ref under the hood) — Pinia unwraps top-level refs on the store object itself.
- `storeToRefs(store)` is specifically for keeping state/getters reactive across destructuring; it is not needed for actions, since actions are already bound to the store and safe to destructure directly.
- Prefer one store per file, colocated by feature/domain (`useCartStore`, `useAuthStore`), not by data shape. A store mirroring a raw DB table 1:1 is usually a sign the domain boundary is wrong, not that Pinia needs a new pattern.
- Cross-store composition: a store's setup function can call another store's `use*Store()` directly — that's the normal way to have one store read from another, no special wiring needed.

## TypeScript patterns

- Type props with `defineProps<{...}>()` (compiler-inferred), not the runtime `defineProps({...})` object form, when the project already uses `<script setup lang="ts">` — the type-only form gets full inference and catches mismatches at compile time.
- Type emits the same way: `defineEmits<{ change: [id: string] }>()`.
- In a setup store, type state explicitly at the `ref<T>()` call site when the initial value doesn't fully convey the type (e.g. `ref<User | null>(null)`), not by casting later with `as`.
- Avoid `any` from an untyped API response — parse it through the project's validation layer (Zod or equivalent) at the boundary, matching the same discipline as a backend API boundary, so the store's state type is the real, validated shape rather than the wire shape with an optimistic cast.

## SSR / Nuxt notes

- A setup store using `ref`/`computed`/`function` needs every piece of state it wants reactive to be explicitly returned from the store function — an internal `ref` that's never returned is invisible to devtools and, in SSR contexts, won't serialize/hydrate correctly.
- DOM access (`window`, `document`, browser-only APIs) belongs in `onMounted()`, never at the top level of `<script setup>` or inside a composable's synchronous body — that code runs on the server during SSR and will throw.
- If the project is Nuxt: prefer Nuxt's own data-fetching composables (`useFetch`, `useAsyncData`) over a hand-rolled `useFetch` composable for anything that needs to participate in SSR payload transfer and hydration — a custom composable that calls `fetch()` directly will double-fetch on the client after SSR unless it explicitly handles hydration itself.

## Testing

- Vitest is the current default test runner for Vue 3 projects (Vite-native, no separate config layer).
- Test composables as plain functions where they don't depend on component lifecycle — call them directly, assert on the returned refs' `.value`.
- For store tests, create a fresh Pinia instance per test (`setActivePinia(createPinia())` in a `beforeEach`) so tests don't leak state into each other.
- For component tests that use a store, prefer providing a real (freshly-created) Pinia instance over mocking the store — Pinia is cheap to instantiate and a real store catches wiring bugs a mock would hide.
