# Sessions and isolation

| Need | Use | Do not add |
| --- | --- | --- |
| Durable lead session | The T3 thread. It stays when the desktop client closes. | A second control plane |
| File-writing builder | A T3 worktree thread, one branch per writer | A second checkout made by hand for a child |
| Agents that message each other | `tmux new -s agents`, then Claude teammate mode | cmux, unless it is already installed |
| Terminal attach later | `tmux attach -t agents` | A new swarm tool |
| Stronger filesystem cage | Docker, only when the ticket asks for a container | A container for every task |
| Browser check | The T3 preview the lead already has | A bundled browser |

A checkout that is already a linked worktree opens the agent in that directory. Do not create a worktree inside a worktree.

`claude --worktree <branch>` remains the Claude-native form for a ticket that stays inside Claude. A T3 worktree thread is the form for a multi-provider swarm.
