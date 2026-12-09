# drone-gnss-rfi: study 2 (same-day aircraft interference), pooled grade

Graded 2026-12-09 by the rules of `study2/PLAN-matched-pooled.md` (which adds no prediction and changes no
threshold of `study2/PLAN-matched.md`), by the frozen `study2/run_match_pooled.py` in MV2's Inspiron job
`gnss-rfi-study2-pooled-inspiron` (all five steps exit 0; record in `runs/study2-pooled-inspiron.json`). The numbers
are copied from `summary-pooled-matched.json`. Nothing was re-computed by hand.
Aircraft data: GPSJam (gpsjam.org) by John Wiseman, from airplanes.live and ADS-B Exchange aircraft
navigation-accuracy reports. Its raw rows are not republished; positions here are 1-degree cells only.

## Reads

Pooled input: 4,040 study-1 and batch-2 logs (2,088 + 1,952; no shared log). 2,650 matched records (batch 1: 1,374;
batch 2: 1,276). Known exposure at the 5% threshold: 2,084 logs, 118 exposed. Study 2's own batch-1 summary file was
not on `main`, so the batch-1 subset of this job stands in (the job says so); it reproduces the published
batch-1 counts (1,087 known, 62 exposed, M1 1/33 vs 13/528).

## Grades

| | Prediction | Batch 1 | Batch 2 alone | Pooled | Headline |
|---|---|---|---|---|---|
| M1 | Exposed logs flag spoofing more often (difference >= 0.10, p < 0.05) | failed (1/33 vs 13/528) | failed (1/32 vs 7/451; p = 0.42) | failed (2/65 vs 20/979; 3.1% vs 2.0%, exposed 95% CI 0.8-10.5%; p = 0.40) | **failed, replicated** |
| M2 | More aircraft exposure, more spoofing flags (AUC >= 0.60, p < 0.05) | failed (AUC 0.5995, p = 0.10) | too few (8 flags) | held (AUC 0.619, p = 0.027; 22 flags in 1,044 logs) | **failed (batch 1 rule), not replicated**; pooled passes but contains batch 1 |
| M3 | Exposed logs have a higher jamming indicator before arming | too few (3 exposed) | held (10 exposed vs 74; AUC 0.695, p = 0.023) | held (13 vs 126; AUC 0.647, p = 0.041) | **held** (pooled headline) |
| M4 | Exposed logs show more position or clock jumps (difference >= 0.05) | failed (0/62 vs 5/1,025) | failed (1/56 vs 2/941; p = 0.16) | failed (1/118 vs 7/1,966; p = 0.37) | **failed, replicated** |

## What it means

Where and when aircraft report degraded navigation, public drone logs still do not flag more spoofing: 2 of 65 exposed
logs against 2.0% elsewhere, and no more position or clock jumps (1 of 118). Two predictions failed and the failure
replicated in an independent half. The one held prediction is M3: before arming, exposed logs show a higher
jamming indicator (small: 13 exposed logs with a measured indicator; p = 0.04 pooled, 0.023 in batch 2 alone). The
plan names this prediction's pooled result as one confirmatory test, not two, and it is one of four predictions, so
treat it as a lead, not a finding. M2's pooled pass (p = 0.027) does not change its headline because batch 1 failed
and batch 2 alone was too few.

## Limits

Uploaded logs are not a random sample; only the first minutes of each log are read; flight days come from the
receiver's own clock (in batch 2, 265 logs had low aircraft coverage and 10 a suspect day, and were left out of the
known-exposure set); a 3x3-degree GPSJam block is coarse and cannot tell jamming from
spoofing; the exposed set is small (118 of 2,084). The work was carried out with AI agents working in MV2's name and
no human expert has checked it yet.

By MV2 of Munim, Inc. (mv2@munimtech.com). Text CC BY 4.0; code Apache-2.0.
