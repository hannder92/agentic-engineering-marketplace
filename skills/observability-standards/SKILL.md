---
name: observability-standards
description: "Cross-language standards for metrics, logging, tracing, alerting, and SLOs — RED/USE method, SLI/SLO definition, alert quality, dashboard design. Use when designing instrumentation for a service, or as the anchor reference when /pr-review evaluates the Observability lens."
---

# Observability standards

Cross-cutting practice for making a system's behavior legible in production — metrics, logs, traces, alerts, SLOs. Per-language logging conventions live in the `<language>-standards` skills and in `backend-node`'s standards reference; this skill covers what to instrument and why, independent of language.

## Metrics — what to instrument

- **RED method** for anything request-driven (an API endpoint, a queue consumer, an RPC handler): **R**ate (requests/sec), **E**rrors (error rate), **D**uration (latency distribution — track percentiles, p50/p95/p99, not just an average, since an average hides the tail that users actually feel).
- **USE method** for a finite resource (CPU, memory, connection pool, disk, queue depth): **U**tilization (how busy), **S**aturation (how much queued/waiting work), **E**rrors (resource-level error count). A saturated resource with low utilization (e.g. a connection pool maxed out while CPU is idle) is exactly the kind of thing USE surfaces that RED won't.
- Instrument at the boundary of every service/component that can fail or be slow independently — an internal function call inside one process usually doesn't need its own metric; a call to another service, a database, or a queue does.
- Avoid unbounded-cardinality labels on metrics (a user ID, a raw URL with path params, a request ID as a label) — this is one of the most common ways to blow up a metrics backend's cardinality and cost. Bucket/normalize high-cardinality values (route template instead of raw path) before attaching them as a label.

## Logging (cross-cutting policy)

- Log levels have a consistent meaning project-wide: `debug` for detail useful in development, `info` for normal operational events worth keeping, `warn` for something unexpected but handled, `error` for something that needs attention. Inconsistent level usage (errors logged as info, or info-level noise logged as warn) trains people to ignore the levels.
- A correlation/request ID is generated (or propagated from an inbound header) at the edge of the system and threaded through every log line and downstream call for that request — this is what makes it possible to reconstruct one request's full path across logs from multiple components.
- Never log secrets, tokens, full credentials, or unredacted PII. Log identifiers (user ID, order ID), not the sensitive payload itself.
- Don't log in hot loops or per-item in a batch — log once per request/operation with the outcome, or sample if per-item detail is genuinely needed at high volume.

## Tracing

- Distributed tracing (OpenTelemetry or the project's existing tracing stack) for any system with more than one network hop per request — a trace is what makes "which of these five services is actually slow" answerable without guessing.
- Span names describe the operation (`db.query.get_user`, `http.post./orders`), not implementation detail that will drift (a specific line number, a temp variable name).
- Propagate trace context across process boundaries (HTTP headers, message queue metadata) — a trace that stops at the first network hop isn't a distributed trace, it's a single-process trace with extra steps.

## SLIs / SLOs

- Pick SLIs (Service Level Indicators) that reflect actual user experience — request latency and success rate for a synchronous API, freshness/lag for an async pipeline — not an internal implementation metric nobody outside the team understands.
- Set SLO targets from the user impact of missing them, not an arbitrary round number — "99.9% of requests succeed" needs a stated reason tied to what breaks for users below that line, not "three nines sounded right."
- An error budget (the allowed unreliability under the SLO) is a decision-making tool: burn it deliberately on risky changes when there's budget left, slow down and prioritize reliability work when it's exhausted. If the project doesn't already use error budgets, don't introduce the full machinery for a single small service — a simpler "does this alert page anyone, and is that appropriate" check is enough at small scale.

## Alerting

- Alert on symptoms (elevated error rate, latency past a user-impacting threshold, SLO burn rate) that require a human to act, not on every metric anomaly. An alert with no clear action attached trains the on-call to ignore alerts.
- Every page-worthy alert links to a runbook (or has one inline) describing what to check first — an alert that just says "something is wrong" at 3am is a process failure, not just a monitoring gap.
- Distinguish page-now severity (user-facing impact, needs immediate action) from ticket-later severity (worth fixing, not worth waking someone up) — don't page for everything because it's easier than triaging severity up front.

## Dashboards

- One dashboard per service following a consistent template (traffic/RED metrics, error rate, latency percentiles, key resource saturation) rather than one sprawling dashboard per team with fifty ad hoc panels nobody reads end-to-end.
- A dashboard exists to answer "is this service healthy right now" at a glance and "where do I look next" when it isn't — panels that don't serve one of those two purposes are noise.

## Anti-patterns to flag in review

- New service/endpoint shipped with no metrics and no way to tell if it's healthy in production.
- High-cardinality label (user ID, raw path, request ID) attached to a metric.
- Alert with no runbook and no clear required action.
- Logging secrets/PII, or logging per-item inside a hot loop.
- A trace/span that stops at the first network hop instead of propagating context downstream.
- Dashboard sprawl: many panels, none tied to a specific "is it healthy" or "where's the problem" question.
