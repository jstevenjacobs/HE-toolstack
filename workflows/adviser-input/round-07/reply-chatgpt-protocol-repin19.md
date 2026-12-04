I’m treating 82e13de52b0ebe9053d493764c73f11ee34b8255 as the voting pin. The central question is whether the rev-19 protocol honestly and adequately bounds the newly disclosed non-SSH GitHub credential, without weakening the previously accepted broker controls or quietly changing the implementation. I’ll distinguish what the pinned artifacts demonstrate from what they merely assert; I have not run the suite or gates.

I found one substantive issue in the new cutover gate: the credential probe’s stated expected result conflicts with the credential behavior already recorded in the ledger. The ledger says the PAT-authenticated Git request changed from 401 to 200, demonstrating authenticated Git read access. But rev-19 §3.6(g) says the evidence-repo Git-protocol endpoints must return 401/403. That wording needs to distinguish read from write: retained read access is the accepted residual risk; PAT write/push must be refused. As written, the new gate is ambiguous and could either reject the known-accepted read capability or fail to test the PAT’s write capability meaningfully.
Verdict: ACCEPT-WITH-CHANGES
Not acceptable for binding at this pin yet.

Review pin: 82e13de52b0ebe9053d493764c73f11ee34b8255

I accept the existing broker architecture and the unchanged implementation. I do not accept the new credential-boundary wording and cutover gate as written. There are two related P1 issues that need resolving before this protocol can safely become operative.
1. Blocking findings
P1-1 — §3.6(g) does not distinguish authenticated read from write
The pre-cutover halt record says:
- The PAT-authenticated API request to the private evidence repository returned 200.
- The Git request changed from 401 to 200 when the credential was supplied.
- The credential's content-write capability was deliberately left unprobed.
Source: ledger, DP-W0-pre-cutover-halt.

But rev-19 §3.6(g) says the evidence-repo Git-protocol endpoints must return 401/403. The rev-19 changelog repeats that expectation. Sources: §3.6(g) · rev-19 changelog.

These statements are not sufficiently precise. A 401 from an unauthenticated request is not evidence that the PAT lacks access. The recorded 401 → 200 is evidence that authentication succeeded for the Git request.

Required correction: Separate the credential's expected read and write outcomes:
Probe	Expected outcome
PAT-authenticated API read	Allowed; record the accepted residual access
PAT-authenticated Git read	Record the observed result; do not treat expected read access as a failure
PAT-authenticated push/write	Refused; any successful write authorization fails the gate
Broker deploy-key write	Successful broker-authored commit, independently fetched by the council

The deploy-key success is already substantially covered by §3.6(d); §3.6(g) should cross-reference that leg rather than leave the relationship implicit.

The test instructions must also distinguish an anonymous 401/403 from a PAT-authenticated 403. Otherwise the test can pass without demonstrating the property it is intended to establish.
P1-2 — PAT write permission is still unproven when cutover begins
The ledger explicitly says:
Content-write capability UNPROVEN and deliberately unprobed.

That is the correct description of the evidence at the pre-cutover halt. However, §3.7 describes Hermes' evidence-repo push rights as “none held,” and the rev-19 prompt describes the deploy key as the broker's only write path.

Those are intended security properties, not yet established facts.

This distinction matters because the owner accepted read access, not write access. A PAT with write access would create a path around the broker's evidence-capture boundary. The admin-gated 403 results do not establish that the PAT lacks repository content-write permission.

The proposed §3.6(g) test is post-cutover. That leaves the write boundary unproven at the moment cutover occurs.

Required correction:
1. Describe PAT write permission as UNPROVEN until verified, not as an established absence.
2. Define a non-mutating way to establish that PAT push/write is denied before permitting broker-mediated evidence-producing work. A push dry-run to a unique disposable ref is one possible approach, provided its non-mutating behavior is verified for this environment.
3. If the permission check fails or cannot be completed, cutover must remain halted. Do not treat the deploy-key success as proof that the PAT lacks write access.
The owner should not have to accept an unverified write-capability risk to implement ruling (b), which accepted the read limitation.
2. Non-blocking findings and carry-forward items
P2-1 — The read-risk justification overstates what append-only means
The §3.2 residual-risk paragraph says that reading the evidence repository “discloses nothing the owner did not author.”

Append-only history, server timestamps, and council reconciliation establish integrity and provenance. They do not establish confidentiality.

