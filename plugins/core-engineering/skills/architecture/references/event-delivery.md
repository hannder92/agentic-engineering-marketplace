# Event Delivery Decisions

Read this when a design sends events across a process boundary or commits data
and publishes an event as one business operation. Keep the design proportional
to the actual failure cost and the repository's existing infrastructure.

## Define the contract before implementation

- Name the producer, consumers, data owner, event schema/version, and whether
  consumers need ordering.
- State the delivery behavior the broker and consumer actually provide.
  Assume duplicates and retries are possible unless the infrastructure proves
  otherwise; make consequential consumers idempotent by stable event identity.
- Define retry bounds, poison-message handling, and a way to inspect and
  replay failed deliveries when losing an event would harm users or data.
- If a database write and event publication must remain consistent, choose a
  concrete coordination strategy (for example, a transactional outbox) and
  explain how the publisher resumes after a crash. Do not describe two
  independent writes as atomic.
- Plan schema evolution and consumer compatibility before removing fields.
  Decide what telemetry exposes lag, failures, and duplicate handling.

## Review question

Describe what happens when the process crashes after the database commit but
before publish, when delivery is duplicated, and when a consumer fails
permanently. A design without answers to the applicable scenarios is not
ready to implement.
