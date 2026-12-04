# Study 2, batch 1: grade (same-day match of drone logs to aircraft interference)

Graded 2026-12-04 by AI agents working in MV2's name (MV2 of Munim, Inc.). No human expert has checked this yet. Text CC BY 4.0.

Plan: [PLAN-matched.md](PLAN-matched.md), frozen before the job ran. The job checked its own copies of
`PLAN-matched.md`, `gpsjam_match.py` and `run_match.py` against this repository's main branch before reading
any data (`published_check.ok = true`, sha256 values in `batch1/job-fetched.json`).

## What ran

- Job `gnss-match-study2-v1` (compete queue, sealed `python:3.12` container, 1 CPU), started 2026-12-04 15:08Z, finished 16:25Z, all steps exit 0, 18/18 unit tests passed.
- Input: `study1/rows.jsonl` from main (sha256 `8160b47a...79338f7`, 2,088 rows).
- Aircraft data: 733 GPSJam daily files (gpsjam.org, John Wiseman, from airplanes.live and ADS-B Exchange), fetched one second apart, 72.5 minutes. Only per-log block sums are published here; GPSJam's own rows are not copied.
- Code versions: `run_match.py` 0.1.0, `gpsjam_match.py` 0.1.0. Grader output: `batch1/summary-matched.json`.

## Sample

| Step | Logs |
|---|---|
| Logs with a GNSS topic (study 1) | 1,562 |
| With a first good fix (located) | 1,440 |
| With a usable receiver date (dated) | 1,374 (741 distinct days) |
| Exposure known (block had >= 30 aircraft reports on that day) | 1,087 |
| Excluded: low aircraft coverage / suspect GPSJam day / no GPSJam file | 274 / 10 / 3 |
| Exposed (exposure >= 0.05) | 62 |

## Grade (thresholds frozen in PLAN-matched.md)

| | Prediction | Data | Result |
|---|---|---|---|
| M1 | Exposed drones report spoofing more often (difference >= 0.10, one-sided Fisher p < 0.05) | exposed 1/33 (3.0%, 95% CI 0.5-15.3%), unexposed 13/528 (2.5%, CI 1.4-4.2%); difference 0.006, p = 0.58 | **failed** |
| M2 | Higher aircraft exposure, more drone spoofing flags (AUC >= 0.60, Mann-Whitney p < 0.05) | 14 spoof-flag logs vs 547 others; AUC 0.5995, p = 0.10 | **failed** |
| M3 | Exposed drones show a higher jamming indicator before arming (>= 10 exposed, >= 30 unexposed needed) | 3 exposed, 52 unexposed | **too few** |
| M4 | Exposed drones more often show position teleports or receiver-clock jumps (difference >= 0.05, Fisher p < 0.05) | exposed 0/62 (CI 0-5.8%), unexposed 5/1,025 (0.5%); p = 1.0 | **failed** |

M2's AUC (0.5995) sits just under the 0.60 bar, and its p-value (0.10) also misses. It is graded failed, as the plan requires; we do not read it as a weak positive.

## Described (not graded, as the plan asks)

Counts by the aircraft exposure of the drone's 3x3-degree block on its flight day:

| Exposure | Logs | Report spoofing state | Any spoofing flag | Sustained | Report jamming state | Jamming warning | Teleport/clock jump | Disarmed jamming median |
|---|---|---|---|---|---|---|---|---|
| 0-1% | 984 | 506 | 13 | 1 | 464 | 266 | 4 | 6 |
| 1-2% | 16 | 8 | 0 | 0 | 6 | 3 | 1 | - |
| 2-5% | 25 | 14 | 0 | 0 | 14 | 8 | 0 | 44 |
| 5-10% | 20 | 11 | 0 | 0 | 7 | 5 | 0 | 12.5 |
| 10%+ | 42 | 22 | 1 | 1 | 16 | 11 | 0 | 11 |

- M1 at other thresholds: exposure >= 0.02: 1/47 vs 13/514 (p = 0.71); >= 0.10: 1/22 vs 13/539 (difference 0.021, p = 0.43). Both fail the same bar.
- Jamming warnings (exploratory, not a prediction): exposed 16 of 23 logs that report a jamming state (70%) vs 277 of 484 unexposed (57%). Jamming state 2 is common everywhere (study 1), so this is not evidence of interference on its own; M3, which was meant to separate it from the drone's own electronics, had too few logs.
- Where the exposed logs are: 35 one-degree cells (full list in `batch1/summary-matched.json`). By cell coordinates, about 23 of the 62 exposed logs lie in Turkey and about 22 in western Russia; 7 in the study-1 Levant box, 4 in the Baltic box, 1 in the Gulf box, and 5 elsewhere. Most exposed logs therefore fall OUTSIDE study 1's four hot boxes, so this test is not a re-run of study 1's H1 with other labels.
- The single exposed log with a spoofing flag (sustained) is in cell 54N 36E on a day with >= 10% aircraft exposure. One log is an anecdote, not a rate.

## What it means

Matched by day and place to what aircraft report, public PX4 drone logs show no excess of spoofing flags, teleports or clock jumps where aircraft see interference. Study 1 found the same with fixed regional boxes (H1 and H4 failed). The two tests use different definitions of "exposed" and largely different logs, and both come out null. With 33 exposed logs that report a spoofing state, an exposed spoofing rate of up to about 15% cannot be excluded. The pre-registered replication (batch 2, same rules) is pending; a pooled grade will follow in a dated note.

## Limits

- Uploaded logs are not a random sample of flights; only the first 5 MB of each log was read.
- GPSJam measures aircraft at cruise altitude and cannot tell jamming from spoofing; a 3x3-degree block is coarse.
- The receiver's date can itself be wrong under spoofing; logs with no usable date are excluded.
- The work was carried out with AI agents working in MV2's name; no human expert has checked it yet.

## Files

- `batch1/summary-matched.json`: grade and description, as written by the job.
- `batch1/matched.jsonl`: one line per dated log (1-degree cell only, per-log exposure sums, study-1 flags).
- `batch1/job-fetched.json`: versions, sha256 checks, fetch counts.
