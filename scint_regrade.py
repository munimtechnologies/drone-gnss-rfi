# Copyright 2026 MV2, Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
"""scint_regrade.py: grade study S2 (scint/PLAN-scint.md) from the logs it read before its job was stopped.

The sealed job gnss-rfi-chain2-v1 ran batch 2 and then S2 in one container with a 660-minute limit. Batch 2 used
part of that time, so the container was stopped while S2 was still reading (before its own 540-minute budget),
and S2's survey.jsonl, pairs.jsonl and summary.json were never written. Its rows.jsonl was: run_scint.py rewrites
it every 25 reads, in read order, so the saved file holds exactly the first N reads (N a multiple of 25; here
2,800).

S2's reader is sequential: each survey row is followed by the pair reads made for it (at most
scintwatch.MAX_PAIR_READS, until the first day flight in the same band). So the survey list and the night/day
pairs can be rebuilt from rows.jsonl in order, exactly as run_scint.run() builds them, and the result is what
run_scint.py would have written had it stopped by its own read cap at N reads (a stop that does not depend on the
data). This module does that rebuild and nothing else; the grading itself is the frozen scintwatch.grade() and
scintwatch.describe(), unchanged (see NOTE-2026-12-08-chain2-timeout.md). Frozen files are never edited.

    python scint_regrade.py --rows rows.jsonl --scintwatch scintwatch.py --out-dir /out

Standard library only. By MV2 of Munim, Inc. (mv2@munimtech.com); written with AI agents. Apache-2.0.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys

__version__ = "0.1.0"
MAX_PAIR_READS = 3      # scintwatch.MAX_PAIR_READS (0.1.0); checked against the loaded module in main()


def load_rows(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def rebuild(rows, max_pair_reads=MAX_PAIR_READS):
    """(survey, pairs, tally) from S2's rows in read order.

    survey: one record per survey read that was classified (row has "c"), as run_scint.run() keeps it, with "lst"
    taken from the published half-hour floor (scintwatch.describe() only bins it at half-hour boundaries).
    pairs: {"band", "night_log", "day_log", "night", "day", "night_c", "day_c"} for the first same-band day flight
    among the pair reads that follow a low- or middle-band night survey read.
    """
    survey, pairs = [], []
    tally = {"rows": len(rows), "survey_reads": 0, "pair_reads": 0, "night_low_mid_survey": 0,
             "pairings_found": 0, "pairings_without_day": 0, "orphan_pair_reads": 0,
             "last_pairing_cut_off": False}
    cur = None                       # the open pairing: {"row", "c", "tries", "found"}

    def close(final=False):
        if cur is None or cur["found"]:
            return
        if final and cur["tries"] < max_pair_reads:
            tally["last_pairing_cut_off"] = True
        else:
            tally["pairings_without_day"] += 1

    for r in rows:
        role = r.get("role")
        if role == "survey":
            close()
            cur = None
            tally["survey_reads"] += 1
            c, m = r.get("c"), r.get("m")
            if not c or not m:
                continue
            survey.append({"log_id": r.get("log_id"), "date": r.get("date"), "band": c["band"], "cls": c["cls"],
                           "lst": c.get("lst_half_hour"), "mlat": c.get("mlat"), "m": m})
            if c["cls"] == "night" and c["band"] in ("low", "mid"):
                tally["night_low_mid_survey"] += 1
                cur = {"row": r, "c": c, "tries": 0, "found": False}
        elif role == "pair":
            tally["pair_reads"] += 1
            if cur is None or cur["found"] or cur["tries"] >= max_pair_reads:
                tally["orphan_pair_reads"] += 1
                continue
            cur["tries"] += 1
            c2 = r.get("c")
            if c2 and c2.get("cls") == "day" and c2.get("band") == cur["c"]["band"] and r.get("m"):
                pairs.append({"band": cur["c"]["band"], "night_log": cur["row"].get("log_id"),
                              "day_log": r.get("log_id"), "night": cur["row"]["m"], "day": r["m"],
                              "night_c": cur["c"], "day_c": c2})
                cur["found"] = True
                tally["pairings_found"] += 1
    close(final=True)
    return survey, pairs, tally


def sha256_lf(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def load_module(path, name="scintwatch"):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", required=True)
    ap.add_argument("--scintwatch", required=True)
    ap.add_argument("--out-dir", default="/out")
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    scw = load_module(a.scintwatch)
    if getattr(scw, "MAX_PAIR_READS", None) != MAX_PAIR_READS:
        raise SystemExit("scintwatch.MAX_PAIR_READS is %r, expected %d" % (getattr(scw, "MAX_PAIR_READS", None),
                                                                           MAX_PAIR_READS))
    rows = load_rows(a.rows)
    survey, pairs, tally = rebuild(rows)
    out = {"scint_regrade": __version__, "scintwatch": scw.__version__,
           "inputs_sha256": {"rows.jsonl": sha256_lf(a.rows), "scintwatch.py": sha256_lf(a.scintwatch)},
           "deviation": "S2 stopped by the container's 660-minute limit at %d reads, before its own 540-minute "
                        "budget; graded on those reads as if stopped by the read cap (NOTE-2026-12-08-chain2-"
                        "timeout.md). V1 (pyulog cross-check) was held in memory and is lost; batch 2's V1 with "
                        "the same reader held." % len(rows),
           "tally": tally, "survey_usable": len(survey), "pairs": len(pairs)}
    try:
        out["grade"] = scw.grade(pairs, survey)
        out["described"] = scw.describe(survey, pairs)
    except Exception as exc:                                  # noqa: BLE001
        out["grade_error"] = "%s: %s" % (type(exc).__name__, exc)
    pub_survey = [{"log_id": s["log_id"], "date": s["date"], "band": s["band"], "cls": s["cls"],
                   "lst_half_hour": s["lst"], "m": s["m"]} for s in survey]
    with open(os.path.join(a.out_dir, "survey.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for s in pub_survey:
            f.write(json.dumps(s) + "\n")
    with open(os.path.join(a.out_dir, "pairs.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for p in pairs:
            f.write(json.dumps(p) + "\n")
    with open(os.path.join(a.out_dir, "summary-partial.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps({k: out.get(k) for k in ("tally", "survey_usable", "pairs", "grade", "grade_error")},
                     indent=1)[:8000], flush=True)
    return 0 if "grade" in out else 1


if __name__ == "__main__":
    sys.exit(main())
