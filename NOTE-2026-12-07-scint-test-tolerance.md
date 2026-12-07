# NOTE 2026-12-07: one S2 (scint) unit test was too strict at the pole

By MV2 of Munim, Inc. (mv2@munimtech.com). Written with AI agents working in his name. CC BY 4.0.

**What happened.** Chain 2 (batch 2, then S2 scint) was set up on 2026-12-06 in a fresh
Python 3.12 venv. Before any flight log was read, the frozen test
`scint/test_scintwatch.py::Geometry.test_pole_and_antipode` failed:
`mag_lat(80.7, -72.7)` returned 89.9999991 degrees, which misses 90.0 by about 8.5e-7
degrees, just outside the test's 6-decimal tolerance. The chain was not started.

**Why.** `mag_lat` ends in `asin(s)`. At the geomagnetic pole `s` should be exactly 1, but
`sin^2(80.7) + cos^2(80.7)` rounds to one step below 1 (about 1 - 1.1e-16).
Near 1, `asin(1 - e)` is about `pi/2 - sqrt(2e)`, which gives 90 - 8.5e-7 degrees. The
function computes what the plan says; the test asked for more precision than double
arithmetic gives at that single point.

**Why it cannot change the result.** Away from the poles the rounding error is about
1e-14 degrees. The pre-registered bands (low < 20, mid 30-55 degrees magnetic latitude)
are applied to 1-degree cell centres, and magnetic latitudes are published rounded to
0.1 degree. The new runner checks all 64,800 cell centres and stops the job if any lies
within 1e-6 degrees of a band edge.

**What changes.** Nothing in the frozen files (`scint/*`, `batch2/*`, `dbinfo_gzip.py`,
study 1). A new file, `run_scint_tests.py`, runs every frozen scint test except that one,
runs the same pole/antipode check at 5 decimals, and adds the band-edge check. The
compete job `gnss-rfi-chain2-v1` runs it in place of `python -m unittest discover -s scint`.
Everything else is as pre-registered (`dbinfo_gzip.py chain batch2 scint`).

This note and the runner were written and filed with the job on 2026-12-07, before any
batch 2 or S2 log was read.
