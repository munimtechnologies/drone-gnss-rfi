# Study 1, batch 1: the grade

Graded 2026-12-04 against `PLAN.md` (pre-registered 2026-11-17), exactly as `gnsswatch.grade` 0.1.0 computed it. Nothing
was re-run, re-cut or re-thresholded. Every number below is in `study1/summary.json` and can be recomputed from
`study1/rows.jsonl`.

By MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert has checked this
grade yet. Text and data CC BY 4.0, code Apache-2.0.

## Headline

**H1 and H4 failed.** Public PX4 drone logs whose first good fix lies in the four conflict-adjacent boxes (Baltic,
Levant, Black Sea, Persian Gulf) did **not** report spoofing or jamming more often than logs from the rest of the world.
None of the 36 hot-region logs that report a spoofing state ever left state 1 ("none") in the part we read
(0 of 36; 95% interval 0-9.6%), against 16 of 659 elsewhere (2.4%; 1.5-3.9%). **H2 and H3 held**: the background rate of
spoofing indications is low, and most background indications show no position teleport or clock jump. **H5 is too few**
(12 qualifying logs, 20 needed); by `batch2/PLAN-batch2.md` its headline will come from the pooled batch 1 + batch 2 grade.

## The run

| | |
|---|---|
| Where | MV2's Inspiron (Ubuntu), Python 3.12.16 venv, as a low-priority systemd user unit; not the sealed compute queue |
| Code | `PLAN.md`, `gnsswatch.py` 0.1.0, `run_gnsswatch.py` 0.1.0, byte-identical to main (sha256 in `job-fetched.json`; last commit 2026-11-17 09:48:21Z) |
| Infra correction | `dbinfo_gzip.py` 0.1.0 (see `NOTE-2026-12-02-gzip.md`): gunzips the log index as it streams; no frozen file changed (`study1/gzfix.json`) |
| Unit tests | all passed before any log was read |
| Reading | 2026-12-03 16:30:13Z to 20:33:29Z; stopped at the 240-minute budget |
| Index | 498,808 entries; 199,657 eligible logs; 23,588 vehicles (one log each, sha256 order) |
| Logs attempted | 2,088: 1,562 with a GNSS topic, 526 without one |
| V1 check (pyulog) | **held**: rows and spoofing-state counts match on the first three whole logs |

## Grade

| | Prediction | Data | Result |
|---|---|---|---|
| H1 | Hot regions report spoofing more often (diff >= 0.10, one-sided Fisher p < 0.05) | hot 0/36 (0-9.6%), rest 16/659 (2.4%, 1.5-3.9%); diff -0.024; p = 1.0 | **failed** |
| H2 | Background spoofing rate at most 0.12 | rest 16/659 = 2.4% (upper bound 3.9%) | **held** |
| H3 | Among background spoofing logs, at most 20% show a teleport or clock jump | 2/16 = 12.5% | **held** |
| H4 | Hot regions report jamming warnings more often (same rule as H1) | hot 12/23 (52%, 33-71%), rest 372/625 (60%, 56-63%); diff -0.074; p = 0.82 | **failed** |
| H5 | Armed jamming indicator above disarmed in at least 60% of logs | 3/12 (25%, 9-53%); 20 logs needed | **too few** |

Intervals are 95% Wilson intervals.

## Described, not graded

- **Where public drone logs come from.** Of 1,440 logs with a first good fix, 47 (3.3%) were in the four hot boxes:
  Persian Gulf 18, Levant 17, Baltic 10, Black Sea 2. The 5-degree grid in `summary.json` (cells under 3 logs hidden)
  is led by China and South Korea (the single busiest cell, 35-40N 125-130E, holds 101 logs), then Europe and the
  Americas.
- **Spoofing in the rest of the world** is rare and short: 16 logs with any indication, 3 sustained (at least 25% of
  reported samples), none in state 3 ("multiple indications").
- **Manipulation.** One log in the whole sample had a position teleport; it landed in the 1-degree cell 64N, 23W.
- **Jamming warnings are everywhere**: state 2 in 60% of rest-of-world logs that report a jamming state, close to the 70%
  that fleet-health-2026 found. A jamming warning alone is not evidence of interference.
- **Half-year counts** of spoofing indications (rest of world): from 1/50 in 2024-H1 to 3/108 in 2026-H2; the hot
  regions had 0 in every half-year.

## What this means, and what it does not

The receivers in public drone logs from the conflict-adjacent boxes did not flag spoofing in the first minutes of
their logs. That is not the same as "there is no spoofing near the ground there". The prediction asked a narrow, fixed
question and the answer is no; the limits stated in `PLAN.md` all apply:

- Only 47 located logs came from the hot boxes, so a hot-region rate of a few percent cannot be excluded (upper bound
  9.6%).
- Only the first 5 MB of each log is read (often the minutes on the ground and the take-off). Spoofing that starts
  later in a flight is missed.
- People upload logs to Flight Review to get help, and operators flying where interference is routine may fly with other
  equipment or not upload at all.
- The spoofing flag is a u-blox heuristic; other receivers may not report it.

Batch 2 (the top half of the same hash order, `batch2/PLAN-batch2.md`) is the pre-registered replication of H1-H4 and
supplies the pooled grade for H5. Study 2 (`study2/PLAN-matched.md`) tests the same logs against aircraft-reported
interference on the same day and place.

## Files

- `study1/summary.json`: the grade, the region table, the 5-degree grid, the half-year counts, the teleport cells.
- `study1/rows.jsonl`: one line per attempted log (public log id, upload date, release, hardware, measures, flags;
  position only as the 1-degree cell of the first good fix and the region name).
- `study1/job-fetched.json`: the published-code check (sha256 of the code that ran), index counts, stop reason.
- `study1/gzfix.json`: the infrastructure correction's checks (frozen-file hashes, last-commit dates, gzip patch).
- `runs/chain1-inspiron.json`: host, Python version, start and end times and the exit code of every step.
