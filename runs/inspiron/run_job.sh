#!/usr/bin/env bash
# Copyright 2026 MV2, Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name.
#
# Run one of MV2's frozen jobs on the Inspiron, the way a sealed compete job would run it.
# Usage: bash run_job.sh JOB STEPS_FILE SOURCE_DIR
#   Copies SOURCE_DIR into ~/mv2-robo-jobs/JOB/work, makes a Python 3.12 venv, runs each non-empty,
#   non-# line of STEPS_FILE in work/ (with @OUT@ replaced by ~/mv2-robo-jobs/JOB/out), stops at the
#   first failing step, and writes logs/ (stepN.cmd/.stdout/.stderr, exit_codes.tsv, summary.json, DONE).
set -u
JOB="$1"; STEPS="$(readlink -f "$2")"; SRC="$(readlink -f "$3")"
BASE="$HOME/mv2-robo-jobs/$JOB"
W="$BASE/work"; OUT="$BASE/out"; LOGS="$BASE/logs"
mkdir -p "$W" "$OUT" "$LOGS"
rm -f "$LOGS/DONE"
cp -a "$SRC"/. "$W"/
cd "$W" || exit 3
STARTED="$(date -u +%FT%TZ)"
echo "$STARTED" > "$LOGS/started_utc"
if [ ! -x "$BASE/venv/bin/python" ]; then
  if command -v uv >/dev/null 2>&1; then
    uv venv --seed --python 3.12 "$BASE/venv" > "$LOGS/venv.log" 2>&1
  else
    python3.12 -m venv "$BASE/venv" > "$LOGS/venv.log" 2>&1
  fi
fi
if [ ! -x "$BASE/venv/bin/python" ]; then
  echo "venv FAILED (see venv.log)" >> "$LOGS/venv.log"; echo "venv-failed" > "$LOGS/DONE"; exit 2
fi
export VIRTUAL_ENV="$BASE/venv"
export PATH="$BASE/venv/bin:$PATH"
export PYTHONUNBUFFERED=1
python --version > "$LOGS/python_version" 2>&1
: > "$LOGS/exit_codes.tsv"
n=0; rc=0
while IFS= read -r line || [ -n "$line" ]; do
  case "$line" in ''|\#*) continue;; esac
  n=$((n+1))
  cmd="${line//@OUT@/$OUT}"
  printf '%s\n' "$cmd" > "$LOGS/step$n.cmd"
  bash -c "$cmd" > "$LOGS/step$n.stdout" 2> "$LOGS/step$n.stderr"
  rc=$?
  printf '%s\t%s\t%s\n' "$n" "$rc" "$cmd" >> "$LOGS/exit_codes.tsv"
  [ "$rc" -ne 0 ] && break
done < "$STEPS"
FINISHED="$(date -u +%FT%TZ)"
echo "$FINISHED" > "$LOGS/finished_utc"
python - "$JOB" "$STARTED" "$FINISHED" "$LOGS" "$SRC" <<'PY'
import hashlib, json, os, platform, sys
job, started, finished, logs, src = sys.argv[1:6]
codes = []
with open(os.path.join(logs, "exit_codes.tsv"), encoding="utf-8") as f:
    for line in f:
        p = line.rstrip("\n").split("\t", 2)
        if len(p) == 3:
            codes.append({"step": int(p[0]), "rc": int(p[1]), "cmd": p[2]})
sha = {}
for root, _, files in os.walk(src):
    for fn in sorted(files):
        fp = os.path.join(root, fn)
        with open(fp, "rb") as fh:
            sha[os.path.relpath(fp, src)] = hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest()
s = {"name": job, "host": "inspiron", "runtime": "venv", "python": platform.python_version(),
     "started_utc": started, "finished_utc": finished, "exit_codes": codes,
     "ok": bool(codes) and all(c["rc"] == 0 for c in codes),
     "tests_passed": all(c["rc"] == 0 for c in codes if "unittest" in c["cmd"]),
     "source_sha256_lf": sha}
with open(os.path.join(logs, "summary.json"), "w", encoding="utf-8") as f:
    json.dump(s, f, indent=1)
print(json.dumps({k: s[k] for k in ("name", "ok", "tests_passed")}))
PY
echo "$rc" > "$LOGS/DONE"
exit "$rc"
