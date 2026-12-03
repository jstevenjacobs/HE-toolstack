Rev-20 correctly fixes the factual error from rev-19: it no longer claims the PAT is read-only or that the broker deploy key is the only credential with write-class access. It also preserves the owner’s explicit acceptance of that residual risk and keeps the credential secret out of the artifacts.

The remaining review question is narrower but important: does the revised provenance control actually detect every non-broker evidence-repository write, rather than merely verify that a broker-authored commit exists? That determines whether moving the anti-bypass property to §3.6(d) is an adequate replacement for the withdrawn capability restriction.
Verdict: ACCEPT-WITH-CHANGES
Rev-20 is not ready to bind Wave 0.

Voting pin: 7efe346d5d9c268c060324e410bbd4cb1a859da0

The protocol makes the right policy correction: it accurately records the owner-accepted PAT residual rather than pretending the credential is read-only. I accept the owner’s authority to accept that risk. However, the replacement security property—provenance reconciliation—needs a more precise, executable definition. There is also a material mismatch between the claim table and the actual protocol.
1. Blocking findings
P1-1 — The provenance control does not explicitly detect every non-broker commit
Rev-20 moves the anti-bypass property from credential denial to provenance reconciliation. That is a reasonable design direction given ruling (d).

The problem is that the protocol does not define the complete reconciliation operation needed to support its claim.
- §3.6(d) requires the council to fetch a broker-authored evidence commit and verify its author and payload.
- §3.7 says to reconcile every broker-authored evidence commit against the broker journal.
- §3.6(g) then asserts that a write through another credential will lack a broker-journal match and surface as an anomaly.
Those statements do not explicitly require the council to enumerate and reconcile all commits added to the evidence branch. They establish that a broker-authored commit is checked, not that an additional commit from another credential cannot go unnoticed.

This distinction is essential now that the PAT's write-class access is an accepted residual. A Git commit's author and committer fields are not, by themselves, proof of which credential authenticated its push. A PAT holder could create a commit using broker-looking author metadata.

The runner's existing publication path also does not appear to persist an explicit commit SHA in its local request journal: it stages records, commits, pushes, and then marks records published. The protocol therefore needs to explain how the council establishes a complete, independently verifiable mapping between repository commits and broker records.

Sources: §3.6(d)–(g) · §3.7 · runner publication path.

Required correction: Define a full branch-history reconciliation procedure. At minimum:
1. Establish the last council-accepted evidence-branch HEAD as the starting checkpoint.
2. Fetch the complete commit history added since that checkpoint through the current wave-close HEAD.
3. Enumerate every new commit—not just commits whose author appears to be the broker.
4. Reconcile every commit's SHA and changed content against the broker's independently held journal and the wave manifest.
5. Treat every unmatched commit, unexplained changed file, missing record, or incomplete history as a failed gate. Do not allow an unexplained commit to be accepted merely because its author metadata says m0broker.
The protocol should state exactly what journal data supports this comparison and how the council obtains it independently of Hermes and the evidence repository.

This can remain a narrow protocol correction if the existing broker records provide sufficient information. If they do not, the protocol must not claim that the current implementation proves the property.
P1-2 — The generated claim table contradicts the actual rev-20 protocol
This is a concrete accuracy defect, not just a difference in emphasis.

The actual §3.6(g) table says:
credential-authenticated push/write (evidence repo): NOT attempted by any party

It then says an observed non-broker commit is a provenance anomaly, with gate failure if it lacks a broker-journal match.

But the claim table says:
- B3: write probes have an expected outcome of refused, and any successful write fails leg (g).
- B4: the broker contract includes WRITE-PROBE verification.
Those are not the rev-20 protocol's rules. They describe the earlier rev-19 denial-oriented approach that the owner explicitly replaced.

Sources: actual §3.6(g) · claim-table B3/B4.

Required correction: Regenerate the claim table with accurate descriptions:
- Write probes are not attempted.
- The owner accepts the write-class residual.
- A non-broker commit is a provenance anomaly.
- The gate fails when a commit cannot be reconciled to the broker journal—not merely because write authorization exists.
- The broker deploy-key commit is checked through leg (d), not through a separate write-denial test.
The generator should also assert the relevant protocol language, rather than merely emit manually authored descriptions that can drift from the pinned source.
2. Non-blocking findings
P2-1 — The claim table overstates the PAT's effective permissions
B1 says the PAT holds read, write, and admin access at the repository API permission block.

