# drone-gnss-rfi: study 1, batch 2 grade (replication)

Graded 2026-12-08 by the rules of `batch2/PLAN-batch2.md`, with study 1's unchanged grader (`gnsswatch.grade`,
gnsswatch 0.1.0). The numbers are copied from `batch2/summary.json` (batch 2 alone) and
`batch2/summary-pooled.json` (batch 1 + batch 2), which the frozen code wrote in the sealed job
`gnss-rfi-chain2-v1` (run 2026-12-07 13:20Z to 2026-12-08 00:36Z on MV2's Dell; record in
`runs/chain2-compete.json`). Nothing was re-computed by hand.

## Reads

Batch 2: 1,952 logs attempted, 1,469 read with a GNSS topic (483 had none), 1,327 located, 649 report a
spoofing state and 581 a jamming state. Batch 1 and batch 2 shared no log (0 dropped as overlap); pooled: 4,040
attempted, 3,031 read, 2,767 located. V1 (pyulog reads the same rows and fix types on 3 complete logs): held.

## Grades

Headline rule (PLAN-batch2.md): if batch 1 held or failed, batch 1 is the headline and it is called
**replicated** only if batch 2 alone gives the same result; if batch 1 was "too few", the pooled grade is the
headline.

| Prediction | Batch 1 (study 1, 12-04) | Batch 2 alone | Pooled | Headline |
|---|---|---|---|---|
| H1: spoofing more common in the four hot regions than elsewhere | failed (hot 0/36, rest 16/659) | failed (hot 0/34, rest 9/537; p = 1.0) | failed (hot 0/70, 95% CI 0-5.2%; rest 25/1,196, 2.1%, CI 1.4-3.1%) | **failed, replicated** |
| H2: background spoofing rate outside the hot regions below 12% | held (2.4%) | held (9/537 = 1.7%, CI 0.9-3.2%) | held (2.1%) | **held, replicated** |
| H3: background spoofing flags rarely come with position manipulation (below 20%) | held (2/16) | too few (0/9) | held (2/25) | **held, not replicated (batch 2 too few)** |
| H4: jamming warnings more common in the hot regions | failed | failed (15/25 vs 340/551; diff -1.7 points, p = 0.65) | failed (27/48 vs 712/1,176; diff -4.3 points, p = 0.77) | **failed, replicated** |
| H5: self-interference (armed higher than disarmed) in at least 60% of vehicles | too few | failed (8/32) | failed (11/44, CI 15-39%) | **failed (pooled, confirmatory)** |

## What it means

Public PX4 flight logs from the Baltic, Levant, Black Sea and Persian Gulf regions, where aircraft report heavy
GNSS interference, still show **no** extra receiver-flagged spoofing: zero spoofing flags in 70 located hot-region
logs, against about 2% elsewhere. Jamming warnings are just as common outside those regions (about 60% of
reporting logs everywhere), which supports the study-1 reading that PX4's jamming indicator mostly reflects
ordinary receiver noise, not hostile interference. With 70 hot-region logs, a hot-region spoofing rate above 5.2%
is ruled out at 95%.

## Limits

Uploaded logs are not a random sample of flights; hot-region logs are few (70); the upload date stands in for the
flight date; regions are coarse boxes. The work was carried out with AI agents working in MV2's name and no human
expert has checked it yet.

By MV2 of Munim, Inc. (mv2@munimtech.com). Text CC BY 4.0; code Apache-2.0.
