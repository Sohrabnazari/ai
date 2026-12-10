---
name: remaining-work
description: Produce a current list of remaining work for this repository from GitHub (open PRs and issues), the roadmap registry and the H0 docs. Use when the user asks what is left, what is blocked, or what to do next.
---

# Remaining work

Build the list from the repository's current state, not from memory or an earlier summary.

## Collect

1. Open issues and PRs (REST only):
   ```bash
   gh api "repos/Sohrabnazari/ai/issues?state=open&per_page=100" --jq '.[] | select(.pull_request|not) | "#\(.number) \(.title)"'
   gh api "repos/Sohrabnazari/ai/pulls?state=open&per_page=100" --jq '.[] | "#\(.number) draft=\(.draft) \(.head.ref) | \(.title)"'
   ```
2. Roadmap states and blockers:
   ```bash
   python3 - <<'EOF'
   import json
   d = json.load(open("registry/platform-roadmap.json"))
   print("updated_at", d["updated_at"])
   for t in d["tracks"]:
       for i in t["items"]:
           if i["state"] not in ("merged", "complete"):
               print(i["state"], i["id"], "|", i["title"], "| deps", i.get("depends_on"))
   EOF
   ```
3. H0 gate details: `docs/h0-remaining-work.md` and issues #15, #16, #17.

## Classify every item

- **Needs the user**: a decision, a login, an approval to spend provider quota, or a host only they can provide.
- **Blocked by**: name the item it waits on (usually H0).
- **Buildable now**: no unmet dependency and no user input needed.
- **Done**: merged and verified. Say "completely done" only when code and evidence both exist; "contracts merged, pending live evidence" is not done.

Flag drift: an item whose registry state disagrees with merged PRs, or a doc whose date is older than the last related merge.

## Output

Lead with what needs the user, then buildable work, then blocked work. One line per item with its id, the next action, and the link to the PR or issue.
