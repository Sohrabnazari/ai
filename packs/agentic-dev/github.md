# GitHub

The GitHub CLI is used when `discover-capabilities.sh` reports `gh` installed and `authenticated` of `yes`.

| Action | Command | Who runs it |
| --- | --- | --- |
| Open a draft pull request | `gh pr create --draft` | The lead, when the ticket says to publish |
| Read checks | `gh pr checks` | The lead or the reviewer |
| Read an issue | `gh issue view` | The explorer |
| Merge | none | A person. This pack never merges |

When `gh` is missing or not authenticated, write the pull-request title and body on the ticket and stop. Do not invent a token and do not ask the agent to log in with a pasted credential.

Branches for this pack stay open until a person reviews them. One installable change uses one branch. Do not open an empty branch per roadmap phase.
