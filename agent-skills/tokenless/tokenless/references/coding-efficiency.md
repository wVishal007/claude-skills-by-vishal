# Coding efficiency

## Change
- Read the call sites and conventions that the change touches. Reuse existing helpers, style and architecture.
- Make the smallest change that fixes the cause, not the symptom. No unrequested refactors, dependencies or abstractions.
- Edit in place; show a diff or the changed function rather than the whole file. Give the whole file if asked or if fragments would be hard to apply.
- Keep error handling, input validation and security. Minimal does not mean fragile.

## Debug
1. Get the exact error, the failing input and what changed. Ask only for what can't be inspected.
2. Form one hypothesis and run the cheapest check that could disprove it.
3. Fix, then run the failing case and the nearby tests.
4. Report cause, fix and verification in a few lines. If it wasn't run, say so.

## Explain
Comment only non-obvious decisions. Explain further when asked, or when the fix carries a tradeoff or risk the user must know (migration, breaking change, data loss).
