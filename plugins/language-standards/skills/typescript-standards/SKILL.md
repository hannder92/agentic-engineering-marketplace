---
name: typescript-standards
description: "TypeScript and JavaScript language standards: type design, narrowing, errors, async, modules, tsconfig, testing, tooling. Use when writing or reviewing .ts, .tsx, .mts, .js, or script blocks in .vue/.astro files."
---

# TypeScript standards

Judgment calls a formatter or linter cannot make. The repository's config and established patterns win over this file; framework rules live in `frontend-engineering`, `frontend-vue`, `astro`, and `backend-node`.

## Version baseline (checked 2026-12-15)

- Read the installed version before suggesting syntax or flags. TypeScript 7 is the native (Go) compiler; code that compiles cleanly on 6.0 without `ignoreDeprecations` is expected to compile on 7.0.
- **Vue, Astro, Svelte, and MDX projects stay on TypeScript 6**, and `typescript-eslint` still needs the 6.0 API: 7.0 ships no programmatic API. Check whether that changed before proposing an upgrade.
- From 6.0, `strict` is on by default, `types` defaults to `[]`, and `rootDir` defaults to the tsconfig directory. 7.0 removed `baseUrl`, `target: es5`, and `moduleResolution: node`.
- Node runs `.ts` directly by stripping types (stable since 24.12): no enums, runtime namespaces, parameter properties, or `paths`, and imports need the file extension.

## Compiler settings

For new projects, beyond `strict`: `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `verbatimModuleSyntax`, `noImplicitOverride`, `noFallthroughCasesInSwitch`; add `erasableSyntaxOnly` when Node runs the source. In an existing project, tightening a flag is its own change, never a side effect of a feature.

## Type design

- Make invalid states unrepresentable: a discriminated union (`{ status: 'ok'; data: T } | { status: 'error'; error: E }`) instead of several optional fields that must agree.
- Close unions with an exhaustive check (`const _: never = value`) so a new variant is a compile error at every site.
- Derive, don't repeat: `z.infer`, `typeof`, `keyof`, `Pick`/`Omit`, `ReturnType`. Two hand-written copies of a shape drift apart.
- `satisfies` checks a literal without widening it; `as const` for literal tables. Prefer a const object or string union over `enum`.
- Annotate exported function signatures; let locals infer.
- Use `readonly` on inputs a function must not mutate. Brand IDs (`string & { __brand: 'UserId' }`) only where mixing them up is a real bug.
- Generics must earn their place: a type parameter used once is usually just `unknown` or the concrete type. Stop before type-level programming that the next reader cannot debug.

## Narrowing and escape hatches

- No `any` in new code. Take `unknown` and narrow.
- `as` asserts without checking. Allowed after a runtime check the compiler cannot follow, or in tests; never on parsed JSON, `fetch` results, or storage.
- `!` needs a reason why the value exists. With `noUncheckedIndexedAccess`, handle the `undefined` instead.
- `@ts-expect-error` with a reason over `@ts-ignore`: it fails once the problem is gone.
- Types vanish at runtime. Parse external data (requests, env, storage, third-party responses) with the project's schema library and use the parsed value from there on.

## Values and equality

- `??` for defaults; `||` also replaces `0`, `''`, and `false`.
- `===` always, except `== null` for "null or undefined" if the repo allows it.
- Do not mutate arguments. `toSorted`, `toReversed`, and `with` return copies; `sort` and `reverse` mutate. Check the runtime target first.
- Money is never a binary float: integer minor units or a decimal library, with rounding at one defined point.
- Dates: `new Date('YYYY-MM-DD')` is UTC midnight and shows the previous day west of Greenwich. Store instants in UTC, keep calendar dates as dates, and format with an explicit time zone.

## Errors

- Throw `Error` subclasses, never strings. Keep the origin: `new Error('loading invoice 42', { cause: err })`.
- `catch (err)` is `unknown`: narrow before reading `.message`.
- Return a result union for failures the caller must branch on; throw for bugs and unexpected states. Follow whichever the codebase already uses.
- An empty `catch` needs a comment saying why ignoring is safe.

## Async

- Every promise is awaited, returned, or explicitly `void`-ed with its own error handling. `no-floating-promises` catches this.
- Independent work runs in `Promise.all`; use `allSettled` when partial success is valid. An `await` in a loop should be deliberate, and unbounded `Promise.all` over user data needs a concurrency limit.
- `array.forEach(async …)` does not wait. Use `for…of` or `Promise.all(map)`.
- Pass an `AbortSignal` through cancellable work and set a timeout on network calls. In UI code, ignore or cancel stale responses.

## Modules and naming

- ES modules, `import type` for types, named exports unless the framework requires a default.
- Avoid barrel files in app code: they hide cycles and hurt tree-shaking.
- No side effects at import time outside entry points.
- `camelCase` values, `PascalCase` types and components, no `I` prefix; booleans read as predicates (`isOpen`, `hasError`). Match the repo's file naming.

## Security

- No `eval`, `new Function`, or unsanitized `innerHTML`/`v-html`/`dangerouslySetInnerHTML`.
- Merging untrusted objects can pollute prototypes: validate keys, or use `Map`.
- Anything bundled for the browser is public, including `NEXT_PUBLIC_*` and `VITE_*` variables.
- Review new dependencies and their install scripts; commit the lockfile and install with `npm ci` or the frozen equivalent in CI.

## Testing

- Use the repo's runner. Test behavior through the public API, and cover the boundary values the types cannot express.
- Control time and randomness; restore mocks between tests.
- Test type-level contracts only for exported generic utilities.

## Gates

Run the scripts in `package.json`, normally: type-check (`tsc --noEmit`, `vue-tsc`, `astro check`), ESLint, formatter check, tests, build. A passing type-check does not prove the code compiles in the bundler, so run the tests or build too.

## Flag in review

- `any`, `as`, or `!` added to silence an error.
- Optional fields that are only valid in certain combinations.
- Unvalidated `JSON.parse`, `fetch().json()`, or `localStorage` data.
- Floating promises; `forEach(async)`.
- A hand-written type duplicating a schema or ORM type.
- `||` used for a default where `0` or `''` is valid.
