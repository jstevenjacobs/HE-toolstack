CHATGPT:
-------------------------------------------------------
Pin and review scope
Declared source pin

0cbba7d7e60e8cfa2b3448f2042b2d7ee4c2ffe2

I confirmed the commit relationships:
- eb6091380bddc95cbd4d13f71fc67c95e2f74ced is the parent code pin. The commit to 0cbba7d adds the run-artifact header and log; it does not change the runner or test suite.
- The prompt commit a548ac96f94837f5468face3ac72e9db313270a1 is four commits after the review pin. Those commits add the generator, claim table, archived replies, prompt, and ledger updates—not changes to the reviewed implementation files.
The declared review boundary is therefore coherent. 
raw.githubusercontent.com

Q1 — Is the re-pin-9 P0 discharged?
No. This remains a blocking P0.

Rev-11 improves the failure handling, but it does not close the all-durable-paths-failed case across an actual process restart.

There are three distinct behaviors:
1. P0-22f — in-process latch: The test proves that a later pass in the same Python process is blocked after the primary halt-marker write fails. However, this test does not inject all four failures claimed in the table. It injects a usage-counter failure and a halt-marker failure; the completion record is written successfully, and no mirror is configured for this leg.
2. P0-22g — independent mirror: This is useful evidence. The primary marker fails, the mirror marker succeeds, and a fresh runner process refuses dispatch using the mirror. This proves the fresh-process path when the mirror is available.
3. P0-22g2 — all durable paths fail: This test demonstrates that the in-process latch blocks another pass. It does not start a fresh runner process after the latch is lost. It resets the latch only after the second same-process pass has already been tested.
The missing fresh-process case is consequential because the actual service configuration uses:
Restart=on-failure


The daemon exits with code 3 on an accounting halt. Systemd therefore restarts it. If the counter, completion record, primary marker, and mirror all failed, the new process has neither marker and no in-memory latch. A fresh request ID for the same still-signed command can pass the budget check: the old request's started state does not establish execution history for the new ID, and neither the usage counter nor completion record survived.

The relevant implementation is in the runner's halt and daemon logic, and the actual service restart policy is in the setup script.

There is a second deployment problem: the independent mirror is not provisioned or enabled by the setup script.
- --halt-mirror-dir defaults to an empty string.
- The runner can read halt_mirror_dir from /home/m0broker/.m0-broker.json, but setup does not create that configuration.
- The generated systemd ExecStart does not pass --halt-mirror-dir.
- The verification path does not require a configured, writable, separate mirror.
Consequently, the ordinary provisioning path does not activate the independent durable stop that the rev-11 design relies on.

Required repair:
- Provision and configure the mirror in the setup workflow, on genuinely separate durable storage.
- Make --verify fail if the required mirror is absent, not writable, or not independent of the primary state root.
- Give accounting halt a distinct exit status and configure systemd not to restart automatically on that status (for example, a dedicated RestartPreventExitStatus policy). Recovery must require an explicit owner action.
- Add a regression test that simulates all durable writes failing, then starts a genuinely fresh runner process with a new request ID. It must not dispatch until an explicit owner recovery action.
The protocol's statement that the all-durable-paths-dead residual is bounded is not sufficient while the service supervisor can automatically restart the process and lose the only remaining latch.
Q2 — Does P0-17e2c discharge the isolated timeout-budget concern?
Yes, with a scope qualification.

The test now:
- Checks the canonical usage file for the timeout command equals exactly one.
- Removes other usage files.
- Removes other successful-execution records while retaining the timeout command's record.
- Submits the same signed command under a fresh request ID.
- Checks for BUDGET-EXHAUSTED.
That satisfies the isolated-evidence sequence described in this prompt. The retained timeout record and its usage file together are the surviving evidence; the test does not prove that the usage file alone causes the refusal.

P0-17e2b remains useful complementary evidence that bump_usage() actually executes during a real spawn.

Source: P0-17e2c in the test suite.
Q3 — Is generator provenance fixed?
The underlying code-identity check is substantially fixed; the generated claim table still contains errors.

The generator now:
- Declares the review pin once.
- Reads the artifact from that pin.
- Extracts the code SHA from the artifact header.
- Compares the runner and test file between the extracted SHA and the review pin.
- Checks the test-file diff against the module-docstring spans.
I independently confirmed that the runner and test suite are unchanged between eb609... and 0cbba7d. The code-identity result is sound.

However, there are two remaining problems:
1. Row 25 says the artifact pin equals the review pin. It does not: the artifact code pin is eb609..., while the review pin is 0cbba7d. The comparison is not vacuous. The actual result is that the runner and test file have no differences between those commits. Correct the row to say that.
2. The artifact header labels the code SHA REVIEW-PIN, while the generator interprets it as the code pin. Rename that field to CODE-PIN or CODE-COMMIT to avoid ambiguity.
There is also a limitation in the anchor generator: anchor() returns the first matching line even when want=3. It checks that enough matches exist, but does not return all three locations. That weakens claims such as the one asserting all three accounting-halt call sites carry use_key and argv.

