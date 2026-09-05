#!/usr/bin/env python3
"""Download wave-r3 results (both manifests) into research/wave-r3/."""
import json, os, urllib.request

BASE = "https://api.parallel.ai"
KEYS_FILE = "/home/liebert511/Desktop/parallel spams"
OUT = "/home/liebert511/crvusdt/research/wave-r3"
lines = [l.strip() for l in open(KEYS_FILE) if l.strip()]

def get(url, key):
    req = urllib.request.Request(url, method="GET")
    req.add_header("x-api-key", key)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())

total = 0
for mf in ("manifest.json", "manifest-extra.json"):
    p = os.path.join(OUT, mf)
    if not os.path.exists(p):
        continue
    man = json.load(open(p))
    changed = False
    for name, info in man["runs"].items():
        if info.get("done") or not info.get("run_id"):
            continue
        key = lines[info["key_idx"] - 1]
        st = get(f"{BASE}/v1/tasks/runs/{info['run_id']}", key)
        if st.get("status") != "completed":
            print(f"[{name}] {st.get('status')}")
            continue
        res = get(f"{BASE}/v1/tasks/runs/{info['run_id']}/result", key)
        out = res.get("output", {})
        content = out.get("content", "")
        basis = out.get("basis", [])
        cpath = os.path.join(OUT, f"{name}.content.md")
        with open(cpath, "w") as f:
            f.write(content)
        bpath = os.path.join(OUT, f"{name}.basis.json")
        with open(bpath, "w") as f:
            json.dump(basis, f)
        info["done"] = True
        info["chars"] = len(content)
        info["basis_n"] = len(basis) if isinstance(basis, list) else None
        changed = True
        total += 1
        print(f"[{name}] saved {len(content)} chars, basis={info['basis_n']}")
    if changed:
        with open(p, "w") as f:
            json.dump(man, f, indent=2)
print("downloaded:", total)
