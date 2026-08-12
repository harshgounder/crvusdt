#!/usr/bin/env python3
"""recorder-watchdog.py — restart crv-recorder if it goes silent.

The recorder's websocket can die silently (seen 2026-08-11: laptop suspend
at 21:03, resume 21:20, process stayed alive but wrote NOTHING for 7h).
systemd Restart=always only fires on process exit, so we need a liveness
probe: if the newest trades file hasn't grown in N minutes, restart the unit.

Run: every 5 min via systemd user timer.
"""
import os, sys, time, subprocess, json

TRADES = "/home/liebert511/crvusdt/data/live/trades"
STALE_SECS = 300  # no new trade for 5 min = wedged (CRV does 2k+ trades/hr)

def newest():
    best, bt = None, 0
    for f in os.listdir(TRADES):
        p = os.path.join(TRADES, f)
        if not f.endswith(".jsonl"):
            continue
        mt = os.path.getmtime(p)
        if mt > bt:
            best, bt = p, mt
    return best, bt

def main():
    path, mt = newest()
    if path is None:
        print("no trades dir — starting service")
        subprocess.run(["systemctl", "--user", "restart", "crv-recorder"])
        return
    age = time.time() - mt
    if age > STALE_SECS:
        # double-check: read the last line's timestamp (file may be written
        # with buffered writes)
        try:
            with open(path, "rb") as f:
                f.seek(max(0, os.path.getsize(path) - 512))
                last = f.read().decode("utf-8", "ignore").strip().splitlines()[-1]
            t = json.loads(last)["t"] / 1000
            if time.time() - t < STALE_SECS:
                print(f"OK (mtime stale but last trade {time.time()-t:.0f}s old)")
                return
        except Exception:
            pass
        print(f"STALE {age:.0f}s — restarting crv-recorder (last trade {path})")
        subprocess.run(["systemctl", "--user", "restart", "crv-recorder"])
    else:
        print(f"OK (last write {age:.0f}s ago)")

if __name__ == "__main__":
    main()
