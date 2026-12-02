"""Tests for dbinfo_gzip.py (standard library only, no network). Apache-2.0. MV2 of Munim, Inc.; written with AI agents."""

import gzip
import io
import types
import unittest

import dbinfo_gzip as dg


class OpenStreamTests(unittest.TestCase):
    def test_gzip_is_decoded(self):
        raw = b'[{"log_id": "a"}, {"log_id": "b"}]' * 50
        s = dg.open_stream(io.BytesIO(gzip.compress(raw)))
        self.assertEqual(s.read(), raw)

    def test_gzip_in_small_pieces(self):
        raw = bytes(range(256)) * 20
        s = dg.open_stream(io.BytesIO(gzip.compress(raw)))
        parts = []
        while True:
            b = s.read(7)
            if not b:
                break
            parts.append(b)
        self.assertEqual(b"".join(parts), raw)

    def test_gzip_read_zero_then_all(self):
        s = dg.open_stream(io.BytesIO(gzip.compress(b"abc")))
        self.assertEqual(s.read(0), b"")
        self.assertEqual(s.read(), b"abc")

    def test_plain_passes_through(self):
        s = dg.open_stream(io.BytesIO(b"[1, 2, 3]"))
        self.assertEqual(s.read(0), b"")
        self.assertEqual(s.read(1), b"[")
        self.assertEqual(s.read(2), b"1,")
        self.assertEqual(s.read(), b" 2, 3]")

    def test_short_streams(self):
        self.assertEqual(dg.open_stream(io.BytesIO(b"x")).read(), b"x")
        self.assertEqual(dg.open_stream(io.BytesIO(b"")).read(), b"")
        self.assertEqual(dg.open_stream(io.BytesIO(b"")).read(5), b"")


def fake_ijson():
    def items(source, prefix):
        return prefix, (source.read() if hasattr(source, "read") else source)
    return types.SimpleNamespace(items=items)


class PatchTests(unittest.TestCase):
    def test_patched_items_see_decoded_bytes(self):
        m = fake_ijson()
        dg.patch_ijson(m)
        self.assertEqual(m.items(io.BytesIO(gzip.compress(b"[7]")), "item"), ("item", b"[7]"))

    def test_plain_file_and_bytes_unchanged(self):
        m = fake_ijson()
        dg.patch_ijson(m)
        self.assertEqual(m.items(io.BytesIO(b"[8]"), "item"), ("item", b"[8]"))
        self.assertEqual(m.items(b"[9]", "item"), ("item", b"[9]"))

    def test_idempotent(self):
        m = fake_ijson()
        first = dg.patch_ijson(m)
        second = dg.patch_ijson(m)
        self.assertIs(first, second)
        self.assertIs(m.items, first)
        self.assertEqual(m.items(io.BytesIO(gzip.compress(b"[1]")), "x"), ("x", b"[1]"))


class CheckTests(unittest.TestCase):
    def test_iso_dates(self):
        self.assertTrue(dg.is_iso_utc("2026-11-17T09:40:12Z"))
        self.assertFalse(dg.is_iso_utc("unchecked: HTTPError"))
        self.assertFalse(dg.is_iso_utc(None))
        self.assertFalse(dg.is_iso_utc("2026-11-17 09:40:12"))

    def test_changed_too_late(self):
        dates = {"a": "2026-11-17T09:40:12Z", "b": "2026-12-02T00:00:00Z", "c": "unchecked: HTTPError",
                 "d": None, "e": "2026-12-03T01:00:00Z", "f": "2026-12-01T23:59:59Z"}
        self.assertEqual(dg.changed_too_late(dates), ["b", "e"])

    def test_pins(self):
        self.assertEqual(dg.pin_mismatches(dict(dg.STUDY1_PINNED)), [])
        got = dict(dg.STUDY1_PINNED)
        got["run_gnsswatch.py"] = "0" * 64
        self.assertEqual(dg.pin_mismatches(got), ["run_gnsswatch.py"])
        got = dict(dg.STUDY1_PINNED)
        del got["gnsswatch.py"]
        self.assertEqual(dg.pin_mismatches(got), ["gnsswatch.py"])
        for v in dg.STUDY1_PINNED.values():
            self.assertEqual(len(v), 64)
            int(v, 16)

    def test_studies_table(self):
        self.assertEqual(sorted(dg.STUDIES), ["batch2", "scint", "storms", "study1"])
        for name, st in dg.STUDIES.items():
            names = [dg.local_name(f) for f in st["files"]]
            self.assertIn(st["runner"], names, name)
            self.assertTrue(any(n.startswith("PLAN") and n.endswith(".md") for n in names), name)
            self.assertTrue(any(n.startswith("test_") for n in names), name)
            folders = {f.rsplit("/", 1)[0] if "/" in f else "" for f in st["files"]}
            self.assertEqual(len(folders), 1, name)
        self.assertEqual(dg.local_name("storms/run_storms.py"), "run_storms.py")
        self.assertEqual(dg.local_name("PLAN.md"), "PLAN.md")
        for p in dg.STUDY1_PINNED:
            self.assertIn(p, dg.STUDIES["study1"]["files"])

    def test_own_files(self):
        self.assertEqual(dg.OWN, ("dbinfo_gzip.py", "NOTE-2026-12-02-gzip.md"))

    def test_run_takes_one_study(self):
        with self.assertRaises(SystemExit):
            dg.main(["run", "study1", "storms"])


if __name__ == "__main__":
    unittest.main()
