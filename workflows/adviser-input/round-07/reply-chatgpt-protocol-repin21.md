Re-pin-21 review — Round 07 / M0
Voting verdict: ACCEPT-WITH-CHANGES
 No destructive-action authorization


Code pin reviewed: 056c38d4c633f994db6080f7323223afd2fdb12b

Initial assessment: Rev-21 makes substantial progress on the two blocking findings from my rev-20 review. In particular, it addresses whole-branch-history reconciliation and removes the hand-authored claim-table descriptions that previously allowed protocol/table drift.

However, I do not consider the provenance problem fully closed merely because the protocol now requires an external anchor. The actual independence, availability, and verification of that anchor must be established operationally. I am examining that distinction as a voting issue, not treating the generator's assertions or passing tests as proof of an independently executed security control.

The review is limited to the pinned artifacts. Acceptance of the protocol would not authorize cutover or execution of Wave 0.
1. Blocking finding P1-1 — rev-21 generator does not match the protocol
Wave-0 blocking
This is a concrete defect in the P1-2 repair, not a theoretical concern.

The generator's dprime_steps() function at gen_claim_table_repin21.py lines 154–176 requires these five headings, in order:
1. Checkpoint.
2. Enumerate the whole interval.
3. Reconcile each commit.
4. Fail loud.
5. Council obtains the journal.
However, the actual pinned protocol uses a different fifth heading:

5. Reference-channel requirement.

This is confirmed directly in the pinned protocol's §3.6(d'). 
GitHub+1


The discrepancy matters because the generator explicitly aborts when a required heading is absent.

Yet the embedded claim table reports successful extraction and describes the fifth step as the council obtaining an owner-transcribed external record. 
GitHub+1


Conclusion: The supplied generator and supplied protocol cannot both have produced the claimed successful generation through the advertised execution path.

This directly undermines the central assurance of the rev-21 P1-2 repair: that the claim table is mechanically derived from the exact pinned protocol and that drift causes generation to fail.

Required repair:
- Correct the generator's fifth-step assertion to match the actual protocol.
- Derive the fifth-step description from the actual protocol rather than inserting a manually authored summary.
- Run the corrected generator against the exact code pin.
- Provide the resulting output and demonstrate two consecutive byte-identical runs.
I would not accept the claim-table provenance assurance until this is repaired.
2. Blocking finding P1-2 — the independent journal reference channel remains incomplete
Wave-0 blocking
Rev-21 correctly recognizes that the retention pack in the public repository cannot serve as an independent anchor when the accepted credential residual includes write-class access to that repository.

The new §3.5 clause is a meaningful improvement:
- The owner records the evidence-branch HEAD SHA and retention-pack digest externally.
- Rekor is an option where supported.
- An offline owner-held ledger is the alternative.
- Without an external anchor, evidence is explicitly consistency-checked-only and NOT anchored.
I agree with this correction. 
GitHub+1


However, there is still a gap between anchoring the evidence branch and independently obtaining the broker journal.

