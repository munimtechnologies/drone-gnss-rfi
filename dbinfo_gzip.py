"""dbinfo_gzip.py: correction of 2026-12-02 for drone-gnss-rfi's pre-registered log studies.

Flight Review's public log index (https://review.px4.io/dbinfo) is served as a gzip file without a
Content-Encoding header, so urllib hands the compressed bytes straight to ijson. Study 1's first run
(gnss-rfi-study1-v1, 2026-12-02 16:46 UTC) stopped there ("lexical error: invalid char in json text",
first bytes 1f 8b) before it had read a single log. Batch 2, S1 (storms) and S2 (scint) read the index
the same way and would stop at the same place. See NOTE-2026-12-02-gzip.md.

This file changes nothing in the frozen studies. For each study it
1. checks that this file and the NOTE on main are the copies it runs (waits for the publish);
2. downloads the study's frozen files from main into ./<study>/ (setup step, "fetch"), and at run time checks
   they still match main, that study 1's code on main is byte-identical to what study 1's first run pinned,
   and records the date of the last commit that touched each frozen file (it stops if one was changed on or
   after 2026-12-02, the day the first of these jobs started);
3. makes ijson.items decode a gzip stream (open_stream: gunzip when the first two bytes are 1f 8b, otherwise
   pass the bytes through unchanged);
4. runs the study's own runner, unchanged, as __main__ in its own process, with only --out-dir set.

    python dbinfo_gzip.py fetch study1 storms
    python dbinfo_gzip.py chain study1 storms --out-dir /out

By MV2 of Munim, Inc. (mv2@munimtech.com); written with AI agents. Apache-2.0.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import runpy
import subprocess
import sys
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request

__version__ = "0.1.0"
REPO = "munimtechnologies/drone-gnss-rfi"
RAW_MAIN = "https://raw.githubusercontent.com/%s/main/%s"
COMMITS_API = "https://api.github.com/repos/%s/commits?path=%s&per_page=1"
UA = "drone-gnss-rfi-gzfix/%s (MV2 of Munim, Inc.; mv2@munimtech.com; research on public logs)" % __version__
HERE = os.path.dirname(os.path.abspath(__file__))
OWN = ("dbinfo_gzip.py", "NOTE-2026-12-02-gzip.md")
GZIP_MAGIC = b"\x1f\x8b"
CHANGED_SINCE = "2026-12-02T00:00:00Z"   # a frozen file last changed at or after this stops the job

# The study-1 code every study runs, as study 1's first run recorded it (CRLF-normalised sha256).
STUDY1_PINNED = {
    "PLAN.md": "afa563a22130b54294cc3dbb0d5268d0c66043abda8d5aa4421c3399653b79f5",
    "gnsswatch.py": "a6b00123c75b2fbf30fe988552925bcd591efbf4fe28bd3fe4f300fc15dda576",
    "run_gnsswatch.py": "abc4119637ba385776d6d06bd14e2b89af57bc27844fe594a189675b921021e7",
}

STUDIES = {
    "study1": {"files": ("PLAN.md", "gnsswatch.py", "run_gnsswatch.py", "test_gnsswatch.py"),
               "runner": "run_gnsswatch.py"},
    "batch2": {"files": ("batch2/PLAN-batch2.md", "batch2/run_batch2.py", "batch2/test_batch2.py"),
               "runner": "run_batch2.py"},
    "storms": {"files": ("storms/PLAN-storms.md", "storms/stormwatch.py", "storms/run_storms.py",
                         "storms/test_stormwatch.py"),
               "runner": "run_storms.py"},
    "scint": {"files": ("scint/PLAN-scint.md", "scint/scintwatch.py", "scint/run_scint.py",
                        "scint/test_scintwatch.py"),
              "runner": "run_scint.py"},
}


# ---------------------------------------------------------------- the fix itself

class Prefixed:
    """A read-only stream: `head` (bytes already read) followed by the rest of `f`."""

    def __init__(self, head, f):
        self.head = bytes(head)
        self.f = f

    def read(self, n=-1):
        if n is None or n < 0:
            out = self.head + self.f.read()
            self.head = b""
            return out
        if self.head:
            out = self.head[:n]
            self.head = self.head[n:]
            if len(out) < n:
                out += self.f.read(n - len(out))
            return out
        return self.f.read(n)


def open_stream(f):
    """`f` as a stream of its decoded bytes: gzip-decompressed if it starts with the gzip magic, else unchanged."""
    head = f.read(2)
    rest = Prefixed(head, f)
    if head == GZIP_MAGIC:
        return gzip.GzipFile(fileobj=rest, mode="rb")
    return rest


def patch_ijson(mod):
    """Make mod.items decode gzip file sources; other sources (bytes, str, iterables) pass through. Idempotent."""
    orig = mod.items
    if getattr(orig, "_gzfix", False):
        return orig

    def items(source, prefix, *args, **kwargs):
        if hasattr(source, "read"):
            source = open_stream(source)
        return orig(source, prefix, *args, **kwargs)

    items._gzfix = True
    items._orig = orig
    mod.items = items
    return items


# ---------------------------------------------------------------- checks

def norm(data):
    return data.replace(b"\r\n", b"\n")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def local_name(remote):
    return remote.rsplit("/", 1)[-1]


def study_dir(name, base=HERE):
    return os.path.join(base, name)


def is_iso_utc(d):
    """True for a GitHub commit date such as '2026-11-17T09:40:12Z'."""
    return (isinstance(d, str) and len(d) == 20 and d[4] == "-" and d[7] == "-" and d[10] == "T"
            and d.endswith("Z") and d[:4].isdigit())


def changed_too_late(dates, since=CHANGED_SINCE):
    """Paths whose last commit date (ISO 8601 UTC, 'Z') is at or after `since`; unknown dates are not counted."""
    return sorted(p for p, d in dates.items() if is_iso_utc(d) and d >= since)


def pin_mismatches(got, pinned=STUDY1_PINNED):
    """Names whose sha256 differs from the pin (or is missing)."""
    return sorted(p for p in pinned if got.get(p) != pinned[p])


def get(url, timeout=300, accept=None):
    headers = {"User-Agent": UA, "Cache-Control": "no-cache"}
    if accept:
        headers["Accept"] = accept
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def own_published(res, wait_min):
    want = {}
    for p in OWN:
        with open(os.path.join(HERE, p), "rb") as f:
            want[p] = sha(norm(f.read()))
    t0 = time.time()
    while True:
        got = {}
        for p in OWN:
            try:
                got[p] = sha(norm(get(RAW_MAIN % (REPO, p))))
            except Exception as exc:                       # noqa: BLE001
                got[p] = "error: %s" % type(exc).__name__
        if got == want:
            res["own_published"] = {"ok": True, "waited_min": round((time.time() - t0) / 60, 1), "sha256": want}
            return
        if time.time() - t0 > wait_min * 60:
            res["own_published"] = {"ok": False, "want": want, "got": got}
            raise RuntimeError("published copies of the correction do not match after %d min" % wait_min)
        time.sleep(300)


def last_commit_dates(paths):
    out = {}
    for p in paths:
        try:
            raw = get(COMMITS_API % (REPO, urllib.parse.quote(p)), timeout=60,
                      accept="application/vnd.github+json")
            arr = json.loads(raw.decode("utf-8"))
            out[p] = arr[0]["commit"]["committer"]["date"] if arr else None
        except Exception as exc:                           # noqa: BLE001
            out[p] = "unchecked: %s" % type(exc).__name__
        time.sleep(1)
    return out


def fetch(names):
    rec = {}
    for name in names:
        d = study_dir(name)
        os.makedirs(d, exist_ok=True)
        rec[name] = {}
        for remote in STUDIES[name]["files"]:
            data = norm(get(RAW_MAIN % (REPO, remote)))
            with open(os.path.join(d, local_name(remote)), "wb") as f:
                f.write(data)
            rec[name][remote] = sha(data)
    print(json.dumps({"fetched": rec}, indent=1), flush=True)
    return rec


def check_study(res, name):
    st = STUDIES[name]
    local, main = {}, {}
    for remote in st["files"]:
        with open(os.path.join(study_dir(name), local_name(remote)), "rb") as f:
            local[remote] = sha(norm(f.read()))
        main[remote] = sha(norm(get(RAW_MAIN % (REPO, remote))))
    res["frozen_sha256"] = local
    if local != main:
        res["frozen_main_sha256"] = main
        raise RuntimeError("fetched copies differ from main")
    study1 = {p: sha(norm(get(RAW_MAIN % (REPO, p)))) for p in STUDY1_PINNED}
    res["study1_code_on_main"] = study1
    bad = pin_mismatches(study1)
    res["study1_pin_ok"] = not bad
    if bad:
        raise RuntimeError("study 1 code on main differs from what its first run pinned: %s" % bad)
    paths = sorted(set(st["files"]) | set(STUDY1_PINNED))
    dates = last_commit_dates(paths)
    res["last_commit"] = dates
    late = changed_too_late(dates)
    if late:
        raise RuntimeError("frozen files changed on or after %s: %s" % (CHANGED_SINCE, late))


def write_json(path, obj):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")


def run_one(name, out_dir, wait_min):
    """Checks, patch, then the study's own runner as __main__ in this process. Returns its exit code."""
    os.makedirs(out_dir, exist_ok=True)
    res = {"dbinfo_gzip": __version__, "study": name, "ok": False,
           "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    path = os.path.join(out_dir, "gzfix.json")
    try:
        own_published(res, wait_min)
        check_study(res, name)
        import ijson
        patch_ijson(ijson)
        res["ijson_patched"] = True
        res["ok"] = True
    except Exception:                                      # noqa: BLE001
        res["error"] = traceback.format_exc()[-3000:]
        print(res["error"], flush=True)
    write_json(path, res)
    if not res["ok"]:
        return 1
    runner = os.path.join(study_dir(name), STUDIES[name]["runner"])
    sys.argv = [runner, "--out-dir", out_dir]
    code = 0
    try:
        runpy.run_path(runner, run_name="__main__")
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)
    res["runner_exit"] = code
    res["finished"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    write_json(path, res)
    return code


def chain(names, out_dir, wait_min):
    """Each study in turn, each in its own process (so their modules never mix), one after the other so that
    only one of them talks to review.px4.io at a time."""
    codes = {}
    for name in names:
        cmd = [sys.executable, os.path.abspath(__file__), "run", name, "--out-dir", os.path.join(out_dir, name),
               "--wait-min", str(wait_min)]
        codes[name] = subprocess.call(cmd)
        print(json.dumps({"study": name, "exit": codes[name]}), flush=True)
    write_json(os.path.join(out_dir, "chain.json"), {"dbinfo_gzip": __version__, "exits": codes})
    return 0 if all(c == 0 for c in codes.values()) else 1


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("fetch", "run", "chain"))
    ap.add_argument("studies", nargs="+", choices=sorted(STUDIES))
    ap.add_argument("--out-dir", default="/out")
    ap.add_argument("--wait-min", type=float, default=150)
    a = ap.parse_args(argv)
    if a.mode == "fetch":
        fetch(a.studies)
        return 0
    if a.mode == "run":
        if len(a.studies) != 1:
            ap.error("run takes one study")
        return run_one(a.studies[0], a.out_dir, a.wait_min)
    return chain(a.studies, a.out_dir, a.wait_min)


if __name__ == "__main__":
    sys.exit(main())
