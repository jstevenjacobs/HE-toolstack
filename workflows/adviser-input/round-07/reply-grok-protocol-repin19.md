Pin reviewed: 82e13de52b0ebe9053d493764c73f11ee34b8255

Sources: protocol §3.8 (slice sha256 identical to 132c92a6); §3.1 / §3.2 / §3.6 / §3.7 / §8 amendment text; scripts/qa/run-artifacts/rev19_test_atpin.header. Paper-only.

Carry-forward criterion (§3.8 byte-identity)
Met at this pin.
§3.8 text at 82e13de5 is byte-identical to the slice at 132c92a6 (full sha256 of the extracted slice matches; claimed prefix c91a5b83e83c4235 consistent). Architecture, threat bound, and “no second machine / no TPM / no attestation against the owner” are unchanged.
Rev-19 is protocol text only, per owner ruling (b). Header asserts runner / setup / revoke / tests / gates byte-identical to the re-pin-18 pin; suite re-run is the same 107/0/0 artifact family. Changed set does not expand the §3.8 residual — it names a credential class the prior text left outside the SSH inventory.

































AmendmentAssessmentA1 §3.1 — inventory is SSH-only; non-SSH declared separatelyHonest scope correctionA2 §3.2 — PAT retains evidence-repo READ; no write; deploy key sole write pathResidual risk inside owner trust boundary; does not weaken broker execution gateA3 §3.6 leg (g) — post-cutover non-SSH re-probe; incomplete = FAILEDStrengthens bypass detection; any observed WRITE = failed gateA4 §3.7 — push-rights “none held” qualified, re-probedPrevents hiding read-class credential inside a push-rights sentenceA5 §8 — labor count unchanged; extras disclosed as reading, not keystrokesLabor honesty preservedA6 title + changelog; D1/D2 left in placeAppend-only discipline; no silent retroactive repair
No architectural expansion. Residual remains exactly §3.8, with the non-SSH credential class now on the record rather than assumed closed by SSH revocation alone.

Vote
VERDICT: ACCEPT at pin 82e13de52b0ebe9053d493764c73f11ee34b8255.
2/2 voting ACCEPT at this pin ⇒ rev-19 becomes the operative protocol text for Wave 0 cutover: owner pre-phase-1 checklist, phase-1 walk, deploy-key registration, phase-2 cutover, and the seven-leg §3.6 post-cutover gate including leg (g).
Wave-0 rulings still need their own evidence pack and 2/2 validation before they bind (§2a). R-4/R-5/R-7 remain recorded exceptions until Wave-3 live evidence. DESIGN-REVIEW §10 HARD STOP untouched. No destructive ops authorized by this review; no cutover act is performed by accepting the text.
