# Copyright 2026 MV2, Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
"""Tests for scint_regrade.rebuild (standard library only)."""

import json
import os
import tempfile
import unittest

import scint_regrade as sr


def m(eph=1.0):
    return {"cell": [5, 100], "n_after": 50, "loss_share": 0.0, "n_eph": 50, "eph_med": eph, "n_sats": 50,
            "sats_med": 12.0, "n_rtk": 0, "rtk_fixed_share": None}


def row(lid, role, band=None, cls=None, eph=1.0):
    r = {"log_id": lid, "date": "2025-03-01", "role": role, "status": "ok"}
    if band is not None:
        r["m"] = m(eph)
        r["c"] = {"mlat": 5.0, "band": band, "lst_half_hour": 21.0 if cls == "night" else 12.0, "cls": cls}
    return r


class Rebuild(unittest.TestCase):
    def test_pair_found_on_second_try(self):
        rows = [row("a", "survey", "low", "night", 2.0), row("b", "pair", "low", "night"),
                row("c", "pair", "low", "day", 1.0), row("d", "survey", "mid", "day")]
        survey, pairs, t = sr.rebuild(rows)
        self.assertEqual(len(survey), 2)
        self.assertEqual(len(pairs), 1)
        self.assertEqual((pairs[0]["night_log"], pairs[0]["day_log"], pairs[0]["band"]), ("a", "c", "low"))
        self.assertEqual(pairs[0]["night"]["eph_med"], 2.0)
        self.assertEqual(t["pairings_found"], 1)
        self.assertEqual(t["pair_reads"], 2)
        self.assertFalse(t["last_pairing_cut_off"])

    def test_day_in_other_band_is_not_a_pair(self):
        rows = [row("a", "survey", "low", "night"), row("b", "pair", "mid", "day"), row("c", "pair"),
                row("d", "pair", "other", "day"), row("e", "survey", "other", "day")]
        survey, pairs, t = sr.rebuild(rows)
        self.assertEqual(pairs, [])
        self.assertEqual(t["pairings_without_day"], 1)
        self.assertEqual(len(survey), 2)

    def test_unclassified_survey_and_orphans(self):
        rows = [row("a", "survey"), row("b", "pair", "low", "day"), row("c", "survey", "low", "day"),
                row("d", "pair", "low", "day")]
        survey, pairs, t = sr.rebuild(rows)
        self.assertEqual(len(survey), 1)
        self.assertEqual(pairs, [])
        self.assertEqual(t["orphan_pair_reads"], 2)
        self.assertEqual(t["survey_reads"], 2)

    def test_more_than_max_pair_reads_are_orphans(self):
        rows = [row("a", "survey", "mid", "night")] + [row("p%d" % i, "pair", "mid", "night") for i in range(4)]
        survey, pairs, t = sr.rebuild(rows)
        self.assertEqual(t["orphan_pair_reads"], 1)
        self.assertEqual(pairs, [])
        self.assertEqual(t["pairings_without_day"], 1)
        self.assertFalse(t["last_pairing_cut_off"])

    def test_cut_off_at_end(self):
        rows = [row("a", "survey", "low", "night"), row("b", "pair", "low", "night")]
        _s, pairs, t = sr.rebuild(rows)
        self.assertEqual(pairs, [])
        self.assertTrue(t["last_pairing_cut_off"])
        self.assertEqual(t["pairings_without_day"], 0)

    def test_load_rows_skips_blank_lines(self):
        with tempfile.TemporaryDirectory(prefix="mv2-scint-regrade-test-") as d:
            p = os.path.join(d, "rows.jsonl")
            with open(p, "w", encoding="utf-8") as f:
                f.write(json.dumps(row("a", "survey", "low", "day")) + "\n\n")
            self.assertEqual(len(sr.load_rows(p)), 1)
            self.assertEqual(len(sr.sha256_lf(p)), 64)


if __name__ == "__main__":
    unittest.main()
