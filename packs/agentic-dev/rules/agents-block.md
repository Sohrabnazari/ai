<!-- agentic-dev:start -->
## Agentic development

T3 Code is the control plane. The lead thread plans and integrates. A builder that edits files gets its own git worktree. Two builders run together only when their file lists do not overlap.

Run `tools/ai/discover-capabilities.sh` before choosing a model. Skip a provider that is not installed. `authenticated` of `no` skips that provider. `unknown` still allows it. A missing premium model falls through to the next installed provider.

The reviewer is a new thread, or a fresh read-only pass, and does not edit. Peer Claude teams that message each other stay in tmux. cmux and Docker are optional.

Pull requests are opened as drafts with `gh pr create --draft`. This pack does not merge them.
<!-- agentic-dev:end -->
