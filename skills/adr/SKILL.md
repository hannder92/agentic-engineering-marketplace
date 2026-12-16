---
name: adr
description: "Generate an Architecture Decision Record for a non-trivial technical decision — captures context, decision, alternatives considered, and consequences. Use when asked to /adr, or proactively suggest it after a significant architectural choice is made in conversation."
---

# /adr

Writes an Architecture Decision Record (ADR) documenting a technical decision, so future readers know *why*, not just *what*. Content of the ADR file itself is written in English (portable engineering artifact); any conversational surfacing of it follows the current conversation's language.

## When to use

- Explicit `/adr` invocation.
- Proactively suggest (don't auto-create) after the conversation has settled on a non-trivial technical decision: a new architectural pattern, a library/framework choice with real tradeoffs, a significant deviation from an existing convention, a decision that would be expensive to reverse. Not for routine implementation choices (variable names, which existing utility to call) — those don't need an ADR.

## Step 1 — Determine storage convention

Check, in order:
1. An existing `docs/adr/` directory with numbered files (`NNNN-title.md`) — follow its exact format and numbering.
2. A project convention doc (`CONTRIBUTING.md`, `AGENTS.md`, `constitution.md`, `ARCHITECTURE.md`) that specifies where decisions are recorded (e.g. a project using SDD-style `specs/` history should follow that, not force a generic ADR directory).
3. If neither exists, default to `docs/adr/0001-title.md`, incrementing from the highest existing number, kebab-case title.

Do not create a new convention that conflicts with one already in use — match what's there.

## Step 2 — Gather the decision content

Pull from the current conversation and, if needed, `git log`/diff for context already implemented:

- What decision was made.
- What problem/context prompted it (constraint, incident, requirement, limitation of the previous approach).
- What alternatives were considered and why they were not chosen — this is the part most often missing from real-world ADRs and the most valuable to a future reader questioning the decision.
- Consequences: what this makes easier, what it makes harder, what new constraints or tech debt it introduces, what it's not addressing.
- Status: `Proposed` if not yet implemented, `Accepted` if it is, `Superseded by NNNN` if replacing a prior ADR (update the prior ADR's status too, don't leave it silently stale).

If any of the above is genuinely unclear from context, ask rather than inventing a plausible-sounding rationale.

## Step 3 — Write the ADR

```markdown
# NNNN. <Decision title, phrased as the decision itself, e.g. "Use Server Actions instead of API routes for form mutations">

## Status
<Proposed | Accepted | Superseded by NNNN>

## Context
<The situation, constraint, or problem that required a decision. Enough for someone with no prior context to understand why this was even a question.>

## Decision
<The decision, stated plainly and specifically.>

## Alternatives considered
- **<Alternative A>** — <why it wasn't chosen>
- **<Alternative B>** — <why it wasn't chosen>

## Consequences
**Positive:**
- <...>

**Negative / tradeoffs:**
- <...>

**Follow-ups:**
- <anything this decision defers or requires later>

## Related
- <links to related ADRs, specs, or issues, if any>
```

## Step 4 — After writing

Report the file path, and if it supersedes a prior ADR, confirm that ADR's status line was updated. Do not commit automatically — leave that to the user or a subsequent `/pr-create`.

## Invocation

- `/adr` — infers the decision from the current conversation.
- `/adr <title>` — use this title instead of inferring one.

## Do NOT

- Do not write an ADR for a decision that isn't actually contested or non-obvious — that produces noise future readers learn to skip.
- Do not invent alternatives that weren't genuinely considered just to fill the section — state "no alternatives were seriously considered" if that's the truth, with why.
- Do not backdate or reword a decision to sound more deliberate than it was — accuracy over polish.
