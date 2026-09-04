#!/usr/bin/env python3
"""test-zoo-fill-model.py : fix9-d checks for simulate fill_model.

1. Synthetic sanity: tiny series where next_open provably differs from
   same_close. Asserts same_close matches legacy arithmetic computed
   inline, next_open uses the next open, and both apply TP cap, liq
   floor and 2x fee identically.
2. Real parity: run zoo-edge-gate run_cell for candle3 on the real
   1h data and assert the same_close lens equals the committed
   results/oos-zoo/zoo-edge-oos.csv row (tw 0.149066, trades 631).
"""
import csv
import importlib.util
import os
import sys

import numpy as np

SCRIPTS = os.path.dirname(os.path.abspath(__file__))


def load_mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


zoo = load_mod("zoo_fill", f"{SCRIPTS}/strategy-zoo.py")
gate = load_mod("gate_fill", f"{SCRIPTS}/zoo-edge-gate.py")

FEE = 0.0005
TP = 0.10


def check(name, cond):
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}")
    if not cond:
        raise AssertionError(name)


def test_synthetic_long_tp():
    # One long: entry signal at i=1, exit at i=3.
    # close differs from next open so the two lens must differ.
    c = np.array([10.0, 10.0, 10.0, 12.0, 12.0])
    o = np.array([10.0, 10.0, 11.0, 11.0, 12.0])
    el = np.array([False, True, False, False, False])
    es = np.array([False, False, False, False, False])
    xl = np.array([False, False, False, True, False])
    xs = np.array([False, False, False, False, False])

    net_sc, t_sc, w_sc = zoo.simulate(c, el, es, xl, xs)
    net_sc_d, t_sc_d, w_sc_d = zoo.simulate(
        c, el, es, xl, xs, fill_model="same_close", o=o)
    # legacy arithmetic inline (no call into simulate for the expectation)
    r_sc = 12.0 / 10.0 - 1  # 0.20 -> TP cap 0.10
    r_sc = max(r_sc, -1.0)
    r_sc = min(r_sc, TP)
    exp_sc = 1 + r_sc - 2 * FEE
    check("long same_close matches legacy inline", abs(net_sc - exp_sc) < 1e-12)
    check("long default == explicit same_close",
          net_sc == net_sc_d and t_sc == t_sc_d and w_sc == w_sc_d)
    check("long same_close trades/wins", t_sc == 1 and w_sc == 1)

    net_no, t_no, w_no = zoo.simulate(
        c, el, es, xl, xs, fill_model="next_open", o=o)
    # entry o[2]=11, exit o[4]=12
    r_no = 12.0 / 11.0 - 1
    r_no = max(r_no, -1.0)
    r_no = min(r_no, TP)
    exp_no = 1 + r_no - 2 * FEE
    check("long next_open uses next open", abs(net_no - exp_no) < 1e-12)
    check("long lens differ", abs(net_no - net_sc) > 1e-6)
    check("long next_open trades/wins", t_no == 1 and w_no == 1)


def test_synthetic_short_fee():
    # One short: entry at i=1, exit at i=2. TP binds only the next_open leg.
    c = np.array([10.0, 10.0, 9.5, 9.5])
    o = np.array([10.0, 10.0, 10.5, 9.0])
    el = np.array([False, False, False, False])
    es = np.array([False, True, False, False])
    xl = np.array([False, False, False, False])
    xs = np.array([False, False, True, False])

    net_sc, t_sc, w_sc = zoo.simulate(c, el, es, xl, xs)
    r_sc = 10.0 / 9.5 - 1
    r_sc = max(r_sc, -1.0)
    r_sc = min(r_sc, TP)
    exp_sc = 1 + r_sc - 2 * FEE
    check("short same_close matches legacy inline", abs(net_sc - exp_sc) < 1e-12)

    net_no, t_no, w_no = zoo.simulate(
        c, el, es, xl, xs, fill_model="next_open", o=o)
    # entry o[2]=10.5, exit o[3]=9.0
    r_no = 10.5 / 9.0 - 1  # 0.1667 -> TP cap 0.10
    r_no = max(r_no, -1.0)
    r_no = min(r_no, TP)
    exp_no = 1 + r_no - 2 * FEE
    check("short next_open TP cap identical", abs(net_no - exp_no) < 1e-12)
    check("short lens differ", abs(net_no - net_sc) > 1e-6)


