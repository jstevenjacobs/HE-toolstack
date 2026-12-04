GROK:
---------------------------------
Pin reviewed: c1c8d3e208f40e04885fa88d816e98e649e8091f

Sources: protocol §3.8; setup ExecStartPre unit line; test_broker_p0.py (P0-22n/o/p); scripts/qa/run-artifacts/rev13_test_atpin.header. Paper-only.Carry-forward criterion (§3.8 byte-identity)Met at this pin.§3.8 text fetched at c1c8d3e is byte-identical to the wording accepted since rev-3/rev-4 (same limitation statement; claimed slice hash c91a5b83e83c4235 consistent with the chain through 585a115). Architecture, threat bound, and “no second machine / no TPM / no attestation against the owner” are unchanged.Changed set is implementation reliability inside that bound: start-time mirror enforcement (ExecStartPre --verify + run_pass gate), primary-marker read fail-closed, mirror-write residual recorded and proven, honest RUN-MODE. Spot-checks:




























AreaAnchors at pinUnit start-time verifysetup L151 ExecStartPre=… --verify --state-dir … --halt-mirror-dir …; RestartPreventExitStatus=4Runtime unprovisioned gateP0-22n (MIRROR-CONFIG-UNPROVISIONED, rc 4, no dispatch)Primary marker read fail-closedP0-22oMirror-write residual provenP0-22pSuite artifactPASS-COUNT: 86, FAIL-COUNT: 0, SKIP-COUNT: 0, non-root uid 10000No architectural expansion. Residual remains exactly §3.8.VoteACCEPTACCEPT stands at c1c8d3e208f40e04885fa88d816e98e649e8091f.2/2 voting ACCEPT at this pin ⇒ Wave 0 authorized to begin only (§9): owner cutover sequence, §3.6 multi-leg test, C1/C2 prep via broker, zero destructive ops.Wave-0 rulings still need their own evidence pack and 2/2 validation before they bind (§2a). R-4/R-5/R-7 remain recorded exceptions until Wave-3 live evidence. DESIGN-REVIEW §10 HARD STOP untouched. No authorization beyond Wave 0 start.
