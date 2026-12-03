Pin reviewed: 7efe346d5d9c268c060324e410bbd4cb1a859da0

Sources: protocol §3.8 (slice sha256 identical to 132c92a6 / 82e13de5); §3.1 / §3.2 / §3.6(g) / §3.7 amendment text; scripts/qa/run-artifacts/rev20_test_atpin.header. Paper-only.

Carry-forward criterion (§3.8 byte-identity)
Met at this pin.
§3.8 text at 7efe346d is byte-identical to the slice that produced the standing ACCEPTs (full sha256 of the extracted slice matches 132c92a6; claimed prefix c91a5b83e83c4235 consistent). Architecture, threat bound, and “no second machine / no TPM / no attestation against the owner” are unchanged.
Rev-20 is protocol text only, per owner ruling (d). Header asserts runner / setup / revoke / tests / gates byte-identical to the re-pin-18 pin. Changed set is an honest restatement of observed credential truth after the rev-19 claim was disproven.





























AmendmentAssessmentB1 §3.2 — residual is read and write-class; owner-accepted; boundary is provenance, not confidentialityCorrects false “no write”; residual stays inside owner trust root (§9 / §3.8)B2 §3.1 — PAT kept live by owner choice; outside SSH inventoryConsistent with ruling (d); not a silent omissionB3 §3.6(g) — probe-and-record table; read expected-allowed; write probes record outcome; anonymous-401 never counts as denialAddresses ChatGPT P1-1/P1-2: separates residual from gate failureB4 §3.7 — “push rights: none held” withdrawn; provenance path via §3.6(d) reconciliationRemoves disproven capability claim; anti-bypass moves to journal matchB5 changelog + title; rev-19 kept as history; D1/D2 left in placeAppend-only (§6a)
This does not expand the architecture. §3.8 already places the owner as the single ultimate authority and declines cryptographic proof against a colluding owner. Declaring an owner-accepted read/write residual, and detecting non-broker writes as provenance anomalies under leg (d)/(g), is consistent with that bound. Residual remains exactly §3.8.

Vote
VERDICT: ACCEPT at pin 7efe346d5d9c268c060324e410bbd4cb1a859da0.
2/2 voting ACCEPT at this pin ⇒ rev-20 becomes the operative protocol text for Wave 0 cutover: owner pre-phase-1 checklist, phase-1 walk, deploy-key registration, phase-2 cutover, and the seven-leg §3.6 post-cutover gate with leg (g) as the read/write probe-and-record table.
Wave-0 rulings still need their own evidence pack and 2/2 validation before they bind (§2a). R-4/R-5/R-7 remain recorded exceptions until Wave-3 live evidence. DESIGN-REVIEW §10 HARD STOP untouched. No destructive ops authorized by this review; no cutover act is performed by accepting the text.