The ledger is more careful: the API response reports push=true and admin=true, but it explicitly says the effective token grant versus the account owner's role is unresolved. The admin-gated probes returned 403, and the owner accepted read-write scope—not a proven effective admin grant.

The protocol's residual-risk paragraph handles this distinction better than B1 does.

Recommendation: Change B1 to say the API permission block reports those fields, while effective evidence-repository write/admin permissions remain unresolved. Preserve the empirical main-repository write evidence and the owner's read-write residual acceptance.

Sources: ledger probe and ruling records · protocol residual-risk paragraph.
P2-2 — Clarify what “expected write outcome” means in the inventory
The inventory requires an expected write outcome, but the table currently uses “NOT attempted” as the expected outcome.

Those are different concepts:
- Whether a probe is performed is an operational decision.
- Whether write access is expected, accepted, or unknown is a credential-risk statement.
I recommend recording the evidence-repository write status as owner-accepted, not independently tested; effective permission unresolved, and separately recording that no write probe is authorized in Wave 0.

That preserves the owner's decision without implying that an unperformed probe established a permission boundary.
P2-3 — The ledger defects remain properly disclosed
I independently verified the rev-20 disclosures as consistent with the prior review:
- The exact whole-line /usr/bin/bash defect remains disclosed.
- The missing rev-18 protocol changelog row remains disclosed rather than fabricated.
- The new correction row preserves the disproven rev-19 claim instead of silently rewriting history.
I have no objection to retaining those historical defects under the stated append-only discipline.
3. Independent pin and artifact verification
The mechanical checks are satisfactory.
Check	Independent result
Code pin	7efe346d5d9c268c060324e410bbd4cb1a859da0
Code pin relative to rev-18 accepted pin	13 commits ahead
Runner blob	Identical to 132c92a6
Setup blob	Identical
Revoke script blob	Identical
Test-suite blob	Identical
Gates blob	Identical
§3.8	Byte-identical; 641 characters
Committed suite log	107 PASS / 0 FAIL / 0 SKIP
Gates artifact	27 PASS / 0 FAIL

I independently compared the five script blob SHAs and the §3.8 text. The protocol itself changed, as expected.

I also independently counted the committed test log. I did not execute the suite, gates, or generator. These results establish artifact consistency and carry-forward evidence; they do not test the new credential-provenance procedure.

Sources: rev-20 test log · test header and disclosures · gates log.
4. Gate disposition
Area	Disposition
Owner ruling (d) and accepted PAT residual	Accepted
Honest read/write/admin uncertainty disclosure	Accepted in protocol; correct claim-table wording
Broker architecture and unchanged implementation	Accepted carry-forward
§3.8 limitation statement	Accepted carry-forward
Full commit-history provenance reconciliation	P1 — correction required
Claim-table B3/B4 accuracy	P1 — correction required
Existing ledger defects	Accepted as disclosed

Wave 0: NOT AUTHORIZED.

This review is not a second voting ACCEPT. Rev-20 requires two voting ACCEPTs at the exact code pin. My verdict is ACCEPT-WITH-CHANGES, so the gate is not met. The prior Grok ACCEPTs at rev-18 and rev-19 do not constitute a rev-20 vote.

The Wave-0 rulings pack still requires its separate 2/2 validation. The existing R-4/R-5/R-7 exceptions and DESIGN-REVIEW §10 HARD STOP remain in force. No owner cutover, C1/C2 preparation, destructive operations, deployment, or ticket execution is authorized.
Bottom line
Rev-20 makes an important improvement: it stops misrepresenting the credential and records the owner's actual risk decision. I do not recommend reopening the architecture or changing the broker implementation merely to force a read-only credential.

But once write-class access is accepted, the provenance control must be stronger and more explicit than “the council fetches a broker-authored commit.” It must account for every commit in the evidence history. And the claim table must describe the actual protocol rather than retain rev-19's withdrawn write-denial language.

I recommend a narrow rev-21 protocol-and-claim-table correction addressing those two findings.
