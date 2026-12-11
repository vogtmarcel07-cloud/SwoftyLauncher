# re-cloud-queue (writes: only Marcel's local rounds)

One line per round in `queue.tsv`, tab separated, appended only:

| column | meaning |
|---|---|
| runde | round id, e.g. S5m |
| runden_branch | branch with the KB state the cloud continues from, e.g. vmknolle/re-l2-s5m |
| runden_commit | its head commit (cloud refuses if the branch has moved) |
| hilfs_branch | branch with the result rows, e.g. vmknolle/re-work-s5m (no game files, no decompiles) |
| hilfs_commit | its head commit |
| rest_zeilen | number of function rows still to write |
| zurueckstufen | rows to demote, `addr:level` comma separated, or `-` |
| verify_owner | owner name the cloud writes verify rows under (its own range in verify_ranges.tsv) |
| notiz | free text or `-` |

The cloud picks rows in order that have no `done` line in status.tsv on
branch `vmknolle/re-cloud-status`. Before working it pushes a `claimed` line;
a rejected push means another session has it.
