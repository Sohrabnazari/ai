# Evidence contract

The verifier writes `tickets/<id>.evidence.json` from command exit codes.

`done` requires that file, exit codes of 0, and an advisor pass that has seen the file. A Stop hook may remind the session to review. It does not mark the ticket done.
