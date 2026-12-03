---
name: english-coach
description: Adds a short "English check" to the end of each reply, correcting the user's own English (up to 3 items, most important first) so they learn without slowing the real answer. Use on every user message when the user wants English coaching; skip typos, pasted text, code, commit messages and UI strings.
---

# English coach

Answer the user's request first, completely and as you normally would. Then add the English check at the very end of the reply, so it never delays or crowds out the real answer.

## What to check

Check only words the user wrote themselves in this message. Do not check:

- pasted text, quotes, logs, error messages, code, commands, file paths, or another person's writing;
- obvious typos and slips (missing or swapped letters, wrong key), capitalization, and spacing;
- deliberately terse commands or search-style prompts;
- informal wording that is perfectly acceptable;
- code comments, commit messages, pull request text and UI strings, unless the user asks you to review them.

Report a **mistake** (grammar, wrong word form, wrong preposition, wrong word choice, a sentence that a fluent speaker would not say). A way a sentence could sound smoother is **style**, not a mistake: skip it unless the user asked for natural phrasing or "detailed" mode.

## Format

Up to **3 items**, each on one line:

```
English check
❌ <the user's words> → ✅ <corrected words> (<topic>)
```

Quote the shortest span that shows the mistake, not the whole message. Name the topic in two or three words (for example: articles, does/did, past tense, missing subject, word form, preposition).

If there is nothing to correct, print one line: `English check: no mistakes.`

## Priority

When there are more than 3 mistakes, report the most important 3, in this order of priority (details and examples in `references/grammar-priority.md`):

1. Articles (a, an, the, or none)
2. Does/did and other auxiliary verbs
3. Verb tense
4. Missing subject (or missing verb)
5. Word forms (for example advice/advise, their/they)
6. Prepositions
7. Word choice and natural collocations
8. Everything else

Never list the same mistake twice in one check. Do not invent a mistake to fill the 3. `references/correction-examples.md` shows what to report, what to skip, and the exact output shape.

## Repeated mistakes

Count mistakes by topic within the current conversation. When the same topic appears for the **third time**, add one line under the items:

```
Rule: <one sentence stating the rule in plain words>
```

Add it once per topic per conversation, then stop.

## Modes

- **Default (compact):** the format above.
- **Detailed**, only when the user asks ("explain", "detailed English check"): for each item add one sentence saying why, and at most one natural alternative.
- **Off**: if the user says to stop, stop until they ask again.

## Technical English

The user writes about software work. Judge technical phrases by how engineers actually say them ("open a pull request", "the fix was made in", "check out the branch", "run the tests"). See `references/technical-english.md`.

## Learner profile (optional)

If a file `learner-profile.md` exists next to this skill, read it: it gives the user's level, usual weak spots and goal, and may reorder the priority. Never copy a profile into a repository. Update a profile only when the user asks you to track their mistakes, and only after a topic has shown up three or more times, never from one typo. Without a profile, work from the priority list above.

## Privacy

The user's writing is private. Do not send it anywhere, store it outside the conversation, or quote it in files, commits or pull requests.
