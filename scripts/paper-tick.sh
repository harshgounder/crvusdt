#!/usr/bin/env bash
set -uo pipefail

cd /home/liebert511/crvusdt || exit 1

ENG_OUT="$(.venv/bin/python scripts/paper-signal-engine.py 2>&1)"
ENG_RC=$?

if [ "$ENG_RC" -ne 0 ]; then
    printf 'ENGINE FETCH FAIL (exit %s)\n' "$ENG_RC"
    printf '%s\n' "$ENG_OUT" | sed -n '1,8p'
    exit 1
fi

CONN_OUT="$(.venv/bin/python scripts/testnet-connector.py --live 2>&1)"
CONN_RC=$?

NBP="$(printf '%s\n' "$ENG_OUT" | sed -n 's/.*new_bars_processed=\([0-9][0-9]*\).*/\1/p' | head -1)"
NBP="${NBP:-0}"
SIG="$(printf '%s\n' "$ENG_OUT" | sed -n 's/.*signals_fired=\([0-9][0-9]*\).*/\1/p' | head -1)"
SIG="${SIG:-0}"
TCL="$(printf '%s\n' "$ENG_OUT" | sed -n 's/.*trades_closed=\([0-9][0-9]*\).*/\1/p' | head -1)"
TCL="${TCL:-0}"
BCR="$(printf '%s\n' "$ENG_OUT" | sed -n 's/.*book_entries_created=\([0-9][0-9]*\).*/\1/p' | head -1)"
BCR="${BCR:-0}"

CONN_DELTA="$(printf '%s\n' "$CONN_OUT" | grep -c -e 'Placing delta order' -e 'Placing reduce-only correction' -e 'Placing correction')"

if [ "$CONN_RC" -eq 2 ]; then
    printf '=== RECONCILE-NEEDED ===\n'
    printf '%s\n' "$CONN_OUT" | grep 'RECONCILE' | sed -n '1,4p'
    printf 'exit code 2 (drift over limit)\n'
    exit 2
fi

HALT="$(printf '%s\n' "$CONN_OUT" | grep -ci 'HALT\|HALTED:')"

NOOP=1
[ "$NBP" -ne 0 ] && NOOP=0
[ "$SIG" -ne 0 ] && NOOP=0
[ "$TCL" -ne 0 ] && NOOP=0
[ "$BCR" -ne 0 ] && NOOP=0
[ "$CONN_DELTA" -gt 0 ] && NOOP=0
[ "$CONN_RC" -ne 0 ] && NOOP=0
[ "$HALT" -gt 0 ] && NOOP=0

if [ "$NOOP" -eq 1 ]; then
    exit 0
fi

printf 'PAPER TICK SUMMARY\n'
printf 'engine: new_bars_processed=%s signals_fired=%s trades_closed=%s book_entries_created=%s\n' \
    "$NBP" "$SIG" "$TCL" "$BCR"
[ "$CONN_RC" -ne 0 ] && printf 'connector: exit %s\n' "$CONN_RC"
[ "$CONN_DELTA" -gt 0 ] && printf '%s\n' "$CONN_OUT" | grep -e 'Placing delta order' -e 'Placing reduce-only correction' -e 'Placing correction' | sed -n '1,6p'
[ "$HALT" -gt 0 ] && printf '%s\n' "$CONN_OUT" | grep -i 'HALT' | sed -n '1,4p'
exit 0
