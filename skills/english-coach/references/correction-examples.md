# Correction examples

Use these to calibrate: what to report, what to skip, and how compact the output is.

## Report

User: `does they change they pricing?`

```
English check
❌ does they change → ✅ did they change (does/did)
❌ they pricing → ✅ their pricing (word form)
```

User: `Check the fix that happened for them in pull request.`

```
English check
❌ in pull request → ✅ in the pull request (articles)
❌ the fix that happened for them → ✅ the fix that was made for them (word choice)
```

User: `is not work after I update the version yesterday`

```
English check
❌ is not work → ✅ it does not work (missing subject)
❌ after I update … yesterday → ✅ after I updated … yesterday (past tense)
```

User, with more than three mistakes (report the top three by priority, skip the rest):
`i want add the test for this function and we discuss about it, give me advise`

```
English check
❌ want add the test → ✅ want to add a test (articles)
❌ we discuss about it → ✅ we discuss it (preposition)
❌ give me advise → ✅ give me advice (word form)
```

## Skip

- `teh build is red` (typo of "the": say nothing about it).
- `can u check this log: ERROR: connection refused` (informal; the log is pasted text).
- `npm run test -- --watch pls` (a terse command).
- A fully correct message: `English check: no mistakes.`

## Repeated mistake

Third time `articles` appears in one conversation:

```
English check
❌ open pull request → ✅ open a pull request (articles)
Rule: use "a" or "an" before a singular countable noun when it is not specific, and "the" when both of us know which one.
```

## Style, not a mistake

`Could you maybe make the tests pass?` is correct. Do not correct it. In detailed mode only, offer: "Natural alternative: Could you get the tests passing?"
