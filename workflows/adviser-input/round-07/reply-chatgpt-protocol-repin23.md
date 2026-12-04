---
adviser: chatgpt
round: 07
artifact: m0-interview-protocol rev-23
cycle: re-pin-23
code-pin: b3314bfd87e43c42b9838b434e2748f0eeca45c2
prompt-commit: 9cc79f189848a332148e2ecc5aca36561a60ca13
verdict: "ACCEPT-WITH-CHANGES (voting)"
date: 2026-12-04
digest: |
  4 P1s (GitHub-vs-5(e) trust contradiction; owner-labor contract; pre-cutover classification conflict; EVIDENCE_REMOTE default) + 3 P2s; recommends rev-24 scope.
---

CHATGPT:
-------------------------------------------------------
I’ve retrieved the rev-23 dispatch and its pinned protocol. The central change is clear: rev-23 does not add an export feature to the frozen broker. It makes journal export an owner-performed host-side procedure, then uses a protected GitHub branch for council retrieval. That is a legitimate way to close the rev-22 attribution defect in principle—but acceptance depends on whether the procedure is sufficiently specified and whether the claimed pin and generator checks hold up independently.

I’m checking the protocol against the frozen runner, and separating what the artifacts demonstrate from what the dispatch merely asserts.# Re-pin-23 review — Round 07 / M0

ACCEPT-WITH-CHANGES
 Wave 0 remains blocked


Rev-23 fixes the specific rev-22 defect that I raised: it no longer claims the frozen broker can export its journal. The protocol explicitly assigns export to the owner, and correctly marks runner-side automation as not implemented.

However, the owner-side procedure introduces new conflicts with the existing trust model and the protocol's human-labor commitments. I cannot give the second voting ACCEPT at this pin.
1. Pin and artifact verification
I independently fetched the pinned GitHub files and checked the relevant blob IDs, commit metadata, script contents, embedded table, and artifact counts.
Check	Result
Code pin b3314bfd…	Verified
Protocol is last commit touching its path at code pin	Verified
Generator blob 1fd8a83b… at code pin	Verified
Claim-table blob 4941d6ae… at table commit	Verified
Claim-table commit changes only the table	Verified
Dispatch commit changes only the prompt	Verified
Prompt's embedded table equals committed table byte-for-byte	Verified
Five frozen scripts match round-07 baseline	Verified
§3.8 architecture slice matches round-07 baseline byte-for-byte	Verified
Test artifact	107 PASS / 0 FAIL / 0 SKIP
Gates artifact	27 / 0

The five script blob IDs match exactly at both pins:
- Runner: 62eb3225…
- Setup: 07527836…
- Revoke: 23bc8314…
- Test suite: acdf3055…
- Gates: d2d34682…
The code pin contains the protocol, generator, proposal, ledger, and three rev-23 run artifacts. The claim table and dispatch prompt were committed separately, as disclosed.

Execution limitation: I re-counted the committed test log and checked the generator source, but did not execute the generator, test suite, or a local Git checkout. The 107/0/0 result is therefore a verified artifact claim, not a test run I independently performed.

Sources: rev-23 protocol, generator, test log, gates log.
2. Blocking findings
P1-1 — GitHub delivery contradicts the stated trust properties
Wave-0 blocking.

This is the most important issue.

