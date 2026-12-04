# drone-gnss-rfi

Do civilian drones near the ground see the GNSS spoofing and jamming that airliners report over the Baltic, the eastern
Mediterranean, the Black Sea and the Persian Gulf? Did the great geomagnetic storms of 2023-2026 degrade their
navigation? And do the plasma bubbles that form after sunset near the magnetic equator do the same?

Interference maps today come from airliners at cruise altitude (ADS-B) and from a few fixed ground monitors, and storm
and scintillation impacts on GNSS were measured at ground stations. This project measures them from the drones' own GNSS
receivers instead, using the spoofing and jamming states, jamming indicator, fix type, estimated accuracy, positions and
receiver clock recorded in public PX4 flight logs on [PX4 Flight Review](https://review.px4.io).

By MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name. Code Apache-2.0; text and data CC BY 4.0.

## Results so far

| Study | Graded | Result |
|---|---|---|
| Study 1, batch 1 | 2026-12-04 | **H1 and H4 failed**: public drone logs from the four conflict-adjacent boxes reported spoofing in 0 of 36 logs (95% interval 0-9.6%) against 16 of 659 elsewhere (2.4%), and jamming warnings no more often (52% vs 60%). **H2 and H3 held** (low background rate; 2 of 16 background indications show a teleport or clock jump). **H5 too few** (pooled grade will decide). [`study1/GRADE.md`](study1/GRADE.md) |
| S1, storms | 2026-12-04 | **P1 failed**: in 36 same-drone storm/quiet pairs over 12 storms (Kp 8- to 9), the receivers' estimated horizontal accuracy was worse at storm time in 16 and better in 14 (median ratio 1.00); placebo clean; P2-P4 too few. [`storms/GRADE.md`](storms/GRADE.md) |
| Batch 2, study 2, S2 | waiting | pre-registered, not yet run |

Both ran on 2026-12-03 on MV2's own Inspiron computer with the published code unchanged (see
[`NOTE-2026-12-02-gzip.md`](NOTE-2026-12-02-gzip.md) for the one infrastructure correction). Every miss is published.

## Study 1 (pre-registered 2026-11-17)

- [`PLAN.md`](PLAN.md): the question, the sample rule, the measures, five predictions with their thresholds, and the limits,
  all fixed before any log was read.
- `gnsswatch.py`: a small ULog reader (Python standard library only) that decodes just the GNSS and vehicle-status topics and
  works on the first few MB of a log; the per-log measures (spoofing and jamming states, jamming indicator split by arming,
  position "teleports", receiver-clock jumps, the 1-degree cell of the first good fix); the sample rule; the grading.
- `run_gnsswatch.py`: the job. It checks that the plan and code here match the copies it runs before reading any log.
- `test_gnsswatch.py`: unit tests on synthetic logs (`python -m unittest -v test_gnsswatch`).
- [`NOTE-2026-11-17-dates.md`](NOTE-2026-11-17-dates.md): Flight Review's log date is the upload date, not the flight
  date (does not affect H1-H5).
- [`NOTE-2026-12-02-gzip.md`](NOTE-2026-12-02-gzip.md), `dbinfo_gzip.py`, `test_dbinfo_gzip.py`: the log index is served
  gzipped without a Content-Encoding header; this wrapper gunzips it and runs each frozen runner unchanged.

Results: [`study1/GRADE.md`](study1/GRADE.md), `study1/rows.jsonl`, `study1/summary.json`, `study1/job-fetched.json`,
`study1/gzfix.json`. Positions are published only as 1-degree cells and region names.

### Batch 2 (pre-registered 2026-11-17, before batch 1 had read any log)

Up to 2,000 more vehicles from the top half of the same hash order (batch 1 walks it from the bottom), read with
study 1's code unchanged, plus a pooled grade, so that the conflict-adjacent regions get enough logs. Which grade answers
each prediction was fixed in advance: batch 2 is the replication for H1-H4, and the pooled grade is the headline for H5.

- [`batch2/PLAN-batch2.md`](batch2/PLAN-batch2.md): the batch-2 sample, the two grades and the headline rule.
- `batch2/run_batch2.py`, `batch2/test_batch2.py`.

## Study 2 (pre-registered 2026-11-17, before study 1 had results)

