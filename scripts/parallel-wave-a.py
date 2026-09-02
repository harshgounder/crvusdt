#!/usr/bin/env python3
"""parallel-wave-a: fire the Wave A deep-research run through parallel.ai
with the CORRECTED api shape (x-api-key header, processor base/pro,
search_queries array). Reads keys newest-first from ~/Desktop/parallel spams,
skips dead, rotates on failure. Writes landing to ~/crvusdt/research/wave-a/.
"""
import json, os, sys, time, urllib.request, urllib.error

KEYFILE = "/home/liebert511/Desktop/parallel spams"
OUTDIR = "/home/liebert511/crvusdt/research/wave-a"
BRIEF = "/home/liebert511/crvusdt/WAVE-A-BRIEF.md"
API = "https://api.parallel.ai/v1beta"

def load_keys():
    lines = [l.strip() for l in open(KEYFILE) if l.strip()]
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_")
    cands = [l for l in lines if len(l) >= 30 and all(c in allowed for c in l)]
    # newest first
    return list(reversed(cands))

def post(path, key, payload, timeout=120):
    req = urllib.request.Request(
        f"{API}{path}", data=json.dumps(payload).encode(),
        headers={"x-api-key": key, "Content-Type": "application/json"}, method="POST")
    return urllib.request.urlopen(req, timeout=timeout)

def main():
    os.makedirs(OUTDIR, exist_ok=True)
    brief = open(BRIEF).read()
    keys = load_keys()
    print(f"keys loaded: {len(keys)} (newest first)")
    # 1. create task
    task_id = None
    for k in keys:
        try:
            r = post("/tasks/runs", k, {
                "input": brief,
                "processor": "pro",
            }, timeout=60)
            data = json.load(r)
            task_id = data.get("run_id")
            print(f"task created with key ...{k[-6:]}: {json.dumps(data)[:200]}")
            break
        except urllib.error.HTTPError as e:
            body = e.read()[:160].decode(errors="replace")
            print(f"key ...{k[-6:]} -> HTTP {e.code} {body}")
        except Exception as e:
            print(f"key ...{k[-6:]} -> NET {type(e).__name__}: {e}")
        time.sleep(1)
    if not task_id:
        print("FAILED: no key could create a task"); sys.exit(1)
    with open(f"{OUTDIR}/task-id.txt", "w") as f:
        f.write(task_id)
    print(f"WAVE A FIRED: {task_id}")
    print(f"poll: GET {API}/tasks/runs/{task_id} with x-api-key")

if __name__ == "__main__":
    main()