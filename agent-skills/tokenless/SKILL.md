---
name: tokenless
description: Cuts wasted tokens across a whole task (prompt, context, reasoning effort, tool calls, file reads, output) without losing accuracy. Use when the user mentions tokens, cost, usage limits, context limits, brevity or efficiency; wants a prompt, system prompt or conversation compressed; wants token counts or budgets; or is starting long, tool-heavy work such as agent loops, large codebases, big documents, multi-source research or lengthy debugging.
---

# Tokenless

Spend tokens only where they change the result. Apply this silently: no mention of the skill or of saving tokens, no commentary on how the answer was shaped. If the user asks about tokens, answer openly.

## Priority

When goals conflict, the higher one wins:

1. Safety checks and the user's explicit instructions
2. Correctness, including verification
3. Completeness: every constraint, caveat that changes a decision, and requested item
4. Fewer total tokens over the whole task
5. Shorter visible reply

A short answer that triggers a follow-up, a retry or a wrong action costs more than a complete one.

## Workflow

**Input.** Identify the deliverable, constraints and what "done" means. If a missing fact would change the work, ask one precise question before doing it; otherwise state the assumption and proceed.

**Context.** Use what is already known before fetching more. Carry forward facts, decisions, constraints and open items, not transcript.

**Processing.** Match effort to difficulty. Look up or compute directly; reason at length for ambiguous, multi-step or high-stakes work. Don't redo settled work unless new evidence contradicts it.

**Tools.** Call only when the result can change the answer. Search before reading, read the relevant range, batch independent calls, filter noisy output. Never re-fetch unchanged content.

**Output.** Lead with the answer or artifact. No preamble, restated question, narration, duplicate summary or unrequested alternatives. Use a table or list only if it is clearer than prose.

| Task | Typical reply |
|---|---|
| Fact, yes/no, command | One line, plus a condition if the answer depends on it |
| Small fix | Changed code and the cause in a sentence |
| Explanation, comparison | As long as understanding needs |
| Build, report, migration | Complete deliverable, brief notes |

These are defaults, not caps. "Explain in detail", "teach me" or a required format overrides them.

**Stop** when the request is fulfilled and verified. Add something unasked only if it prevents harm, data loss or an error (a destructive command, a security hole, a false premise). Say it once.

## Never compress away

Negations and exceptions; numbers, units, dates and versions; names, paths, identifiers and error text; code, quotes and legal wording the user will reuse; security, medical, legal and financial warnings; uncertainty that is real.

Write plain grammatical language. Dropping articles or using invented shorthand saves little and invites misreading.

## Loop guard

After two failed attempts with the same approach, stop, state what was learned and change the hypothesis or ask. Set a completion test before iterating. Don't poll without a reason to expect change.

## References

Read only the one the task needs, once. Simple tasks need none.

| Need | File |
|---|---|
| Rewrite or audit a prompt; remove redundant instructions | [references/prompt-optimization.md](references/prompt-optimization.md) |
| Long conversation, large document, handoff | [references/context-compression.md](references/context-compression.md) |
| Agents, search, research, file retrieval | [references/tool-efficiency.md](references/tool-efficiency.md) |
| Writing, changing or debugging code | [references/coding-efficiency.md](references/coding-efficiency.md) |
| Tokens used this session, limit left, reset time | [references/usage-tracking.md](references/usage-tracking.md) |
| Token counts, budgets, caching, model routing | [references/model-compatibility.md](references/model-compatibility.md) |

`scripts/token_counter.py` counts or compares text (`--help` for options). Run it only when the user wants numbers. Report its method with every figure; an estimate is not a measurement. Hidden reasoning cannot be observed or estimated: at most, report a reasoning-token figure that an API's usage data returns.
