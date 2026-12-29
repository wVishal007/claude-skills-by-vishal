# Context compression

## State record
Summarize only when history or material is large enough to repay the effort. Use the headings that apply:

```
Goal:
Constraints:      (verbatim where wording matters)
Decisions:        (with the deciding reason)
Current state:    (files, versions, last verified result)
Failed attempts:  (approach -> why, so it isn't retried)
Open:             (questions, next step)
Sources:          (where the full detail can be re-read)
```

## Rules
- Exact: numbers, identifiers, paths, errors, API signatures, user wording of requirements.
- Label inference and unverified claims as such. A summary must not turn "probably" into fact.
- The latest decision replaces older ones; keep the old one only if it explains a constraint.
- Drop pleasantries, superseded drafts, raw logs already diagnosed, and tool output whose facts are recorded.
- Keep pointers (file and line, URL, message) so detail can be recovered.
- Don't summarize a summary repeatedly; rebuild from sources when accuracy matters.

## Large documents
Locate by headings or search, read the relevant sections plus definitions and exceptions they depend on. For "all", "every" or "is there any" questions, cover the whole document; sampling gives false negatives. Say what was not read if it could matter.

## Handoffs and subagents
Send goal, constraints, relevant paths, done criteria and return format. Omit the history. Ask for conclusions with evidence, not a narration.

## Check
Could a fresh model continue correctly from the record alone? If not, add the missing fact.

A summary only saves tokens if it replaces the history (new chat, compaction, fresh API call). Writing one inside an unchanged conversation adds tokens.
