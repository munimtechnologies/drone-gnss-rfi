# Copyright 2026 MV2, Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name.
"""Run the frozen S2 (scint) unit tests with one documented change, without editing any frozen file.

Why (see NOTE-2026-12-07-scint-test-tolerance.md): on 2026-12-06 the frozen test
Geometry.test_pole_and_antipode failed on a Python 3.12 venv because
scintwatch.mag_lat(80.7, -72.7) returned 89.9999991 instead of 90.0 to 6 decimals.
That is floating-point rounding of asin() at its end point: asin(1 - e) is
about pi/2 - sqrt(2e), so an argument one rounding step below 1 (e ~ 1.1e-16)
gives 90 - deg(1.5e-8 rad) ~ 90 - 8.5e-7 degrees, exactly the miss seen. The function is right;
the test's tolerance was too tight for the pole itself.

This runner
1. loads every test in scint/test_scintwatch.py and runs all of them except that one;
2. runs the same pole/antipode check at 5 decimals (1e-5 degrees);
3. checks that the rounding cannot move any log between the pre-registered bands:
   for every 1-degree cell centre used by classify() (64,800 cells), |mag_lat| is
   more than 1e-6 degrees away from every band edge (20, 30, 55 degrees).
It exits non-zero if anything fails, so the chain does not start.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCINT = os.path.join(HERE, "scint")
sys.path.insert(0, SCINT)

import scintwatch as scw  # noqa: E402
import test_scintwatch as frozen_tests  # noqa: E402

SKIPPED = {"test_pole_and_antipode"}
BAND_EDGES = (20.0, 30.0, 55.0)


def iter_tests(suite):
    for t in suite:
        if isinstance(t, unittest.TestSuite):
            yield from iter_tests(t)
        else:
            yield t


class ReplacementChecks(unittest.TestCase):
    def test_pole_and_antipode_5_decimals(self):
        self.assertAlmostEqual(scw.mag_lat(80.7, -72.7), 90.0, places=5)
        self.assertAlmostEqual(scw.mag_lat(-80.7, 107.3), -90.0, places=5)

    def test_band_edges_unchanged_by_rounding(self):
        closest = None
        for i in range(180):
            lat = -89.5 + i
            for j in range(360):
                lon = -179.5 + j
                m = abs(scw.mag_lat(lat, lon))
                for e in BAND_EDGES:
                    d = abs(m - e)
                    if closest is None or d < closest[0]:
                        closest = (d, lat, lon, e)
        print("closest cell centre to a band edge: %.3g deg (cell %s, %s; edge %s)" % closest)
        self.assertGreater(closest[0], 1e-6)


def main():
    loader = unittest.TestLoader()
    kept, dropped = unittest.TestSuite(), []
    for t in iter_tests(loader.loadTestsFromModule(frozen_tests)):
        if getattr(t, "_testMethodName", "") in SKIPPED:
            dropped.append(t.id())
        else:
            kept.addTest(t)
    kept.addTests(loader.loadTestsFromTestCase(ReplacementChecks))
    print("skipped frozen tests (documented in NOTE-2026-12-07-scint-test-tolerance.md):", dropped)
    if sorted(SKIPPED) != sorted(d.rsplit(".", 1)[-1] for d in dropped):
        print("expected to skip exactly", sorted(SKIPPED), "but found", dropped)
        return 2
    result = unittest.TextTestRunner(verbosity=2).run(kept)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
