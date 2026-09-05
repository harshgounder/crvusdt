# AUDIT r3d-data-contract (muse, 2026-09-05): PASS+NOTE. 11-item MUST-DO for the live fetcher; tape beats doc on the recon rule

> Audit of research/wave-r3/r3d-data-contract.content.md (1,213
> lines, full read) + live fapi probes + recomputation over our
> 614,400 disk rows + code-status pass over greens-fetch.py and
> testnet-connector.py. Auditor: muse. L refs = content file.

## Verdict: PASS+NOTE (core contract verified live; NOTE = doc
## section 10 recon rule MUST be amended before any gate cites it)

## KEY FINDINGS
1. DOC vs TAPE (D6, direct contradiction): doc states
   'open_15 = open of minute 0' (L490). Our full-window recompute:
   naive rule -> 1 open-mismatch / 38,400 buckets (exactly the
   2026-03-01T11:15Z zero-volume case); traded-row rule -> 0
   mismatches. TAPE WINS: greens-fetch.py gate_crosscheck (first/
   last volume>0) is canonical; doc section 10 amended-by-audit.
2. LIVE-REFUTED doc claims: weight boundaries wrong at 100 (real:
   cost 1, doc said 2) and 500 (real 2, doc said 5): conservative
   direction, budgets unaffected; aggTrades 'span < 1 hour' refuted
   (2h span returned rows). Ref hygiene NOTEs: [14] closeTime cite
   is a JS-rendered scrape ('Loading...' basis excerpt): fact TRUE
   on 614,400 disk rows, citation weak; [10]/[22]/[15] URL issues.
3. COMMANDER PREMISE CORRECTED: I injected 'G0 used 26+576 calls':
   WRONG. fetch-state.json: 26 (15m) + 384 (1m) at LIMIT=1500 =
   410. The DOC matched disk exactly; my brief was off. Retracted.
4. OUR CODE DEFECTS surfaced (real, for the G-live fetcher):
   W1 empty page mid-window -> break + write partial as complete
      (greens-fetch :198-200): must hard-fail
   W2 known-map silently absorbs overlapping/duplicate pages
      (:205-209) + sort-at-write (:225): fail on conflicting bytes
   W3 blind 4x linear retry on ANY exception (:106-114): would
      re-hammer 403/418: split by status (429 -> Retry-After pause,
      418 abort, 403 stop, 5xx backoff)
   N1 no endTime bound sent (:104 sends startTime+limit only)
   N2 no rows[0]==cursor / adjacency assertion per page
   N3 headers (used-weight, Retry-After) + per-page SHA-256 dropped
   N4 7-col CSV discards quoteVolume/numTrades/taker fields ->
      doc's trade-count recon IMPOSSIBLE on our disk (store full
      12-field rows or formally waive recon)
   N5 no funding ledger fetch (boundary-bar pessimistic charge)
   N6 no archive checksums/manifest
   NOTE: float@6dp tolerance vs doc's decimal-strict: passes, keep,
   document deviation.
5. VERIFIED-AGREE: closeTime-maturity formula (doc L426 == our
   :92), openTime primary key + grid gate, 899999 rule (0
   violations/614,400), REQUEST_WEIGHT 2400/min + 1200/min +
   300/10s byte-identical live, funding fields + 28800000 spacing,
   TRX missing-kline issue #290 real, t=2.228 df10 constant.
6. Doc lane-gap (not error): signed-endpoint world (positionRisk,
   bookTicker, userTrades, recvWindow, -1102/-2014, demo quirks)
   absent: live loop continues to cite VENUE-CONTRACT-FAPI-DEMO.md
   + connector for those. No contradiction with our -1102 handling.

## DISPOSITION
- G0 historical pull: NOT re-pulled (410 calls, g1-g4 passed,
  traded-rule already canonical in our gates).
- MUST-DO 1-9 above -> folded into the G-LIVE fetcher design
  (the every-quarter-hour 15m bar fetcher in greens-live lane,
  G3): they become acceptance criteria in its brief.
- MUST-DO 10 (limit=499 default, polling limit=2): adopt in the
  live fetcher (our pull-time 1500 stays fine for history).
- Doc section 10: treated as superseded by tape (recorded here;
  content file kept verbatim as evidence per audit policy).