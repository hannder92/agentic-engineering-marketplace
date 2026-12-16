# Prompt, Context and Loop Engineering

Three related disciplines, all aimed at one outcome: the agent (or the product's LLM feature) reliably does the right thing with evidence.

- **Prompt engineering** — what one instruction says.
- **Context engineering** — what the model sees: instructions, files, tool results, memory, and what is left out.
- **Loop engineering** — how the model acts over many steps: plan, act, observe, verify, stop.

## Prompt engineering

Write prompts and agent instructions like a brief to a strong engineer who has zero context:

1. **Goal** — the outcome, not the steps, in one or two sentences.
2. **Context** — why it matters, who uses it, relevant files or links, constraints already decided.
3. **Acceptance criteria** — observable, testable conditions for done.
4. **Constraints** — scope limits, forbidden actions, approval gates, style to match.
5. **Output contract** — exact format; use structured output (JSON schema, tool calls) instead of parsing free text.
6. **Evidence** — what to report back (commands run, test output, file:line).

Rules:

- Explain the reason behind a rule; models generalize from reasons better than from bare commands.
- Positive instructions ("do X") beat prohibitions; keep "never" for real hazards.
- Examples must be varied and representative; one example gets copied literally.
- Remove contradictions across instruction layers (global `AGENTS.md` → repo `AGENTS.md` → skill → task). The nearest, most specific layer wins; say so when they conflict.
- Instruction files hold small, always-true facts (commands, conventions, hazards). Procedures belong in skills, loaded on demand.

## Context engineering

- Treat context as a budget. Every always-loaded line costs attention on every task; keep `AGENTS.md` short and factual.
- Progressive disclosure: skill description (always loaded) → `SKILL.md` body (on trigger) → `references/` (on need). Keep `SKILL.md` under ~500 lines.
- Prefer pointers over copies: link the canonical doc instead of duplicating it, so it cannot drift.
- Summarize long tool output; keep the facts and file:line references, drop the noise.
- Delegate broad searches or independent reviews to a subagent with a fresh context and a concrete brief; keep the main context for decisions.
- Persist durable lessons (non-obvious, repeated mistakes) to memory or instruction files; never persist secrets or one-off state.

## Loop engineering

The coding loop itself is defined once, in the skill's "Implementation loop". How to run it well:

- **Plan proportionally**: one line for trivial changes, a written plan with acceptance criteria for anything touching several files or a contract.
- **Verify with real signals**: tests, type-check, lint, build, running the app. The verifier must be able to fail.
- **Stopping criteria**: stop and ask when blocked on a user decision, when the same fix fails twice for the same reason, or when the next step is hard to reverse. Do not loop on retries.
- **Bounded autonomy**: long autonomous runs need a checkpoint cadence, a budget (time or iterations), and a clean recovery point (commit, stash, worktree).
- **Parallelism**: fan out only independent work (separate files, separate questions); join with a verification step.

## LLM features inside products

- Define the task and failure modes first; build a small eval set (real inputs, expected properties) before tuning prompts.
- A prompt or model change is an improvement only if it beats the baseline on the same eval set (`evals-scaffold`).
- Use structured outputs and validate them; handle refusals, timeouts, and malformed responses explicitly.
- Log prompts and outputs without PII; track cost and latency per call.
- Pin model IDs; check current model names and parameters in provider docs instead of memory.

## Improving the agent setup itself

- Change one thing at a time (a rule, a skill, a hook) and measure it on fixed tasks.
- Remove instructions that no longer change behavior; dead rules dilute live ones.
- Keep shared policy tool-neutral (Claude Code, Codex, Antigravity read the same `AGENTS.md` and skills); keep tool-specific permissions in each tool's own config.
