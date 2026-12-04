---
adviser: chatgpt
round: 07
cycle: re-pin-22
pin_reviewed: 70e3cccd99358fec085a7e0589ab38a89f661734
source: owner-pasted reply (desktop attachment 'Pasted content (18-2.9 KB)', 2026-12-03; blank-line spacing normalized, wording verbatim)
---


-------------------------------------------------------
Re-pin-22 review — Round 07 / M0
Code pin under review: 70e3cccd99358fec085a7e0589ab38a89f661734

Rev-22 addresses the right two blocking findings from my rev-21 review. The most important improvements are:
1. Pinning the claim-table generator inside the code commit, so the reviewed generator is actually recoverable from the reviewed pin.
2. Replacing the vague journal reference-channel requirement with a defined export, delivery, verification, and failure-disposition procedure.
3. Making the distinction between anchored and consistency-checked-only evidence explicit.
4. Retaining the five frozen scripts and the existing §3.8 architecture.
There is, however, an important issue in the supplied specification: its description of the two wave classifications does not clearly cover partially completed anchoring procedures. That matters because the new procedure has two independent evidence channels: the external branch anchor and the broker-journal export.

I will distinguish defects in the protocol itself from defects in the evidence used to establish that the protocol was correctly generated and pinned.
1. Mechanical pin verification
I independently retrieved the pinned files through the configured GitHub connection and compared their Git blob identifiers.
Core pin checks verified
Check	Result
Code commit	70e3cccd9935... retrieved
Protocol included in code commit	Yes
Generator included in code commit	Yes
Generator blob	Exact match: 48fe8d2d...
Five frozen scripts vs. round-07	All five blob identifiers match
Claim-table blob	Exact match: 1fbe48c2...
Claim-table commit	Changes only the claim-table file
Test log	107 PASS / 0 FAIL / 0 SKIP
Gates log	27 PASS / 0 FAIL

The code commit's changed-file list independently confirms that the protocol, generator, proposal, and three run artifacts are carried together.

This closes the structural defect from rev-21: the generator being reviewed is now actually present in the code pin.

One qualification: I inspected the source and independently checked the GitHub blob identifiers and reported counts. I did not execute the generator or run a local git log/git show verification session. Consequently, I am not claiming to have reproduced the two consecutive generator runs.
2. Blocking finding P1-1 — generator pinning
Closed
The rev-22 correction is sound.

The previous problem was that the dispatch named an earlier generator-history blob, while the table had been produced by a later corrected generator.

Rev-22 changes the arrangement:
- Generator is committed in the code pin.
- Its actual blob is identified.
- The generator obtains its code pin from Git history.
- It asserts that the code pin is the last commit touching the protocol.
- The post-dispatch check verifies the table against a fresh regeneration.
- The dispatch must identify the code pin, generator blob, and table blob.
I verified the actual generator blob matches the claimed identifier.

This is a genuine structural improvement, rather than simply another assertion in the prompt.
Additional generator hygiene issue
I found two things worth repairing in the next cycle.

A. Stale generator documentation

The generator's module docstring says:
The generator itself is committed BEFORE the code pin.

That is false at rev-22. The commit's changed-file list confirms the generator and protocol are in the same commit.

This is a documentation defect, not a functional failure.

B. Claim-table blob verification

In the generator's --check implementation, lines 477–483:
- The committed table is compared with regenerated content.
- The table blob identifier is then calculated using git hash-object CLAIM_TABLE.
That last command hashes the working-tree file, not necessarily the committed file.

The check should instead compare:

git rev-parse HEAD:workflows/adviser-prompts/round-07/claim-table-repin22.md

against the expected table blob.

Otherwise, a modified working-tree file could cause the check to validate a blob that is not the committed table's blob.

The current dispatch's table blob is correct; I independently verified it. This is a future-proofing defect in the generator.

Classification: P2, non-blocking for this vote.
3. Blocking finding P1-2 — the journal export is not implemented
Wave-0 blocking
This is the most important finding in rev-22.

The protocol now specifies what the journal export must contain and how the council must verify it. However, the implementation needed to perform that export does not exist in the frozen runner.

This is confirmed by the companion proposal itself.

In proposal v2, under A2, the owner explicitly states:
The runner has no export path.

The proposal then introduces a new --export-wave operation to implement the required export.

But that proposal is explicitly unapplied.

The distinction is critical:
Requirement	Rev-22 status
Broker exports journal records	Protocol requires it
Broker produces export file outside both repositories	Protocol requires it
Export includes SHA-256, count and interval span	Protocol requires it
Runner implements export operation	Not implemented
Proposal to implement export	Exists, unapplied

