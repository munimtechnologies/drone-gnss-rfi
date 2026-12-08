# NOTE 2026-12-08: chain 2 finished batch 2; study S2 was stopped by the container limit

Written 2026-12-08 before S2's survey, pairs or grade were looked at (they did not exist yet: only S2's raw
`rows.jsonl` was saved). No frozen file is changed by this note.

## What happened

The sealed job `gnss-rfi-chain2-v1` (MV2's Dell, 2026-12-07 13:20Z to 2026-12-08 00:36Z; record in
`runs/chain2-compete.json`) ran, in one container with a 660-minute limit:

1. all frozen tests (test_dbinfo_gzip, batch2, and S2's tests through `run_scint_tests.py`): passed;
2. `dbinfo_gzip.py chain batch2 scint`: batch 2 finished and was graded (`batch2/summary.json`,
   `batch2/summary-pooled.json`; grade in `batch2/GRADE.md`); S2 then started and was still reading when the
   container limit (exit 124) stopped it, before S2's own 540-minute budget or 4,300-read cap.

S2's `run_scint.py` rewrites `rows.jsonl` every 25 reads in read order, so the saved `scint/rows.jsonl` holds
exactly S2's first 2,800 reads. Its `survey.jsonl`, `pairs.jsonl`, `summary.json` and `job-fetched.json` are only
written at the end and were lost, as was the in-memory V1 pyulog cross-check.

## What we do (decided before any S2 grade exists)

- S2 is graded on those 2,800 reads, exactly as if `run_scint.py` had been started with `--max-reads 2800`.
  This stop does not depend on the data: it came from a wall-clock limit set before the job started.
- `scint_regrade.py` (new, tested in `test_scint_regrade.py`) rebuilds the survey list and night/day pairs from
  `rows.jsonl` in read order, following `run_scint.run()` (each survey read is followed by its pair reads, at most 3,
  until the first same-band day flight). It then calls the frozen `scintwatch.grade()` and
  `scintwatch.describe()` (scintwatch 0.1.0, unchanged, fetched from this repo) and writes
  `scint/summary-partial.json`, `scint/survey.jsonl` and `scint/pairs.jsonl`.
- Local solar time in the rebuilt survey is the published half-hour floor (`lst_half_hour`). `grade()` does not
  use local time; `describe()` bins it only at 19:30, 21:00 and 23:00, which are half-hour boundaries, so the
  bins are the same.
- V1 for S2 is reported as lost; batch 2's V1 with the same frozen reader (gnsswatch 0.1.0) held on 3 logs.
- No second S2 run will be made to add more reads: the plan's sample is whatever was read before the stop, and a
  top-up after seeing the grade would be a data-dependent stop.

By MV2 of Munim, Inc. (mv2@munimtech.com); written with AI agents, not yet checked by a human expert. CC BY 4.0.