def test_synthetic_loss_and_edge():
    # Losing long: fee and floor path, wins == 0 in both lens.
    c = np.array([10.0, 10.0, 9.0, 9.0])
    o = np.array([10.0, 10.0, 9.8, 9.0])
    el = np.array([False, True, False, False])
    es = np.array([False, False, False, False])
    xl = np.array([False, False, True, False])
    xs = np.array([False, False, False, False])
    net_sc, t_sc, w_sc = zoo.simulate(c, el, es, xl, xs)
    r_sc = max(9.0 / 10.0 - 1, -1.0)
    r_sc = min(r_sc, TP)
    check("loss same_close inline", abs(net_sc - (1 + r_sc - 2 * FEE)) < 1e-12)
    check("loss same_close wins==0", w_sc == 0 and t_sc == 1)
    net_no, t_no, w_no = zoo.simulate(
        c, el, es, xl, xs, fill_model="next_open", o=o)
    # entry o[2]=9.8, exit o[3]=9.0
    r_no = min(max(9.0 / 9.8 - 1, -1.0), TP)
    check("loss next_open inline", abs(net_no - (1 + r_no - 2 * FEE)) < 1e-12)
    check("loss next_open wins==0", w_no == 0 and t_no == 1)

    # Entry on the last bar has no next open: trade does not open.
    c2 = np.array([10.0, 10.0, 10.0])
    o2 = np.array([10.0, 10.0, 10.0])
    el2 = np.array([False, False, True])
    es2 = np.array([False, False, False])
    xl2 = np.array([False, False, False])
    xs2 = np.array([False, False, False])
    net_e, t_e, _ = zoo.simulate(
        c2, el2, es2, xl2, xs2, fill_model="next_open", o=o2)
    check("entry OOR skipped", t_e == 0 and net_e == 1.0)

    # Exit on the last bar has no next open: exits at last close.
    xl3 = np.array([False, False, True])
    el3 = np.array([False, True, False])
    net_x, t_x, _ = zoo.simulate(
        c2, el3, es2, xl3, xs2, fill_model="next_open", o=o2)
    r_x = min(max(c2[-1] / o2[2] - 1, -1.0), TP)
    check("exit OOR fills at last close",
          t_x == 1 and abs(net_x - (1 + r_x - 2 * FEE)) < 1e-12)

    # next_open without opens must raise; bad model must raise.
    try:
        zoo.simulate(c, el, es, xl, xs, fill_model="next_open")
        check("next_open without o raises", False)
    except ValueError:
        check("next_open without o raises", True)
    try:
        zoo.simulate(c, el, es, xl, xs, fill_model="bogus", o=o)
        check("bad fill_model raises", False)
    except ValueError:
        check("bad fill_model raises", True)


def test_real_parity():
    data = "/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz"
    committed = "/home/liebert511/crvusdt/results/oos-zoo/zoo-edge-oos.csv"
    with open(committed) as f:
        rows = list(csv.DictReader(f))
    row = [r for r in rows if r["label"] == "candle3"][0]
    exp_tw = float(row["tw_net"])
    exp_tr = int(row["trades"])
    check("committed row is 0.149066/631",
          abs(exp_tw - 0.149066) < 1e-9 and exp_tr == 631)
    ts, o, h, lo, c, v = gate.load_ts(data)
    res = gate.run_cell("candle3", "candle3", "none", ts, o, h, lo, c, v)
    check("parity tw_net to 1e-6", abs(res["agg"] - exp_tw) < 1e-6)
    check("parity trades exact", res["trades"] == exp_tr)
    check("both lens present",
          "agg_next" in res and "trades_next" in res
          and "oos_agg_next" in res and "oos_trades_next" in res)
    print(f"  parity: tw_net={res['agg']:.6f} trades={res['trades']} "
          f"next_tw={res['agg_next']:.6f} next_trades={res['trades_next']}")


if __name__ == "__main__":
    print("synthetic long TP:")
    test_synthetic_long_tp()
    print("synthetic short fee:")
    test_synthetic_short_fee()
    print("synthetic loss and edge:")
    test_synthetic_loss_and_edge()
    print("real parity (candle3, same_close):")
    test_real_parity()
    print("ALL FILL-MODEL CHECKS PASSED")
