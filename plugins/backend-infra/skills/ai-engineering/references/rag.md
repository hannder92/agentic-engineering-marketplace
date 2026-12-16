# RAG Reference

## Chunking

| Content type | Strategy |
|--------------|----------|
| Docs / markdown | Header-aware chunks, 512–1024 tokens |
| Code | Function/class level with path metadata |
| Tables | Row batches with column headers in chunk |

## Retrieval pipeline

```
query → embed → retrieve top-k → (optional rerank) → filter ACL → assemble context → LLM
```

## Guardrails

- Max chunks and max tokens injected
- Reject retrieval when confidence below threshold; say "insufficient context"
- Block cross-tenant IDs in metadata filters

## Anti-patterns

- Whole-repo dump into one prompt
- No source attribution when user must verify facts
- Embedding model swap without re-index plan