Do drones report interference on the days and places where aircraft see it? Each study-1 log is matched to the share of
aircraft reporting degraded navigation on the same UTC day (from the drone's own receiver clock) in the 3 x 3 block of
1-degree cells around it, using [GPSJam](https://gpsjam.org)'s public daily files.

- [`study2/PLAN-matched.md`](study2/PLAN-matched.md): input, exposure measure, four predictions (M1-M4), limits.
- `study2/gpsjam_match.py`, `study2/run_match.py`, `study2/test_gpsjam_match.py`.
- [`study2/PLAN-matched-pooled.md`](study2/PLAN-matched-pooled.md) (2026-11-19, before any input existed): how study 2
  is run on batch 1 + batch 2, as `batch2/PLAN-batch2.md` fixed; `study2/run_match_pooled.py` runs study 2's code
  unchanged on the pooled logs and applies the headline rule; `study2/test_match_pooled.py`.

Aircraft interference data: GPSJam (gpsjam.org) by John Wiseman, from airplanes.live and ADS-B Exchange. GPSJam's files
are not copied here; only per-log sums derived from them.

## Study S1: geomagnetic storms (pre-registered 2026-11-17)

Did the severe geomagnetic storms of 2023-2026 (Kp 8- or more, including the Kp 9 storm of 10-11 May 2024) measurably
degrade GNSS on real drones? Each storm-time flight is paired with a quiet-time flight of the same vehicle in the two
weeks before, closest in time of day; a placebo (the same spans moved 28 or 56 quiet days back) checks for calendar
effects. Measures: the receiver's estimated horizontal and vertical accuracy, satellites used, fix losses and RTK fixed
share. Logs are read with study 1's reader, unchanged.

- [`storms/PLAN-storms.md`](storms/PLAN-storms.md): events, pairing rules, measures, predictions P0-P4, headline rule,
  limits.
- `storms/stormwatch.py`, `storms/run_storms.py`, `storms/test_stormwatch.py`.

Results: [`storms/GRADE.md`](storms/GRADE.md), `storms/summary.json`, `storms/rows.jsonl`, `storms/pairs.jsonl`,
`storms/placebo-pairs.jsonl`, `storms/job-fetched.json`, `storms/gzfix.json`.

Kp data: GFZ Helmholtz Centre for Geosciences, Geomagnetic Observatory Niemegk (CC BY 4.0; Matzka et al. 2021,
*Space Weather*, doi:10.1029/2020SW002641).

## Study S2: plasma bubbles after sunset (pre-registered 2026-11-18)

Near the magnetic equator the ionosphere often breaks into plasma bubbles after sunset, and GNSS signals scintillate;
ground receivers lose satellites and RTK fixes. Does this show up on real drones? Within 20 degrees of the magnetic
equator, each vehicle's night flight (19:30-01:00 local solar time) is compared with its own day flight (08:00-17:00),
in the equinox seasons of 2023-2026 (near solar maximum). Middle latitudes (30-55 degrees) are the negative control, both
for the pairs and in a difference-in-differences on one survey log per vehicle. Logs are read with study 1's reader and
measured with study S1's measures, both unchanged.

- [`scint/PLAN-scint.md`](scint/PLAN-scint.md): bands, times, sample rule, predictions N0-N5, headline rule, limits.
- `scint/scintwatch.py`, `scint/run_scint.py`, `scint/test_scintwatch.py`.

Results will be added in `scint/`.

## Use the reader on your own log

```python
import gnsswatch as gw
with open("flight.ulg", "rb") as f:
    key, m, info = gw.measure_log(f.read())
print(key, m["spoof"], m["jam"], m["teleports"], m["utc_jumps"], gw.flags(m))
```

`m["spoof"]` counts samples in spoofing states 0-3 (unknown, none, indicated, multiple); `m["jam"]` counts jamming
states 0-3 (unknown, ok, warning, critical).

## Limits

Uploaded logs are not a random sample of flights; only the first few MB of each log are read; the receiver's spoofing
flag is a heuristic; a spoofed fix can put a drone in the wrong place; Kp is a planetary index and the local ionosphere
differs; a centred dipole only approximates the magnetic equator. See `PLAN.md`, `batch2/PLAN-batch2.md`,
`study2/PLAN-matched.md`, `storms/PLAN-storms.md` and `scint/PLAN-scint.md`.

PX4 is BSD-3-Clause; pyulog (used only to cross-check the reader) is BSD-3-Clause. No PX4 code is copied here.