Source: claim-table generator.
Q4 — Are the state-save and publication repairs accurately represented?
No. The implementation has useful repairs, but the prompt and claim table misidentify the test cases and behavior.

The actual test mapping is:
Actual test	What it verifies
P0-22h	Post-record state-save failure. The record is durable, the halt marker is written, publication is withheld, and the pass exits 3.
P0-22i	Pre-spawn started-state save failure. The child is never created; the request is skipped, and the pass continues to the next request.
P0-22j	Evidence-copy failure leaves the record unpublished; a later pass retries and completes publication.

The prompt's claim table shifts these descriptions:
- Row 6 describes P0-22h as a pre-spawn STARTED-SAVE-FAILED case. That is P0-22i.
- Row 7 calls the publication-copy failure P0-22i. That is P0-22j.
- Row 8 also describes P0-22j, but the test combines the failed-copy and retry behavior in that same scenario.
More importantly, the prompt says the L.save(rid, "started") failure writes an accounting halt and exits 3. The implementation instead logs STARTED-SAVE-FAILED, skips that request, and continues. The test explicitly expects exit 0 and successful execution of the next request.

That implementation behavior is reasonable: the child has not been created, so there is no uncertain execution to account for. But the protocol and prompt must describe it accurately. If the intended policy is to halt the entire broker on this pre-spawn failure, the implementation and test need to change instead.

Sources: runner · test suite · protocol §3.3.
Q5 — Is the queue-hold wording accurate?
No. The new explanation is not consistent with the code or test artifact.

The queue reader reads bytes and then decodes each line as UTF-8. An undecodable line is caught, receives an invalid-request refusal, and processing continues with the next line.

The committed P0-9b test explicitly says the invalid-byte line is refused and the next line executes.

That is not a lossy decode, and it is not a global queue hold. The prompt's explanation that the code holds the whole queue on a malformed line is incorrect.

Keep these two behaviors distinct:
- Malformed or undecodable queue line: refuse that line and continue processing later lines.
- Corrupt shared execution history: hold commands that reach the history check until the owner repairs the shared history.
The claim table should say exactly that. The current queue behavior is appropriately fail-closed for the affected line without unnecessarily blocking unrelated valid requests.
Q6 — Remaining blocking items?
Yes — one P0 remains, with several P1 evidence and documentation corrections.
Priority	Item	Required action
P0	Systemd restart loses the in-process latch when all durable halt paths fail.	Prevent automatic restart on accounting-halt exit; require explicit owner recovery; test a genuine fresh-process restart.
P0	Independent mirror is not provisioned or required by the setup path.	Provision, configure, and validate it as part of setup.
P1	P0-22f claim overstates the injected failures.	Correct the claim or expand the test.
P1	P0-22g2 is described as a mirror-survives-state-root-wipe test, but it tests total durable-write failure and same-process latch behavior.	Correct the description and add a real state-root-wipe/fresh-process test.
P1	P0-22h/22i/22j descriptions are shifted and the pre-spawn behavior is misrepresented.	Correct the prompt, claim table, and §3.3.
P1	Row 25 misstates the artifact/review pin relationship.	Correct it; the two pins differ, although the reviewed code is identical.
P1	Anchor helper returns only the first match, even when multiple matches are required.	Emit all matching source locations or verify each call site separately.
P1	Queue wording says lossy/global hold, contrary to the per-line refusal behavior.	Correct the description and preserve the distinction from global history corruption.

Final council position
ACCEPT-WITH-CHANGES
Pin reviewed: 0cbba7d7e60e8cfa2b3448f2042b2d7ee4c2ffe2
- Q1: No — blocking P0 remains.
- Q2: Yes — the isolated timeout-budget proof is substantially complete.
- Q3: Substantially yes — code-identity comparison is fixed, but the claim table still has provenance inaccuracies.
- Q4: No — test IDs and pre-spawn behavior are misrepresented.
- Q5: No — queue semantics are described inaccurately.
- Q6: Yes — the supervisor-restart/missing-mirror issue remains blocking.
The architecture and §3.8 remain accepted. The rev-11 reliability work is meaningful, but the all-durable-paths-failed condition is not safely bounded while systemd can automatically restart the broker without a durable stop marker.

Wave 0 is not authorized. The same-pin 2/2 voting ACCEPT requirement remains unmet. Wave-0 rulings still require their own evidence and 2/2 validation, and DESIGN-REVIEW §10 HARD STOP remains unchanged. No owner cutover, C1/C2 preparation, destructive operations, deployment, or ticket execution is authorized.
