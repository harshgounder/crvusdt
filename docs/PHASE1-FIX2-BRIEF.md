# FIX ROUND 2: migration safety, one bug

Repo: /home/liebert511/crvusdt. Files: scripts/paper-signal-engine.py
(+ test file only if a test changes). Nothing else. No git commit.
No em dashes.

## BUG 4 (found by reviewer in YOUR schema migration)

load_state() schema<2 migration does: pos['entry_ot'] = pos['entry_idx']
That copies ARRAY INDICES into a field that now means "bar open time
in ms". Live evidence: all 11 legacy positions carried entry_ot values
of 7..493 (array indices), which makes TIME-STOP math
((ot[i]-entry_ot)//3600000 >= 24) fire on the first processed bar.

FIX:
- In the schema<2 migration, do NOT fabricate entry_ot from entry_idx.
  Instead DROP every legacy position (del) and emit a warning to
  stderr: "migration: dropped N legacy positions (entry_idx-era state
  cannot be trusted for time-stop math)". Book data is untouched.
- schema stays 2 after migration. Keep everything else.
- Update test_state_idempotency to also cover: loading a legacy
  schema-1 state with entry_idx positions yields schema 2, zero
  positions, and a warning string captured on stderr.
- After fixing, DELETE the stale data/paper/ directory if it exists
  (the tester will regenerate it fresh on the next run; the buggy-era
  book has been archived by the reviewer at data/paper-buggy-era-0902/
  and must not be merged or reused).

## THEN, in order:

1. .venv/bin/python scripts/test-paper-signal-engine.py (all 8 tests
   pass: 7 existing + the extended idempotency test)
2. .venv/bin/python scripts/paper-signal-engine.py (fresh real run;
   expect a fresh backlog build: ~500 bars, entries+exits logged,
   11-ish open positions with entry_ot = REAL timestamps > 1e11)
3. .venv/bin/python scripts/paper-signal-engine.py (second run: 0 new
   bars, 0 duplicates)
4. Print: test verdicts, run stats, and the entry_ot values of the
   first 3 positions in state.json (must be > 1e11).