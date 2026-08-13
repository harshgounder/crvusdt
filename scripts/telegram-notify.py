#!/usr/bin/env python3
"""telegram-notify.py — send a message to the user's Telegram DM.

Reads TELEGRAM_BOT_TOKEN from ~/.hermes/.env. Usage:
  python3 telegram-notify.py "message text"
"""
import os, re, sys, urllib.request, urllib.parse, json

CHAT_ID = "6408901386"

def get_token():
    env_path = os.path.expanduser("~/.hermes/.env")
    for line in open(env_path):
        line = line.strip()
        if line.startswith("TELEGRAM_BOT_TOKEN="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("TELEGRAM_BOT_TOKEN not found in ~/.hermes/.env")

def send(text):
    token = get_token()
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text}).encode()
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.loads(r.read().decode())
    if not body.get("ok"):
        raise SystemExit(f"telegram error: {body}")
    return body["result"]["message_id"]

if __name__ == "__main__":
    msg = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read().strip()
    if not msg:
        raise SystemExit("no message")
    mid = send(msg)
    print(f"sent message_id={mid}")