The new §3.6(d') step 5(b), lines 568 onward, directs the owner to commit the export and manifest to evidence-m0-exports on the private evidence repository.

But step 5(e), line 589, says:
it never routes through Hermes or any PAT-writable repository.

Those statements conflict with the protocol's own accepted residual:
- §3.6(g) records the owner-accepted read/write-class credential access to the evidence repository.
- §3.7, line 603, explicitly describes that residual as read-and-write access.
- The export is now being committed to that same private evidence repository.
The dedicated branch and force-push/deletion restrictions may reduce the risk, but they do not make the repository non-PAT-writable. The protocol cannot simultaneously use that repository as the export channel and claim the export never passes through a PAT-writable repository.

Required repair: make an explicit trust-model decision.

Either:
1. Retain GitHub as the delivery channel, but amend step 5(e) to acknowledge that the repository is PAT-writable and precisely state what protects the delivered evidence. The protocol should make the full commit SHA, export digest, dispatch digest, and council-side verification the actual integrity controls; or
2. Use a GitHub repository or other channel that is not writable by the accepted agent credential.
I am not rejecting GitHub as a delivery mechanism. I am rejecting the current contradiction about what the mechanism trusts.
P1-2 — Owner-side export breaks the protocol's declared human-labor boundary
Wave-0 blocking.

The owner ruling (b) closes the missing broker capability by transferring the work to the owner. That is a valid attribution change, but it materially changes the process.

Compare:
- Protocol purpose, line 3: the operator contributes judgment, not mechanical labor; “Nothing else typed into a shell, nothing manually assembled.”
- Total expected owner labor, lines 699–700: approximately 20 sentences, one archive fetch, one paste, one challenge answer, the bounded cutover sequence, and five read-back confirmations.
- §8, lines 712 onward: the declared complete list of human keyboard moments.
Now compare the new recurring responsibilities:
- Read the broker's host-side record and refusal files.
- Derive the relevant commit-to-record membership.
- Assemble the export with tar -cJf.
- Calculate its SHA-256, count, and interval span.
- Create and commit the export manifest.
- Commit the export to the dedicated private-repository branch.
- Construct and publish the retention pack to the public repository.
- Perform the external anchoring duty, such as the Rekor publication or owner-held offline record.
These are not judgment-only actions. They are recurring mechanical and evidence-assembly duties at wave close. They are not in §8's complete list or the declared owner-labor total.

This matters particularly because the original Round-07 direction was to avoid assigning large amounts of manual work to human participants and to use an interview-style process.

Required repair: choose one of two paths:
- Explicitly revise the labor contract and §8 to account for these recurring owner actions, including the actual commands, number of interactions, and responsibility at every wave close; or
- Submit the automation as a separately ruled script change, with the necessary tests and a fresh code pin.
The current protocol cannot claim the old labor budget while assigning the owner a new evidence-production workflow.

There is also an operational detail to close here: the runner's durable records live under its configured state root (/opt/m0-broker/state by default), not simply in the evidence-repository worktree. The owner procedure should name the exact source paths and the mechanical method for deriving the export's file list. See the frozen runner.
P1-3 — Pre-cutover classification conflicts with the mixed-state rule
Wave-0 blocking.

The new §3.5 classification, line 439 onward, is otherwise good:
- Anchored = external anchor and verified export.
- Consistency-checked-only = neither.
- Any partial state = UNPROVEN.
But §3.6(d') step 5(e), line 590, says that any pre-cutover wave close must state that the journal channel is absent and its provenance is consistency-checked-only, not anchored.

That blanket instruction does not account for a pre-cutover wave that has an external anchor but no journal export.

Under §3.5, that is a partial state—anchor present, export absent—and therefore UNPROVEN. It cannot be classified as consistency-checked-only.

Required repair: qualify the pre-cutover statement:
- No external anchor and no export: consistency-checked-only.
- External anchor but no export: UNPROVEN; cannot bind wave close.
- Export without external anchor: UNPROVEN; cannot bind wave close.
- Both verified: anchored, subject to the other requirements.
The pre-cutover rule must not override the general mixed-state rule.
P1-4 — Broker evidence remote default does not match the stated repository
Wave-0 blocking unless the required override is explicitly established.

The dispatch's standing Q12 says the private evidence repository is the current HE-toolstack repository.

But the frozen setup script defaults to:

git@github.com:jstevenjacobs/HE-toolstack-evidence.git

That is a different repository from jstevenjacobs/HE-toolstack.

The script permits an EVIDENCE_REMOTE override, but §3.1 does not explicitly require or verify that override. If setup runs without it, the broker will be configured for a different repository from the one rev-23 names for the export branch and council delivery.

Required repair: either align the setup default with the declared repository, or make the required EVIDENCE_REMOTE override explicit in §3.1 and verify the stored remote before cutover. Do not leave this to an assumed environment setting.

Source: broker setup script, line 22.
3. Non-blocking findings
P2-1 — Incorrect protection-contract cross-reference
§3.6(d') step 5(b), line 568, says the dedicated export branch uses the same protection contract as §3.6(f).

But §3.6(f), line 504, is the durability-contract leg of the cutover test. It is not the branch-protection rule.

The force-push/deletion protection language appears in §3.5.

Correct the cross-reference. Also make clear that the protection requirements apply to evidence-m0-exports itself, not merely to the repository in general.
P2-2 — Generator docstring still contains the defect it claims to fix
The beginning of gen_claim_table_repin23.py correctly says the generator ships inside the code pin.

But the end of the module docstring still says:
The generator itself is committed BEFORE the code pin so its own blob can be pinned in the prompt.

That is precisely the false statement the rev-23 changelog and header say has been corrected.

This does not invalidate the generator's current blob, but it is an incomplete documentation repair.
P2-3 — --check does not verify the embedded table itself
The rev-23 --check implementation correctly improves on rev-22:
- It obtains the committed table blob with git rev-parse HEAD:<table>.
- It compares the working-tree hash against that committed blob.
- It verifies that the committed table equals regenerated output.
- It verifies that the prompt advertises the code pin, generator blob, and table blob.
However, it does not compare the table embedded inside the prompt with the committed table.

I independently compared the current prompt's embedded table with the committed table and confirmed they are byte-identical. So this is not a current artifact mismatch. It is a gap in the claimed future-proofing of --check.

Add an assertion that extracts the embedded table from the prompt and compares it byte-for-byte with the committed table.
4. Audit questions
Question	Assessment
Q1 — Is owner export executable with frozen code and no implied broker capability?	Yes in principle. The runner has durable record/refusal files and the protocol assigns export to the owner. The exact host paths and mechanical file-list derivation should be made explicit.
Q2 — Does GitHub delivery preserve every prior trust property?	No, not as written. Step 5(b) and 5(e) conflict with the accepted PAT-writable-repository residual.
Q3 — Any remaining operative broker publication/export/checkpoint attribution?	No material surviving attribution found. Retention-pack and Rekor duties are now owner-performed; the frozen runner's evidence-branch publication remains its implemented duty.
Q4 — Is mixed-state classification closed?	Not fully. The pre-cutover instruction conflicts with the anchor-only UNPROVEN rule.
Q5 — Does generator --check close P2-3?	The committed-blob repair is correct by inspection. I did not execute it. Current embedded table equality was independently verified; the generator does not enforce that equality itself.
Q6 — Does proposal v3 address Claude's A4/A3 content findings?	Yes as proposal text, not implementation. A4 now distinguishes the commit containing each record blob and defines an integrity-conflict halt. A3 adds the council-visible key-registry lifecycle. It remains a separate, unapplied proposal.

5. Companion proposal v3 — separate disposition
The proposal is properly kept outside this protocol vote.

Its two important repairs are present:
- A4: publication SHA is attributed to the commit containing the record blob, not simply the fetched branch head. A byte-different remote record becomes an INTEGRITY CONFLICT and halts rather than silently republishing.
- A3: key rotation and revocation use a council-visible registry with era-based verification and a stated compromise response.
Those are appropriate responses to Claude's re-pin-22 feedback. I consider the proposal materially improved, but I am not approving its implementation. Adoption still requires a new code pin, implementation review, test evidence, and a separate council decision.
6. Recommended rev-24 scope
Keep the five frozen scripts unchanged for the next protocol-only repair, unless the owner chooses to pursue export automation as a separate proposal.
1. Resolve the GitHub/PAT-writable-repository contradiction.
2. Reconcile the owner-side recurring work with the declared labor budget, or choose automation.
3. Fix the pre-cutover classification rule.
4. Align the evidence-repository remote configuration with the stated repository.
5. Correct the §3.6(f) reference and remaining generator docstring.
6. Strengthen --check to verify the prompt's embedded table.
Final decision: ACCEPT-WITH-CHANGES. Vote remains 1/2, not binding. No Wave-0 cutover, destructive operation, or execution authorization follows from this review.

The most important distinction: rev-23 successfully fixes the false broker-export capability from rev-22, but it has not yet demonstrated that the replacement owner-operated process preserves the original trust and low-manual-labor design.

I can turn these findings into a narrowly scoped rev-24 repair checklist with exact protocol locations and acceptance tests.
