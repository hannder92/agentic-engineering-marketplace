---
name: backend-node
description: Designs and implements Node.js and TypeScript backend services including REST APIs, BFF layers, Prisma or TypeORM persistence, and Express, Fastify, Nest, or Hono stacks. Use when the codebase uses package.json server scripts, NestJS, Fastify, Hono, Prisma, or TypeScript API routes without a Go/JVM primary runtime.
---

# Backend Node / TypeScript

Use for Node server and BFF work (not Next.js UI—that is `frontend-engineering`).

## Layout

```text
src/
├── modules/<domain>/
│   ├── routes.ts | controller.ts
│   ├── service.ts
│   └── repository.ts
└── shared/       # db, logger, errors, config
```

## API Rules

- Validate external input with the project's established library at the boundary.
- Preserve the project's published error and versioning contract; use `api-standards` for a new API.
- Use idempotency protection when retries could duplicate a consequential side effect.
- Never return raw stack traces to clients

## Data

- Prisma/TypeORM: migrations committed; indexes on filter/sort columns
- Transactions for multi-step writes
- Use connection pooling in production configs

## Next.js Server Actions / Route Handlers

When API lives inside Next.js:

- Keep server actions thin; domain logic in `lib/`
- Validate `FormData` and JSON with Zod
- Authenticate and authorize access to the affected resource or tenant in every privileged action, including reads.

## Testing Loop

```bash
npm test          # or pnpm test / yarn test
npm run lint
npm run type-check  # when present
```

## Observability

- Pino or structured JSON logs with `requestId`
- OpenTelemetry for Nest/Fastify when repo supports it

## Stop / Re-spec

- `any` types in new code
- Missing validation on user-controlled input
- Secrets in source or committed `.env`

## Related

Load `typescript-standards` for the language itself. Read [references/standards.md](references/standards.md) when server-side TypeScript layering, validation, auth, data access, or review decisions need more detail.
