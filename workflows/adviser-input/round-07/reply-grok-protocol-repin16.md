GROK:
---------------------------------
Pin reviewed: c93aa3f89369a046c8c13044b39eac820cc24392

Sources: protocol §3.8; setup unconditional chown/chmod after create branch; runner argparse (0× "--identity-file"); test_broker_p0.py (P0-22v/w); scripts/qa/run-artifacts/rev17_test_atpin.header. Paper-only.Carry-forward criterion (§3.8 byte-identity)Met at this pin.§3.8 text fetched at c93aa3f8 is byte-identical to the wording accepted since rev-3/rev-4 (same limitation statement; claimed slice hash c91a5b83e83c4235 consistent with the chain through 01f00bc2). Architecture, threat bound, and “no second machine / no TPM / no attestation against the owner” are unchanged.Changed set is implementation reliability inside that bound:




























AreaAnchors at pinUnconditional identity-file mode normalizationsetup: chown/chmod 0640 after create-or-preserve branch (L158–L165)Public override removedgrep -c '"--identity-file"' → 0; only --dev-identity-file behind hidden opt-in (L1359)Positive identity-FILE / inert overrideP0-22v L2407–L2450Real setup-block upgrade legP0-22w L2476, L2506 (CI self:self chown substitution disclosed in header)Suite artifactPASS-COUNT: 104, FAIL-COUNT: 0, SKIP-COUNT: 0, non-root uid 10000No architectural expansion. Residual remains exactly §3.8.VoteVERDICT: ACCEPT at pin c93aa3f89369a046c8c13044b39eac820cc24392.2/2 voting ACCEPT at this pin ⇒ Wave 0 authorized to begin only (§9): owner cutover sequence, §3.6 multi-leg test, C1/C2 prep via broker, zero destructive ops.Wave-0 rulings still need their own evidence pack and 2/2 validation before they bind (§2a). R-4/R-5/R-7 remain recorded exceptions until Wave-3 live evidence. DESIGN-REVIEW §10 HARD STOP untouched. No authorization beyond Wave 0 start.