Sources: Pinned protocol §3.6(d') · Companion proposal v2.
Why this matters
The protocol's purpose is to avoid requiring the operator to perform mechanical work manually.

It specifically assigns mechanical operations to the broker or council.

Yet the new §3.6(d') step 5(a) requires the broker to create an export that the current broker cannot produce through an implemented operation.

The owner could presumably devise a manual extraction procedure, but that would introduce an unreviewed mechanism and additional operator labor.

I will not assume that an unapplied proposal is an implemented capability.
Required resolution
There are two legitimate paths:
1. Adopt the companion proposal's export functionality, implement it, test it, and submit a new code pin for review.
2. Provide an independently executable, already-supported export mechanism, explicitly documenting its invocation, permissions, output format, and verification.
I favor the first because it keeps the architecture's existing responsibility boundaries intact.

This finding blocks Wave-0 acceptance.
4. Additional finding P2 — delivery and classification need clarification
The new procedure is much better, but there are still two specification gaps.
A. Delivery mechanism
Section 3.6(d') step 5(b) says:
- Owner transfers the export through an out-of-band channel.
- The owner's own machine and council accounts are used.
- The chat paste of the reply is the delivery act.
- The council fetches the export from owner-held storage.
The trust boundary is sensible.

However, the actual transfer mechanism is not defined.

Specify:
- Where the export is stored.
- How the council retrieves it.
- How access is granted to ChatGPT and Grok.
- How the council establishes that it received the complete file.
- Whether uploading the export directly as a council-session attachment is an acceptable alternative.
This should be a short operational procedure, not another architectural redesign.
B. Wave classification has an incomplete-state ambiguity
The new §3.5 defines:
- Anchored wave = external anchor AND verified journal export.
- Consistency-checked-only wave = neither.
But there are four possible combinations:
External anchor	Journal export	Classification
Present	Present	Anchored
Absent	Absent	Consistency-only
Present	Absent	Not explicitly classified
Absent	Present	Not explicitly classified

The protocol does say a failed journal verification is UNPROVEN and must never be silently downgraded. It also says that until all seven gates are verified, no evidence row binds.

Those are good safeguards.

Nevertheless, the classification should explicitly cover the two mixed states. In particular, pre-cutover journal export is unavailable by construction, but an external anchor could still exist.

I suggest defining the rule as:
- Anchored requires both.
- Consistency-checked-only means neither is available and no forgery-resistance claim is made.
- Any partial or failed combination is UNPROVEN and cannot bind an evidence row.
That removes the ambiguity without changing the architecture.

Classification: P2, non-blocking independently, but should be repaired alongside P1-2.
5. Companion proposal v2 — separate review
Promising, not approved
The proposal is substantially better than v1.

I verified that it is actually pinned at the code pin and that the runner remains unchanged.

It also correctly acknowledges the previous proposal's fabricated source anchors rather than trying to defend them.

The six proposed changes are appropriately separated:
Change	Assessment
A1 — Publication-SHA capture	Good
A2 — Wave export	Necessary to close P1-2
A3 — Wave-close signing	Good direction; needs implementation review
A4 — Crash-window recovery	Good direction; one edge case remains
A5 — Regression tests	Appropriate
A6 — Setup changes	Correctly identifies additional owner labor

A4 additional edge case
The recovery procedure says unmatched request IDs fall through to the normal publication path.

It needs to distinguish:
- Record ID absent from remote: potentially safe to publish.
- Record ID present with byte-identical content: recover the publication.
- Record ID present with different content: integrity conflict; halt.
The third case must not be treated as simply unpublished evidence.

Otherwise, an existing conflicting record could be overwritten or produce an ambiguous publication outcome.

This is an advisory finding for the separate implementation review, not an additional blocker in the current protocol vote.

I would retain the proposal as a separate council decision, exactly as the owner intended.
6. What I accept from rev-22
These improvements should carry forward unchanged:
1. §3.6(d') whole-branch-history enumeration and reconciliation.
2. Rejection of author metadata as proof of provenance.
3. The external-anchor independence requirement.
4. Honest disclosure of the PAT's accepted residual permissions.
5. Correct distinction between unattempted write probes and refused write probes.
6. The §3.8 architecture carry.
7. Five frozen scripts remaining byte-identical.
8. Historical defects remaining visible rather than silently rewritten.
9. The generator being pinned at the actual code pin.
I see no reason to reopen the accepted broker architecture.

7. Final council verdict
ChatGPT — re-pin-22
ACCEPT-WITH-CHANGES

Voting status: Not yet 2/2.

Blocking finding

P1-2: The protocol requires a broker-generated journal export, but the frozen runner does not implement that operation. The companion proposal that would implement it remains unapplied.

Closed finding

P1-1: Generator pinning and provenance correction.

Non-blocking findings
- P2-1: Delivery mechanism needs operational specificity.
- P2-2: Mixed wave-classification states need explicit disposition.
- P2-3: Generator working-tree versus committed-table hash check.
- P2-4: Stale generator documentation.
- Separate proposal advisory: A4 conflicting-record recovery.
Authorization

No Wave-0 cutover, destructive operation, or execution authorization is granted.

Recommended next revision: rev-23
I recommend a narrowly scoped revision:
1. Implement the broker-side journal export, or provide an already-implemented equivalent.
2. Add regression tests for export completeness, digest integrity, record-to-commit mapping, and failure behavior.
3. Define the exact council delivery mechanism.
4. Resolve the mixed wave-classification states.
5. Repair the generator's committed-table blob check and stale documentation.
6. Preserve the five frozen scripts' existing architecture unless implementation of the export requires a separately reviewed code change.
7. Keep the runner-signing proposal as a separately ruled implementation proposal if the owner wishes to preserve that separation.
Bottom line: Rev-22 successfully fixes the generator-pinning problem and materially improves the provenance protocol. But it has moved the journal export from an architectural requirement into a written procedure without implementing the operation that makes the procedure possible. That is not a detail I would waive for a security-sensitive evidence boundary.

I recommend rev-23 rather than accepting rev-22 and discovering during cutover that the council cannot obtain the evidence the protocol requires.

