Pin reviewed: 132c92a63ebd45236debc603941f849bf48790d2

Sources: protocol §3.8 (byte-identical to c93aa3f8); test_broker_p0.py (P0-22x); scripts/qa/run-artifacts/rev18_test_atpin.header. Paper-only.Carry-forward criterion (§3.8 byte-identity)Met at this pin.§3.8 text fetched at 132c92a6 is byte-identical to the wording accepted since rev-3/rev-4 (same limitation statement; claimed slice hash c91a5b83e83c4235). Protocol title remains rev-17 — this cycle is TEST-ONLY. Header and claim table assert runner/setup/protocol/revoke/gates byte-identical to c93aa3f8; changed set is test suite + artifacts only.




















AreaAnchors at pinFlagless production fixed-path positive evidenceP0-22x L2609 (--once rc 0), L2621 (--verify OK), L2638 (foreign-token mismatch halt, zero dispatch)Disclosed substitutionsheader: IDENTITY_FILE_DEFAULT path patched (CI cannot write /etc); real path asserted ABSENT; ownership not fakedSuite artifactPASS-COUNT: 107, FAIL-COUNT: 0, SKIP-COUNT: 0, non-root uid 10000No architectural expansion. Residual remains exactly §3.8.VoteVERDICT: ACCEPT at pin 132c92a63ebd45236debc603941f849bf48790d2.2/2 voting ACCEPT at this pin ⇒ Wave 0 authorized to begin only (§9): owner cutover sequence, §3.6 multi-leg test, C1/C2 prep via broker, zero destructive ops.Wave-0 rulings still need their own evidence pack and 2/2 validation before they bind (§2a). R-4/R-5/R-7 remain recorded exceptions until Wave-3 live evidence. DESIGN-REVIEW §10 HARD STOP untouched. No authorization beyond Wave 0 start.