Consider the actual requirements:
- §3.6(d') step 3 requires reconciling each commit against broker journal content.
- Step 5 requires the journal data to reach the council through a channel the accepted residual cannot rewrite.
- §3.5 anchors the evidence HEAD and retention-pack digest.
- The companion proposal explicitly confirms that journal.jsonl is host-side, outside both repositories, and that the runner currently does not persist the pushed commit SHA in that journal. 
  GitHub+2
The missing operational detail is:

How does the council obtain and authenticate the actual host-side journal, independently of the owner and the agent-accessible repositories?

The generator's claim-table description says the council obtains the journal through an owner-transcribed external record. But the protocol's operative §3.6(d') does not adequately specify that transfer and verification mechanism.

An externally recorded HEAD SHA and retention-pack digest establish a reference to particular repository content. They do not, by themselves, establish the authenticity or completeness of a separately held journal.

Required repair:
1. Specify the exact journal export and delivery procedure.
2. Identify the channel and its trust properties.
3. Specify how the council verifies journal completeness and integrity.
4. Define the failure disposition if the journal cannot be independently obtained.
5. Ensure the procedure works without trusting Hermes or a PAT-writable repository.
The proposal's host-side signing approach could help, but it is not implemented and must not be treated as an existing control.
3. What rev-21 successfully fixes
There is meaningful progress worth preserving.
Previous finding	Rev-21 assessment
P1-1: incomplete branch-history reconciliation	Substantively addressed in protocol; operational proof still pending
P1-2: hand-authored claim-table descriptions	Intended repair is sound, but generator defect remains
P2-1: PAT permissions overstated	Corrected
P2-2: write probes described inaccurately	Corrected

Full branch-history reconciliation
The new §3.6(d') is substantially better than the previous implementation.

It requires:
- A council-accepted checkpoint.
- Enumeration of every commit using git rev-list.
- An ancestry check using git merge-base --is-ancestor.
- Per-commit content reconciliation.
- Failure on unmatched commits, unexplained files, missing records, or history gaps.
Importantly, it explicitly rejects author metadata as proof of broker provenance. 
GitHub+1


I consider this the correct architectural response to my previous P1-1.

The remaining issue is execution and independent journal verification, not the basic design of whole-interval enumeration.
PAT disclosure and write-probe language
The revised header is appropriately candid.

It distinguishes:
- Owner-view permissions from the effective token grant.
- Demonstrated write capability on the control repository from unresolved evidence-repository permissions.
- Owner-accepted residual access from independently tested access.
- A probe that was not attempted from a probe expected to be refused.
This is an important improvement. No one should interpret the absence of a write probe as evidence that write access is denied. 
GitHub+1


The owner-accepted residual remains a genuine security limitation. Rev-21 does not eliminate it; it proposes a stronger way to detect its exploitation.
Test and gate evidence
The published artifacts report:
107/107
Broker tests passing
0 failures, 0 skips

27/27
Design gates passing
0 failures


The test log and gates log support those reported results. 
GitHub+1


I accept these as reported test evidence, not as proof that the new protocol-level reconciliation and external-anchor procedures have been executed. Those are separate obligations.
4. Companion script-change proposal — separate decision
The proposal is correctly identified as unapplied and outside this voting decision. I agree with the owner's decision to separate it from protocol-only rev-21. 
GitHub


The proposed additions are directionally correct:
- Persist the evidence commit SHA in the host-side journal.
- Provide a host-key-signed wave-close digest.
- Allow the council to verify the publication SHA, record-set digest, and journal reference.
However, I see one issue that should be addressed before approving that proposal.

Publication crash window: The proposed sequence is:
1. Successfully push the evidence commit.
2. Run git rev-parse HEAD.
3. Append the publication record to the journal.
What happens if the process crashes after step 1 but before step 3?

The evidence is published, but its SHA is absent from the journal. The proposal needs an explicit recovery mechanism that reconstructs and verifies this publication event without executing the underlying operation again.

The proposal already recognizes the need for regression coverage, but should explicitly test this crash window. 
GitHub


I recommend retaining this as a finding for the separate proposal review, not expanding the current protocol vote to include script changes.
5. Previously disclosed defects
I agree with retaining the two historical defects in the claim table rather than silently modifying the append-only ledger:
- The stray /usr/bin/bash line in the ledger.
- The missing rev-18 protocol changelog entry.
Neither is a new rev-21 regression. They should remain visible historical defects. 
GitHub

6. Required changes before acceptance
ID	Finding	Priority	Wave-0 blocking
P1-1	Generator's fifth-step assertion contradicts the pinned protocol	P1	Yes
P1-2	Independent journal acquisition and authentication remain underspecified	P1	Yes
P2-1	Companion proposal needs publication-crash recovery coverage	Advisory for separate proposal	No, for this vote

What I need in the next revision
I recommend a narrowly scoped rev-22:
1. Repair the generator/protocol heading mismatch.
2. Make the fifth claim-table step genuinely derived from the protocol.
3. Define the independent journal delivery and verification procedure.
4. Explicitly distinguish an externally anchored wave from a consistency-checked-only wave.
5. Preserve the existing five frozen scripts and §3.8 architecture slice.
6. Regenerate the claim table and provide reproducible generator output.
7. Do not implement the companion script proposal in this revision.
7. Final council verdict
ChatGPT — rev-21
ACCEPT-WITH-CHANGES

Voting status: 1/2 remains the relevant previous state.

I am not providing the second ACCEPT at this pin.

Blocking findings: P1-1 and P1-2 above.

Accepted improvements: Whole-branch enumeration design, honest PAT disclosure, corrected write-probe semantics, explicit UNPROVEN status, and external-anchor independence requirement.

Authorization: None. No Wave-0 cutover, destructive operation, or execution authorization is granted.

Bottom line: Rev-21 is architecturally closer to an acceptable protocol than rev-20. The owner addressed the right problems and made meaningful improvements. But the generator's own fail-loud mechanism currently contradicts the pinned protocol, and the independent journal channel still lacks an executable specification. Both are fixable without redesigning the broker.

I recommend rev-22 as a targeted repair, preserving the accepted architecture and avoiding another unnecessary script-change cycle.

Review basis: Pinned raw artifacts at the specified commits, including the protocol, runner, test artifacts, gates, generator, claim table, and companion proposal. I have not independently executed the test suite or reproduced the Git commit/hash comparisons locally; the reported test results are distinguished from my direct source inspection.
