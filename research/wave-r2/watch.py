#!/usr/bin/env python3
"""crvusdt wave watcher v2: works on wave-r1 or wave-r2 manifests.
Usage: python3 watch.py <wave-dir>"""
import json, os, sys, time, urllib.request, urllib.error

BASE = "https://api.parallel.ai"
KEYS_FILE = "/home/liebert511/Desktop/parallel spams"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/liebert511/crvusdt/research/wave-r2"
MAN = os.path.join(OUT, "launch-manifest.json")

def key_for(idx):
    return [l.strip() for l in open(KEYS_FILE) if l.strip()][idx - 1]

def get(url, key):
    req = urllib.request.Request(url, method="GET")
    req.add_header("x-api-key", key)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())

def main():
    man = json.load(open(MAN))
    pending = []
    for name, info in man["runs"].items():
        if info.get("done"):
            continue
        rid = info.get("run_id")
        if not rid:
            print(f"[{name}] NO RUN ID: {info}")
            continue
        try:
            st = get(f"{BASE}/v1/tasks/runs/{rid}", key_for(info["key_idx"]))
            status = st.get("status")
        except urllib.error.HTTPError as e:
            print(f"[{name}] status HTTP {e.code}")
            pending.append(name); continue
        if status == "completed":
            res = get(f"{BASE}/v1/tasks/runs/{rid}/result", key_for(info["key_idx"]))
            out = res.get("output", {})
            content = out.get("content", "")
            basis = out.get("basis", [])
            with open(os.path.join(OUT, f"{name}.content.md"), "w") as f:
                f.write(content)
            with open(os.path.join(OUT, f"{name}.basis.json"), "w") as f:
                json.dump(basis, f, indent=2)
            info["done"] = True
            info["chars"] = len(content)
            print(f"[{name}] COMPLETE: {len(content)} chars -> saved")
        elif status == "failed":
            info["done"] = True; info["failed"] = True
            print(f"[{name}] FAILED (free)")
        else:
            print(f"[{name}] {status}")
            pending.append(name)
        time.sleep(1)
    json.dump(man, open(MAN, "w"), indent=2)
    ndone = sum(1 for r in man["runs"].values() if r.get("done") and not r.get("failed"))
    nfail = sum(1 for r in man["runs"].values() if r.get("failed"))
    print(f"\n{ndone} done, {nfail} failed, {len(pending)} pending")
    sys.exit(0) if not pending else sys.exit(1)

if __name__ == "__main__":
    main()
