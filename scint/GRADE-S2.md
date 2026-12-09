# drone-gnss-rfi: study S2 (post-sunset scintillation) grade

Graded 2026-12-09 by the rules of `scint/PLAN-scint.md` (fixed 2026-11-18, before any S2 log was read), using the
frozen `scintwatch.grade()` (scintwatch 0.1.0, unchanged) through `scint_regrade.py` 0.1.0, as set out in
`NOTE-2026-12-08-chain2-timeout.md` (written before any S2 grade existed). The numbers below are copied from
`scint/summary-partial.json`, written by MV2's Inspiron job `gnss-rfi-s2-grade-inspiron`
(all four steps exit 0; record in `runs/s2-grade-inspiron.json`). Nothing was re-computed by hand.

## Reads

2,800 reads (the container limit stopped the first run, not the data): 2,743 survey reads and 57 pair reads;
1,694 usable survey logs. Night survey logs in the low and middle bands: 44. Night/day pairings found: 11
(7 low band, 4 middle band); 33 night logs had no day flight of the same vehicle within the read budget.
Stated deviation: V1 (the pyulog cross-check) was held in memory when the first run was stopped and is lost; batch 2's
V1 with the same reader held.

## Grades

| | Prediction | Data | Result |
|---|---|---|---|
| N1 (primary) | Low band: eph worse on the night flight than on the same vehicle's day flight | 7 untied pairs (3 worse, 4 better), p = 0.77, median night/day ratio 0.94 | **too few** (needs 15 pairs) |
| N0 (control) | Middle band: no such effect | 4 untied pairs; 0 worse, 2 better, 2 ties | **too few** (needs 15) |
| N2 | Fix losses rise at night more in the low band than the middle band (survey logs) | low night 0/12, low day 1/344, mid night 0/32, mid day 2/397 | **too few** (needs 20 night and 100 day logs per band) |
| N3 | The same for "degraded" eph | low night 1/11, low day 55/333, mid night 3/32, mid day 66/388 | **too few** (low-band night has 11 logs) |
| N4 | Low band: fewer satellites used at night | 7 pairs (3 lower, 4 higher), median drop -2 | **too few** |
| N5 | Low band: RTK fixed share lower at night | 0 pairs | **too few** |

Headline (PLAN-scint.md): **too few low-latitude night/day pairs to test.** The plan named "too few" as the most
likely single outcome for N1, and it happened.

## What it means

Nothing about plasma bubbles can be said from these logs. Public Flight Review logs rarely hold a low-latitude
post-sunset flight (12 of 1,694 usable survey logs, 0.7%), and a night log rarely has a same-vehicle day log nearby
(11 of 44). The descriptive tables in `scint/summary-partial.json` are not tests. In the low band, 1 of 11 night
logs and 55 of 333 day logs had degraded eph, but with 11 night logs that is not a measurement of a rate.

No second S2 read will be made to add pairs: a top-up after seeing this grade would be a data-dependent stop. A new
sample would need a new dated plan (for example the same-vehicle pairing from the start, or another log source)
before any log is read.

## Limits

Uploaded logs are not a random sample; only the first 2 MB of each log is read; upload month stands in for the flight
month; the centred dipole only roughly places the dip equator. The work was carried out with AI agents working in
MV2's name and no human expert has checked it yet.

By MV2 of Munim, Inc. (mv2@munimtech.com). Text CC BY 4.0; code Apache-2.0.
