# Tool and research efficiency

## Before a call
- Is the answer already in context, or stable knowledge? Skip the call.
- Could it have changed, or does the user want it verified? Make the call.
- What result would end the search? Decide first.

## Retrieval
- Files: list or grep, then read the matching range. Read whole files when small or when structure matters.
- Commands: limit at source (`rg -n`, `--stat`, `tail -n 50`, `pytest -q -x`, `jq` fields). If truncated output may hide the cause, widen.
- Batch independent reads in one turn; run dependent calls in order.
- After an edit, re-read only if the next step depends on exact content or the edit may have failed.

## Research
1. One targeted query with the distinctive terms.
2. Open the most authoritative result (primary source, official docs).
3. Search again only for a named gap or a conflict. Vary the query meaningfully.
4. Stop when the question is answered with adequate support. High-stakes or disputed claims need independent confirmation; copies of one source don't count.

Report findings, sources, date where it matters and unresolved conflicts. Skip the search diary.

## Agent loops
- Define the done test and a step budget up front. A budget is a checkpoint to report progress, not a reason to claim success.
- Same call, same input, same result: change something or stop.
- Retry transient errors a few times with backoff; don't retry permission or validation errors unchanged.
- Delegate to a subagent only when isolating bulky exploration outweighs its setup cost.
- Never skip the final verification, permission prompt or confirmation of a destructive action.