The PAT gives the agent read access to the private repository's contents, including whatever evidence and other records are placed there in future. The owner has explicitly accepted that read limitation, so I am not rejecting the decision. I recommend describing it accurately as accepted access to private evidence-repository contents, rather than asserting that the contents cannot disclose anything beyond owner-authored material.

Source: §3.2 residual-risk paragraph.
P2-2 — Make the non-SSH inventory operationally explicit
The new leg correctly recognizes that the SSH fingerprint inventory does not enumerate PATs or other non-SSH credentials.

However, the protocol should make the required non-SSH inventory record unambiguous. For each credential, cutover-verification.txt should record, without exposing the secret:
- Credential class and provider.
- Holder or source, such as environment, file, or Git credential helper.
- Repository/account scope.
- Expected read outcome.
- Expected write outcome.
- Observed results and pass/fail disposition.
This makes “inventory-wide” auditable and makes it harder for an unlisted credential to disappear behind the SSH-only inventory.
P2-3 — Disclosed ledger defect
The stray /usr/bin/bash line is genuinely present at the cited historical pins. I independently checked the exact-line count: one occurrence at 8b9d26f, 9af9325, and the rev-19 plumbing commit.

It interrupts the Markdown ledger table between the rev-18 and rev-18-replies rows. This is a pre-existing defect, not a rev-19 regression.

I agree with not silently deleting historical material. I recommend an append-only correction that restores a readable ledger structure while preserving the original record.

The missing rev-18 protocol changelog row is also properly disclosed. The rev-19 changelog acknowledges the omission, so I do not require retroactive insertion of a fabricated historical entry.

Source: ledger defect disclosure.
P2-4 — Existing setup token-exposure advisory remains open
The scripts are unchanged, so Claude's earlier setup advisory remains applicable:
- The identity token file is initially created before restrictive permissions are applied.
- The token is briefly included in the sentinel-provisioning command line.
Source: broker setup identity provisioning.

This was previously treated as a non-blocking fix-forward item. I am not reopening it as a new implementation blocker for this protocol-only amendment, but it should remain on the tracked risk list.
3. Independent pin and artifact verification
The mechanical/provenance checks are satisfactory.
Check	Independent result
Rev-18 accepted pin → rev-19 code pin	7 commits ahead
Runner blob SHA	Identical
Setup blob SHA	Identical
Revoke-script blob SHA	Identical
Test-suite blob SHA	Identical
Gates blob SHA	Identical
§3.8 slice	Byte-identical; 641 characters
Committed test log	107 PASS / 0 FAIL / 0 SKIP
Gates artifact	27 total / 0 failures
Code pin → generator/claim-table commit	One commit; adds only those two files

The five reviewed implementation files have identical Git blob SHAs at 132c92a6 and 82e13de5. I also independently compared the §3.8 text rather than relying solely on the generator's assertion.

The test log recount is my own count of the committed artifact. I did not execute the test suite, gates, or generator. Further, because the test suite and gates are unchanged from rev-18, their passing results do not validate the new PAT-specific §3.6(g) procedure. That requires the operational evidence described above.

Relevant artifacts:
- Rev-19 protocol
- Test log
- Test header
- Gates log
- Claim-table generator
- Claim table
4. Gate disposition
- Architecture: Accepted. No redesign required.
- Existing broker implementation: Accepted carry-forward; no script changes required for the two P1 protocol corrections.
- Rev-19 protocol: ACCEPT-WITH-CHANGES at 82e13de52b0ebe9053d493764c73f11ee34b8255.
- §3.8: Accepted carry-forward; byte-identical to the previously accepted slice.
- Grok: Its rev-18 ACCEPT is not a rev-19 vote. It must explicitly vote on this exact pin.
- Wave 0: NOT AUTHORIZED under rev-19. The prior rev-18 authorization was followed by the pre-phase-1 halt. The rev-19 protocol needs its own 2/2 ACCEPT before cutover can proceed.
- Wave-0 rulings pack: Still requires its own separate 2/2 validation.
- R-4/R-5/R-7 and DESIGN-REVIEW §10: Existing exceptions and hard stop remain in force.
Bottom line: The owner’s ruling (b) is a reasonable policy choice if the accepted risk is genuinely limited to read access. Rev-19 correctly brings the PAT into the protocol instead of pretending the SSH inventory revokes it. But the protocol must distinguish authenticated read from write, and must not claim the PAT lacks write capability before that has been established. Fix those two points and I would expect a narrow protocol-only re-pin, not another broker implementation cycle.

No owner cutover, C1/C2 preparation, destructive operations, deployment, or ticket execution is authorized by this review.
