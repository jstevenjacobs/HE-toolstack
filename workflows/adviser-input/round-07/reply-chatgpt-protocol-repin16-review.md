CHATGPT:
---------------------------------
I’m reviewing rev-17 at code/review pin c93aa3f89369a046c8c13044b39eac820cc24392, using the pinned runner, setup script, protocol, tests, and committed artifacts—not treating the prompt’s repair summary as proof.

The two main rev-16 blockers appear to have been addressed in the source: setup now normalizes the identity file’s ownership and mode after the create-or-preserve branch, and production identity-file selection is fixed to /etc/m0-broker.env, with the alternate path behind the development opt-in. I’m checking the remaining trust boundaries, test semantics, and claim-table provenance before deciding whether those repairs are sufficient.
VERDICT: ACCEPT-WITH-CHANGES
Full review pin: c93aa3f89369a046c8c13044b39eac820cc24392

Rev-17 is a substantial improvement. The two implementation changes from my rev-16 review are present, the prior claim-table issue is corrected, and I found no reason to reopen the accepted architecture. However, one required part of my previous P1-2 repair is not actually demonstrated by the new tests.
Findings
P1 — Positive identity-file tests do not exercise the production identity path
The production code now defaults to the fixed path:
- IDENTITY_FILE_DEFAULT = "/etc/m0-broker.env"
- An alternate identity-file path is selected only when dev_allow_unprovisioned_identity is true.
That is the right implementation direction. See runner identity loader, lines 99–132.

The problem is in the evidence.

P0-22v's positive tests (v1 and v2) call run_broker() without no_dev=True. The harness therefore injects --dev-allow-unprovisioned-identity by default. They also provide M0_RUNNER_DEV_IDENTITY_FILE, which the loader honors specifically because that development flag is active.

See:
- Test harness and default dev flag, lines 245–265
- P0-22v positive tests, lines 2407–2435
- Development-only path selection, lines 117–124
Consequently, these tests prove that the loader can read an identity file through its development-only alternate-path mechanism. They do not prove that a flagless production --once and --verify successfully read the actual fixed /etc/m0-broker.env source.

P0-22v's v4 and v5 do use no_dev=True, and they provide useful evidence that the alternate path is ignored without the development opt-in. But those are negative/inertness tests, not positive production-path tests.

Required repair:

Add positive production-mode tests for both --once and --verify that exercise the fixed configured identity source with M0_MIRROR_IDENTITY absent and a matching sentinel. The tests must not activate the development opt-in or use M0_RUNNER_DEV_IDENTITY_FILE.

This is the remaining portion of my previous P1-2 requirement. The implementation appears correct by inspection, but the requested production-path evidence is missing.
P2 — P0-22w does not verify the ownership transition
The unconditional normalization is correctly located after the create-or-preserve branch:

Setup normalization, lines 158–165

P0-22w executes the extracted setup block against a 0600 file and verifies the 0640 result, token preservation, and idempotence. That is meaningful evidence.

However, the test substitutes the chown root: operation with a self-ownership operation because the test runs as a non-root user. The artifact header discloses this accurately. As a result, the test does not verify that the real setup operation leaves the file owned by root and readable through the broker group.

 P0-22w implementation

I do not consider this a demonstrated implementation defect: the actual setup command is correct by inspection. I would nevertheless add a privileged integration assertion for owner/group and broker readability when practical.
What passed this review
Area	Assessment
Unconditional identity-file permission normalization	Fixed in setup; mode/upgrade behavior tested
Production-selectable --identity-file override	Removed; alternate path is dev-gated
P0-22u claim accuracy	Corrected; all six legs now use production-mode invocations
Invalid UTF-8 handling	Rev-16 handling remains in both sentinel-read paths
Unit dev-flag exposure	No dev flag in the setup script or unit invocation
Protocol §3.8	Carry-forward is asserted byte-identical by the committed generator
Architecture / threat boundary	No architectural change identified

The protocol also documents the explicit environment-token fallback: when the identity file is absent, an explicitly exported M0_MIRROR_IDENTITY is honored; when the file exists but is unreadable or tokenless, it is authoritative and the runner fails closed. That is consistent with the stated Claude NB2 disposition.

Protocol §3.3
Pin and artifact verification
I independently checked the commit relationships:
- Rev-16 pin 01f00bc2 to rev-17 pin c93aa3f8: five commits ahead.
- Rev-17 pin to claim-table commit aea00449: one commit, adding the generator and claim table.
- Claim-table commit to ledger/prompt commit 859d3a8b: three commits, adding the prompt and updating the ledger.
- The post-code-pin changes are confined to generator, claim table, prompt, and ledger plumbing. The reviewed code and artifacts are not changed after the declared code pin.
I independently recounted the committed suite log:
104 PASS
0 FAIL
0 SKIP

The committed gates artifact reports 27 total, 0 failures.

The run header correctly describes the evidence as a suite executed in the working tree whose bytes became the code pin, with the generator recounting the committed log rather than executing a fresh suite run. I did not run the suite, gates, or generator; this was a paper-only review.
Gate disposition
- Architecture: Accepted. The rev-17 changes remain within the previously accepted single-host trust boundary.
- Implementation: Not yet eligible for standing ACCEPT. The production fixed-path positive-test gap remains.
- Grok carry-forward: §3.8 remains byte-identical according to the pinned generator's assertion; Grok's re-assertion at this pin remains a separate vote.
- Wave 0: NOT authorized. The required 2/2 voting-member ACCEPT at the same pin has not been established.
- Wave-0 rulings pack: Still requires its own evidence pack and separate 2/2 validation.
- R-4/R-5/R-7: Remain recorded exceptions pending Wave-3 live evidence.
- DESIGN-REVIEW §10: HARD STOP remains in force.
No owner cutover, C1/C2 preparation, destructive operations, deployment, or ticket execution is authorized by this review.

Bottom line: Rev-17 fixes the actual setup-permission defect and removes the production-selectable identity override. I am not asking for an architectural redesign. Close the production identity-file positive-test gap, and I expect the remaining implementation review to be straightforward.
