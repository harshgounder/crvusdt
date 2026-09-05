#!/usr/bin/env python3
"""test-greens-fetch.py: live proof for G0 gates on a SMALL window.

1. LIVE: fetch last 2 days (--days 2) via scripts/greens-fetch.py into a
   sandbox dir (env GREENS_DATA_DIR), against live fapi (public, no auth),
   then run all gates g1-g4 on those files: must pass on real data.
2. MUTATION: copy sandbox 15m file, flip one row's openTime by +60000
   (breaks the 900000 grid AND the 1m tiling) -> --verify must exit
   nonzero (g1/g4 must catch it).

Scratch lives under scripts/replay-sandbox/ (never /tmp). Read-only on
data/paper (never touched). Stdlib only.

Usage: python3 scripts/test-greens-fetch.py [--days 2]
"""
import csv
import gzip
import os
import shutil
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FETCH = os.path.join(REPO, "scripts", "greens-fetch.py")
SANDBOX = os.path.join(REPO, "scripts", "replay-sandbox", "greens-fetch-test")
MUTDIR = os.path.join(REPO, "scripts", "replay-sandbox", "greens-fetch-mut")
HEADER = ["openTime", "open", "high", "low", "close", "volume", "closeTime"]

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'} {name}" + (f" -- {detail}" if detail else ""))


def run(args, env_dir):
    env = dict(os.environ, GREENS_DATA_DIR=env_dir)
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True,
                       cwd=REPO, env=env, timeout=600)
    return p


def main():
    days = float(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 2.0
    for d in (SANDBOX, MUTDIR):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d, exist_ok=True)

    print(f"=== LIVE fetch: --days {days} into {SANDBOX} ===")
    p = run([FETCH, "--fetch", "--days", str(days)], SANDBOX)
    print(p.stdout[-3000:])
    print(p.stderr[-2000:] if p.stderr else "")
    check("live --fetch exit 0", p.returncode == 0, f"rc={p.returncode}")

    p15 = os.path.join(SANDBOX, "klines-15m.csv.gz")
    p1m = os.path.join(SANDBOX, "klines-1m.csv.gz")
    check("sandbox 15m file exists", os.path.exists(p15))
    check("sandbox 1m file exists", os.path.exists(p1m))

    print("=== --verify on live sandbox files ===")
    p = run([FETCH, "--verify"], SANDBOX)
    print(p.stdout[-3000:])
    result_lines = [ln.strip() for ln in p.stdout.splitlines() if ln.startswith("RESULT ")]
    for gate in ("g1", "g2", "g3", "g4"):
        hit = [ln for ln in result_lines if ln == f"RESULT {gate}=PASS"]
        check(f"live gate {gate} PASS", len(hit) == 1, "; ".join(result_lines) or "no RESULT lines")
    check("live --verify exit 0 (g1-g4 all pass)", p.returncode == 0, f"rc={p.returncode}")
    check("live VERIFY: ALL GATES PASS", "VERIFY: ALL GATES PASS" in p.stdout)

    print("=== --status smoke ===")
    p = run([FETCH, "--status"], SANDBOX)
    print(p.stdout[-1500:])
    check("--status exit 0", p.returncode == 0)

    print("=== resume: second --fetch must add 0 new bars ===")
    p = run([FETCH, "--fetch", "--days", str(days)], SANDBOX)
    tail = p.stdout.strip().splitlines()
    print("\n".join(tail[-8:]))
    check("resume exit 0", p.returncode == 0, f"rc={p.returncode}")
    check("resume adds +0 new bars", "+0 new" in p.stdout, "no refetch")

    print("=== MUTATION: flip one 15m openTime by +60000 ===")
    shutil.copy(p1m, os.path.join(MUTDIR, "klines-1m.csv.gz"))
    with gzip.open(p15, "rt", newline="") as f:
        rows = list(csv.DictReader(f))
    assert rows, "no rows to mutate"
    mid = len(rows) // 2
    old = int(rows[mid]["openTime"])
    rows[mid]["openTime"] = str(old + 60000)
    print(f"mutated row {mid}: openTime {old} -> {old + 60000}")
    with gzip.open(os.path.join(MUTDIR, "klines-15m.csv.gz"), "wt", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in HEADER})
    p = run([FETCH, "--verify"], MUTDIR)
    print(p.stdout[-3000:])
    check("mutation --verify exit NONZERO", p.returncode != 0, f"rc={p.returncode}")
    g1_bad = any(ln.startswith("g1") and "FAIL" in ln for ln in p.stdout.splitlines())
    g4_bad = any(ln.startswith("g4") and "FAIL" in ln for ln in p.stdout.splitlines())
    check("mutation caught by g1", g1_bad)
    check("mutation caught by g4", g4_bad)

    print("\n=== SUMMARY ===")
    nfail = sum(1 for _, ok in results if not ok)
    for name, ok in results:
        print(f"  {'PASS' if ok else 'FAIL'} {name}")
    print(f"{len(results)-nfail}/{len(results)} passed")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
