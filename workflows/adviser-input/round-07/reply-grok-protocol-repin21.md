Pin reviewed: 056c38d4c633f994db6080f7323223afd2fdb12b

Sources: protocol §3.8 (slice sha256 identical to 132c92a6); §3.6(d') / §3.6(g) / §3.5 anchor-independence text; scripts/qa/run-artifacts/rev21_test_atpin.header. Paper-only.Carry-forward criterion (§3.8 byte-identity)Met at this pin.§3.8 text at 056c38d4 is byte-identical to the slice that produced the standing ACCEPTs (full sha256 of the extracted slice matches 132c92a6; claimed prefix c91a5b83e83c4235 consistent). Architecture, threat bound, and “no second machine / no TPM / no attestation against the owner” are unchanged.Rev-21 is protocol text only, per owner ruling (e). Header asserts the five frozen scripts byte-identical to the re-pin-18 / rev-20 pins. The companion runner-signing proposal is present as PROPOSAL ONLY and is outside this vote.




























AmendmentAssessment§3.6(d') full branch-history reconciliationCloses ChatGPT P1-1: whole-interval rev-list, ancestry check, content→journal mapping, fail-loud, no author-metadata waiverLeg (d) requires (d')Not limited to broker-authored commits§3.6(g) anti-bypass + UNPROVEN by construction until (d') + §3.5 anchor executeHonest about current unproven state; does not claim a closed property§3.5 anchor-independenceAgent-accessible retention pack cannot anchor against the residual; operative anchor is owner-held external recordClaim-table derivation from pinned cellsAddresses P1-2 drift risk; generator asserts protocol languageThis strengthens council obligations without expanding architecture. Residual remains exactly §3.8: owner is the trust root; the protocol declines cryptographic proof against a colluding owner; non-broker writes surface as provenance anomalies when (d') and the external anchor actually run.VoteVERDICT: ACCEPT at pin 056c38d4c633f994db6080f7323223afd2fdb12b.2/2 voting ACCEPT at this pin ⇒ rev-21 becomes the operative protocol text for Wave 0 cutover, with §3.6(d') and the §3.5 anchor-independence clause live as council obligations at cutover verification and every wave close.The companion script-change proposal is not bound by this vote; it requires a separate council decision and a new code pin if adopted. Wave-0 rulings still need their own evidence pack and 2/2 validation before they bind (§2a). R-4/R-5/R-7 remain recorded exceptions until Wave-3 live evidence. DESIGN-REVIEW §10 HARD STOP untouched. No destructive ops authorized by this review; no cutover act is performed by accepting the text.
