# Study S1, geomagnetic storms: the grade

Graded 2026-12-04 against `storms/PLAN-storms.md` (pre-registered 2026-11-17), exactly as `stormwatch.grade` 0.1.0
computed it. Nothing was re-run, re-cut or re-thresholded. Every number below is in `storms/summary.json`.

By MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert has checked this
grade yet. Text and data CC BY 4.0, code Apache-2.0. Kp data: GFZ Helmholtz Centre for Geosciences (CC BY 4.0).

## Headline

**P1 failed: no storm effect on the receivers' estimated horizontal accuracy at the pre-registered thresholds.** In 36
pairs of a storm-time flight and a quiet-time flight of the same drone, eph was worse at storm time in 16 and better in
14 (6 ties; sign test p = 0.43; median storm/quiet ratio 1.00). The placebo was clean (P0). P2, P3 and P4 had too few
untied pairs to grade.

## The run

| | |
|---|---|
| Where | MV2's Inspiron (Ubuntu), Python 3.12.16 venv, right after study 1 in the same chain; not the sealed queue |
| Code | `storms/PLAN-storms.md`, `stormwatch.py` 0.1.0, `run_storms.py` 0.1.0 from main, with study 1's reader (`gnsswatch.py` 0.1.0, sha256 a6b00123...); checks in `storms/job-fetched.json` and `storms/gzfix.json` |
| Kp | GFZ `Kp_ap_since_1932.txt`, sha256 159db9fd..., last interval 2026-12-02T21 |
| Events | 12 storm events (Kp 8- or more) from 2023-03 to 2026-01, 9 placebos |
| Reading | 2026-12-03 20:33:40Z, 230.1 minutes, 2,300 partial log reads; real events and placebos both ran to completion |
| Pairs | 40 storm pairs, 78 placebo pairs |
| V1 check (pyulog) | **held** on the first three whole logs |

## Grade

| | Prediction | Data | Result |
|---|---|---|---|
| P1 (primary) | eph worse at storm time (more pairs worse, p < 0.05, median ratio >= 1.10) | 36 pairs: 16 worse, 14 better, 6 ties; p = 0.43; median ratio 1.00 | **failed** |
| P1b | the same within 3 h of the same UTC time of day | 27 pairs: 12 worse, 9 better, 6 ties; p = 0.33; ratio 1.00 | **failed** |
| P2 | fewer satellites used | 40 pairs: 13 worse, 10 better, 17 ties (23 untied, 30 needed) | **too few** |
| P3 | fixes lost more often | 1 discordant pair (10 needed) | **too few** |
| P4 | RTK fixed share lower | 11 pairs, 4 untied (10 needed) | **too few** |
| P0 | placebo shows no P1 effect | 75 pairs: 38 worse, 34 better, 3 ties; p = 0.36; ratio 1.001 | **clean** |

Headline rule (fixed in the plan): P1 failed, so "no effect at these thresholds".

## Described, not graded

| Event (max Kp) | Pairs with eph | Worse at storm time | Median storm/quiet eph |
|---|---|---|---|
| 2024-05-10 (9.0, the "Gannon" storm) | 2 | 0 | 0.93 |
| 2024-08-12 (8.0) | 9 | 5 | 1.03 |
| 2024-10-10 (8.67) | 8 | 4 | 0.93 |
| 2025-06-01 (7.67) | 1 | 0 | 0.65 |
| 2025-11-12 (8.67) | 3 | 0 | 1.00 |
| 2026-01-19 (8.67) | 13 | 7 | 1.00 |

- By the storm flight's own Kp: 8- or more, 16 pairs, 6 worse, ratio 1.00; below 8-, 20 pairs, 10 worse, ratio 1.00.
- By latitude: |lat| < 30, 16 pairs, ratio 1.00; 30-50, 17 pairs, ratio 1.00; 50 or more, 3 pairs (2 worse), ratio 1.79.
  Three pairs cannot carry a claim, but high latitude is where ground networks saw the largest errors in May 2024.
- The two 2023 storms gave no pairs: no vehicle had eligible uploads on both sides of their windows.

## What this means, and what it does not

At the level the receivers themselves report, flights during Kp 8- to 9 storms looked like the same drones' quiet-day
flights. That bounds the "drones were affected" claims at mid and low latitudes for the first minute or so of a flight,
judged by the receiver's own accuracy estimate. It does not show that no drone was affected:

- Only 2 pairs come from the May 2024 storm itself, and only 3 from latitudes of 50 degrees or more.
- eph is the receiver's estimate, not the true error, and only about the first minute of each log (2 MB) is read.
- Kp is a planetary index; the local ionosphere above a given drone may have been quiet during a high-Kp interval.
- RTK (P4), where ground studies saw the clearest damage, had too few pairs to test.

## Files

- `storms/summary.json`: the event table, the grade and the descriptions.
- `storms/rows.jsonl`: every log read (public log id, upload date, release, hardware, event, side, status, measures;
  start hour UTC and 1-degree cell only).
- `storms/pairs.jsonl`, `storms/placebo-pairs.jsonl`: the pairs.
- `storms/job-fetched.json`, `storms/gzfix.json`: published-code, Kp-file and infrastructure checks.
