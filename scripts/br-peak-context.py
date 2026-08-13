#!/usr/bin/env python3
"""br-peak-context.py — funding, OI, taker, top-pos around the 21:12 UTC peak."""
import json, datetime

def ts_str(ms):
    return datetime.datetime.utcfromtimestamp(ms/1000).strftime("%m-%d %H:%M")

# funding
fund = json.load(open("/home/liebert511/crvusdt/data/br/funding.json"))
print("FUNDING around peak (08-12 12:00 to 08-13 12:00):")
for f in fund:
    t = ts_str(f["fundingTime"])
    if "08-12 12" <= t <= "08-13 12":
        print(f"  {t} UTC: {float(f['fundingRate'])*100:.4f}%")

# OI history
oi = json.load(open("/home/liebert511/crvusdt/data/br/oi-hist.json"))
print("\nOI HISTORY around peak (hourly):")
for o in oi:
    t = ts_str(o["timestamp"])
    if "08-12 18" <= t <= "08-13 08":
        print(f"  {t} UTC: {float(o['sumOpenInterest']):,.0f} BR ({float(o['sumOpenInterestValue']):,.0f} USDT)")

# taker
taker = json.load(open("/home/liebert511/crvusdt/data/br/taker.json"))
print("\nTAKER BUY/SELL around peak (hourly):")
for t in taker:
    ts = ts_str(t["timestamp"])
    if "08-12 18" <= ts <= "08-13 08":
        print(f"  {ts} UTC: {float(t['buySellRatio']):.3f}")

# top trader position
top = json.load(open("/home/liebert511/crvusdt/data/br/top-pos.json"))
print("\nTOP TRADER POSITION RATIO around peak (hourly):")
for t in top:
    ts = ts_str(t["timestamp"])
    if "08-12 18" <= ts <= "08-13 08":
        print(f"  {ts} UTC: {float(t['longShortRatio']):.3f}")

# global L/S
gls = json.load(open("/home/liebert511/crvusdt/data/br/global-ls.json"))
print("\nGLOBAL L/S ACCOUNT RATIO around peak (hourly):")
for g in gls:
    ts = ts_str(g["timestamp"])
    if "08-12 18" <= ts <= "08-13 08":
        print(f"  {ts} UTC: {float(g['longShortRatio']):.3f} (long {float(g['longAccount'])*100:.0f}% / short {float(g['shortAccount'])*100:.0f}%)")
