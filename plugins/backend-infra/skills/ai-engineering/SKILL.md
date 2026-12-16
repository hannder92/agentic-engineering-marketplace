---
name: ai-engineering
description: Use when integrating LLMs, building AI agents, designing prompts, implementing RAG or retrieval systems, structuring AI workflows, or abstracting across multiple AI providers.
---

# AI Engineering

Use for production LLM features. Pair with `agentic-engineer-it` for coding-agent task scoping and workflow design.

## Provider Abstraction

Never bind to one vendor SDK in business logic:

```ts
complete(prompt, options) -> { text, usage, model }
```

Enables fallback, cost routing, and testing with stubs.

## Prompt Contract (required)

Every production prompt defines:

1. Role + task context
2. Output format (JSON schema if machine-consumed)
3. Constraints and anti-goals
4. 1–2 few-shot examples for complex formats

Version prompts in repo (`prompts/v1/...`) or config; note changes in changelog.

## Structured Outputs

- Schema-enforce when output drives code
- Validate before use; never regex-parse free text for structure
- Log validation failures with redacted input

## RAG (when retrieval applies)

- Chunk with overlap; store metadata (source, date, ACL)
- Rerank when precision matters
- Filter by tenant/user before LLM sees chunks
- Cite sources in user-facing answers when required

See [references/rag.md](references/rag.md).

## Agentic Workflows

- Single-responsibility tools with explicit schemas
- Log tool name, input hash, latency, outcome
- Max iterations per run; stop condition in system prompt
- Human approval for irreversible side effects

## Reliability

- Exponential backoff on 429/5xx
- Fallback model/provider chain
- Token and cost budgets per request/session
- Cache only when determinism is acceptable

## Eval Hooks

Before shipping prompt/model changes:

- Golden set of inputs → expected schema/properties
- Regression on latency and cost per request
- Safety: injection and PII leakage checks on sample set

## Context Engineering

- Inject only task-relevant context
- Stable system prompt; variable content in user turn
- Compress long histories; do not resend unchanged files

## Stop / Re-spec

- Unbounded agent loops
- Sending secrets or PII to models without redaction policy
- No eval for prompt changes affecting revenue or compliance

## More Detail

[references/rag.md](references/rag.md)
