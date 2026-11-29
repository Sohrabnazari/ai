# Board

One row per ticket. The builder does not set `done`.

| Status | Kanban | Weight |
| --- | --- | --- |
| backlog, todo | To do | 0 |
| explore, plan | In progress | 0.25 |
| implement, test, blocked | In progress | 0.5 |
| review, document, pr | In review | 0.9 |
| done | Done | 1 |

`blocked` keeps the weight it had. Progress is `sum(size × weight) / sum(size)`. Category progress uses the same formula on the rows of that category. An agent saying it is part way done does not change the weight.

A ticket reaches `done` only when `tickets/<id>.evidence.json` exists, the required commands exited 0, and the advisor has seen the file.

| ID | Title | Status | Category | Size | Priority | Branch | Owner files | Blocked by |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | |
