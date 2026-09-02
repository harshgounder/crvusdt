# PHASE 2 FIX ROUND 5: marginType demo quirk handling (final)

Repo: /home/liebert511/crvusdt. File: scripts/testnet-connector.py.
Keep all 80 tests passing + add the 2 below. No git commit. No em
dashes. No orders in build/test runs.

## LIVE-FOUND ROOT CAUSE (3rd halt in a row, all same cause)

demo-fapi.binance.com /fapi/v1/marginType rejects EVERY encoding with
-1102 (camelCase, lowercase, body-encoded, value CROSS/cross: all
tested by hand with signed requests). The account is ALREADY cross
(verified via positionRisk marginType=cross, leverage=2). The setup
block treats -1102 as a hard ApiError -> consec_errors=3 -> halt.
Net effect: the connector can NEVER pass setup on demo-fapi. This is
an environment quirk, not a code bug.

## FIX

In the setup block: catch ApiError from set_margin_type and treat
-1102 as SOFT-SUCCESS only if the subsequent get_position confirms
marginType == cross (it already does: the check exists in
run_reconcile; in run_live after setup, pos is fetched. Reorder:
fetch pos FIRST, then call set_margin_type, on -1102 verify
pos['marginType'].lower() == 'cross' -> continue silently with a
one-line print 'marginType endpoint quirk (-1102); cross confirmed
via positionRisk'. If positionRisk shows NOT cross -> print error
and exit 1 (account genuinely isolated on demo: operator flips it).
Other codes (-4046 already handled, anything else) still raise.
Remove the marginType error from the consec path entirely (it must
never count toward the 3-error halt).

## TESTS to add

1. mocked set_margin_type raising -1102 + pos marginType=cross ->
   run_live proceeds past setup (no halt, consec unchanged).
2. mocked -1102 + pos marginType=ISOLATED -> exit 1 with the flip
   message.

## ACCEPTANCE

All 82 tests pass fresh. No orders placed. --dry-run unchanged.