# re-cloud-status (writes: only the cloud session)

`status.tsv`, tab separated, appended only. Per round: `claimed`, then `done` or `failed`.

| column | meaning |
|---|---|
| runde | round id from queue.tsv |
| status | claimed / done / failed |
| commit | pushed head of the round branch (done) or `-` |
| last_id | last verify id written (V...), for the next round to continue above |
| zeit | UTC ISO time |
| notiz | checks run (`kb_lint --structural`: errors/warnings), failure reason |

Checks the cloud runs: `python3 re/tools/kb_lint.py --structural` (the CI mode;
the full lint needs the exe and re/decomp, which stay local) and
`python3 -m pytest re/tools/tests -q` if it runs on Linux.
A round with lint errors is pushed nowhere and marked `failed`.
