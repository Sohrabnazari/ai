---
name: supervised-code-review
description: Independently review a branch diff without modifying source files. Use when asked to review a branch, pull request or diff, or before opening a PR on a non-trivial change.
---
# Supervised code review
Review the complete diff against its intended base. Prioritize correctness, data integrity, authorization, security, compatibility, accessibility, localization/RTL, performance, and test quality.
For every finding include severity, file/line, impact, reproduction or reasoning, and a recommended fix. Do not report preferences as defects. Do not edit files. Finish with APPROVED, APPROVED_WITH_WARNINGS, or REJECTED, and list unverified assumptions.
