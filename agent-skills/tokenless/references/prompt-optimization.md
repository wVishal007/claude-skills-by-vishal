# Prompt optimization

## Method
1. List every requirement in the original: goal, inputs, constraints, output format, edge cases, tone.
2. Delete what changes no behaviour: greetings, pleading, "be accurate", capability reminders, repeats.
3. Merge overlapping rules; state each once, where it applies.
4. Keep reasons that help the model judge edge cases, and examples that define a format.
5. Check the rewrite against the list from step 1. Restore anything missing.

Deliver the rewritten prompt. Add a note only for a removed or ambiguous item the user must decide on.

## Redundancy and conflict audit
- Same rule in different words: keep the most precise.
- General rule plus specific case it already covers: drop the case unless models get it wrong.
- Conflicts ("be brief" and "explain everything"): don't silently pick one. State the scope of each or ask.
- Instructions about content that is absent: remove.

## Examples

**Support reply**
Before: "Hello! I would really appreciate it if you could please help me write a reply to a customer. The customer is upset because their order arrived late. Please make sure the reply is polite and professional. It should not be too long. Please apologize, and also offer them a 10% discount code, SORRY10. Please don't promise a refund."
After: "Write a short, professional reply to a customer upset about a late order. Apologize, offer 10% off with code SORRY10, don't promise a refund."
Kept: situation, tone, length, discount, code, prohibition.

**Code review**
Before: "You are an expert developer. Carefully review this code. Look for bugs. Also check for errors. Make sure to think about security, especially SQL injection. Don't comment on style because we have a linter. Be thorough but don't be verbose."
After: "Review for bugs and security (especially SQL injection). Skip style; a linter covers it. Report each finding with location, impact and fix."
Kept: scope, priority, exclusion and its reason. Added: a finding format, which replaces "thorough but not verbose".

**Where not to cut**
"Migrate the users table. Don't drop columns. Run on staging first. Back up before any write." Every sentence is a constraint. Leave it.

## Reusable prompts
Put stable material (role, rules, schema, examples) first and variable input last, so prefix caching can apply. Compressing a cached prefix changes it and forces a new cache write; do it when reuse will repay that.
