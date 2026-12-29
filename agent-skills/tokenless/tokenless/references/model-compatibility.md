# Models, measurement, budgets, caching

Provider behaviour, prices and limits change. Check current official docs before quoting any specific.

## Portability
The workflow is model-neutral. Don't assume equal tokenizers, context windows, tool support, reasoning controls or caching. On platforms without skills, paste the body of SKILL.md into custom or system instructions and drop the reference links.

## Measuring
| Want | Use |
|---|---|
| Actual usage of a call | `usage` object in the API response |
| Claude input before sending | `POST /v1/messages/count_tokens` with the same model, system, tools and messages |
| OpenAI raw text | `tiktoken` with the model's encoding (excludes message and tool overhead) |
| Anything else | Provider tokenizer, else a labelled estimate |

Field meanings differ. Anthropic `input_tokens` excludes `cache_creation_input_tokens` and `cache_read_input_tokens`; add all three for total input. OpenAI `input_tokens` / `prompt_tokens` includes cached tokens, reported as a detail. Reasoning or thinking tokens count only as the API reports them.

A savings claim needs the same task, model and settings, with and without the change, total input plus output over all turns (including retries and this skill's own text), and a check that answers are equally correct. Chat apps usually expose no exact usage; say so.

## Budgeting
- Input: fixed (system, tools) + history + retrieved material + the request. Trim the largest variable part first.
- Output: reserve room for the full deliverable. A hard `max_tokens` cap truncates; it does not make a model concise. Where reasoning shares the output limit, leave room for it.
- If the work can't fit, split it into stages or say what is omitted. Never truncate silently.

## Model and effort routing
Recommend only when asked or when the mismatch is large; don't claim to have switched models.

| Work | Tier |
|---|---|
| Extraction, classification, formatting, simple rewrite | Small/fast |
| Everyday coding, analysis, writing | Mid |
| Hard debugging, architecture, long autonomous or high-stakes work | Most capable, more reasoning effort |

Compare cost per correct result, not per token. Escalate on failed verification. Switching models mid-task can lose cache and context.

## Prompt caching
- Caches match an exact prefix: stable content first (tools, system, documents), changing content (timestamps, user input) last.
- Append rather than rewrite history; an early edit invalidates what follows.
- Anthropic uses `cache_control` breakpoints; OpenAI caches automatically on supported models, with explicit controls on some.
- Minimum length, lifetime and write/read prices vary. Caching lowers cost and latency, not context-window use.
