#!/usr/bin/env bash
set -uo pipefail

cd /home/liebert511/crvusdt || exit 1

# fix9-m policy: manual paper-tick runs must use --dry-run/--status while cron
# is live (concurrent --live runs risk TOCTOU); --status stays read-only below.
if [ "${1:-}" = "--status" ]; then
    .venv/bin/python scripts/testnet-connector.py --status
    exit $?
fi

# fix9-l test hooks (cron defaults shown; env overrides are used only by tests).
ENGINE_CMD="${PAPER_TICK_ENGINE_CMD:-.venv/bin/python scripts/paper-signal-engine.py}"
CONN_CMD="${PAPER_TICK_CONN_CMD:-.venv/bin/python scripts/testnet-connector.py --live}"
TICK_LOG="${PAPER_TICK_LOG:-data/paper/tick-log.jsonl}"

append_tick_log() {
    # Persist one JSON record per tick: {"ts": ms, "mode": "tick", "lines": [...], "rc": n}.
    # $1 = exit code, $2 = captured output text (stub note when the capture itself failed).
    local _rc="$1" _out="${2:-}"
    mkdir -p "$(dirname "$TICK_LOG")" 2>/dev/null || true
    # Rotate tick log at 5 MB so an error storm cannot fill disk; keep one generation.
    if [ -f "$TICK_LOG" ] && [ "$(stat -c%s "$TICK_LOG")" -gt 5242880 ]; then
        mv -f "$TICK_LOG" "$TICK_LOG.1" 2>/dev/null || true
    fi
    printf '%s' "$_out" | TICK_RC="$_rc" TICK_TS="$(date +%s%3N)" TICK_LOG="$TICK_LOG" python3 -c '
import json, os, sys
raw = sys.stdin.read()
lines = raw.splitlines()
rc = int(os.environ.get("TICK_RC", "-1"))
if not lines and rc != 0:
    lines = ["<connector produced no output>"]
rec = {"ts": int(os.environ.get("TICK_TS", "0")), "mode": "tick", "lines": lines, "rc": rc}
with open(os.environ.get("TICK_LOG", "data/paper/tick-log.jsonl"), "a", encoding="utf-8") as f:
    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
' || true
}

ENG_OUT="$($ENGINE_CMD 2>&1)"
ENG_RC=$?

if [ "$ENG_RC" -ne 0 ]; then
    append_tick_log "$ENG_RC" "$ENG_OUT"
    printf 'ENGINE FETCH FAIL (exit %s)\n' "$ENG_RC"
    printf '%s\n' "$ENG_OUT" | sed -n '1,8p'
    exit 1
fi

CONN_OUT="$($CONN_CMD 2>&1)"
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
    append_tick_log "$CONN_RC" "$CONN_OUT"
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
    append_tick_log "$CONN_RC" "$CONN_OUT"
    exit 0
fi

append_tick_log "$CONN_RC" "$CONN_OUT"
printf 'PAPER TICK SUMMARY\n'
printf 'engine: new_bars_processed=%s signals_fired=%s trades_closed=%s book_entries_created=%s\n' \
    "$NBP" "$SIG" "$TCL" "$BCR"
[ "$CONN_RC" -ne 0 ] && printf 'connector: exit %s\n' "$CONN_RC"
[ "$CONN_DELTA" -gt 0 ] && printf '%s\n' "$CONN_OUT" | grep -e 'Placing delta order' -e 'Placing reduce-only correction' -e 'Placing correction' | sed -n '1,6p'
[ "$HALT" -gt 0 ] && printf '%s\n' "$CONN_OUT" | grep -i 'HALT' | sed -n '1,4p'
exit 0
