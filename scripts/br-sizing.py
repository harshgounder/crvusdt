#!/usr/bin/env python3
"""br-sizing.py — $15 account position sizing on BRUSDT with real contract specs.
minNotional $5, minQty 1 BR, tick 0.00001, PERCENT_PRICE +/-15%."""
import numpy as np

ACCT = 15.0
FEE = 0.001  # 0.1% RT taker
PRICE = 0.2307

print("=" * 60)
print("BRUSDT $15 ACCOUNT SIZING (real contract specs)")
print("=" * 60)

# leverage ladder
for lev in [1, 2, 3, 5, 10, 20]:
    notional = ACCT * lev
    qty = int(notional / PRICE)  # minQty 1, stepSize 1
    if qty < 1:
        qty = 1
    notional = qty * PRICE
    if notional < 5:
        print(f"  {lev:>2}x: qty {qty} BR = ${notional:.2f} notional (BELOW $5 min)")
        continue
    margin = notional / lev
    liq = 1 / lev - 0.005  # approx maint margin 0.5%
    fee = notional * FEE
    print(f"  {lev:>2}x: qty {qty} BR = ${notional:.2f} notional | margin ${margin:.2f} | "
          f"liq at -{liq*100:.1f}% | fee ${fee:.2f} ({fee/ACCT*100:.1f}% of acct)")

print()
print("FEE IMPACT at 5x:")
notional = 5 * ACCT
qty = int(notional / PRICE)
notional = qty * PRICE
fee = notional * FEE
print(f"  qty {qty} BR, notional ${notional:.2f}, fee ${fee:.2f}")
print(f"  need price move of {fee/notional*100:.3f}% just to break even")

print()
print("TARGET PNL at 5x (qty 325 BR):")
for move in [0.05, 0.10, 0.15, 0.20, 0.25]:
    pnl = qty * PRICE * move - fee
    print(f"  {move*100:.0f}% move: ${pnl:.2f} ({pnl/ACCT*100:.0f}% of acct)")

print()
print("STOP LOSS at 5x:")
for stop in [0.05, 0.08, 0.10]:
    loss = qty * PRICE * stop + fee
    print(f"  {stop*100:.0f}% stop: -${loss:.2f} ({loss/ACCT*100:.0f}% of acct)")
