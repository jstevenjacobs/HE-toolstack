<!-- archived 2026-11-29 verbatim from owner paste (re-pin-11, rev-12, pin 585a11506973392ac35ec076bad290da8d7e0c61). Vote: ACCEPT-WITH-CHANGES — NOT at 2/2; 5 P1 required repairs, no P0, no architecture objection. Widget-render artifacts (numeric badge layout, embedded source-link labels) collapsed in the paste; content lines preserved in order. -->

CHATGPT:
-------------------------------------------------------
Round-07 Rev-12 independent review
Pin retrieved
 585a11506973392ac35ec076bad290da8d7e0c61

The uploaded prompt supplies a valid, more specific review pin than the earlier Rev-12 URL attempt. I can now inspect the actual pinned files. I'll treat the prompt's repair descriptions and generated claim table as claims to verify—not as evidence that the repairs work.

The key question is whether Rev-12 really closes the Rev-11 cross-process accounting-halt gap: a fresh broker process must not dispatch after accounting becomes uncertain, even if the primary state-root writes fail. I'm also checking whether the mandatory mirror is actually enforced by the provisioned service, not merely by an isolated --verify invocation.

Preliminary finding: one important failure path is still open
Rev-12 fixes the specific Rev-11 restart scenario when the mirror marker is successfully written: P0-22k launches a separate runner process, with the in-memory latch gone, and checks that the mirror alone blocks dispatch.

However, the runner still treats the mirror write as best-effort when the primary state-root marker succeeds. If the primary marker is durable but the mirror write fails, it logs the mirror failure and continues the halt path. That leaves no independent copy to survive a later loss of the state-root filesystem—the exact reason the mirror is required.

This is not the same as simultaneous loss of both volumes. It is a single mirror-write failure at the moment the halt is recorded, followed by a later state-root loss. I'm checking whether the setup and test evidence close that gap elsewhere before assigning the final severity.

Review results
ACCEPT-WITH-CHANGES

Architecture remains accepted. Rev-12 is a substantial improvement, but I would not vote ACCEPT at this pin. I found two implementation/provisioning issues and one evidence-provenance overstatement that should be corrected before another re-pin.

Q1 — Did Rev-12 close the Rev-11 supervisor-restart blocker?
Yes, for the failure scenario Rev-11 failed to handle.

The important changes are implemented:
- Accounting halt now exits with EXIT_ACCOUNTING_HALT = 4, distinct from publication-pending exit 3.
- The systemd unit sets RestartPreventExitStatus=4, while retaining Restart=on-failure for ordinary failures.
- The daemon exits immediately on accounting halt instead of retrying.
- P0-22k launches a genuinely separate runner process after the in-process latch has been reset. The new process sees the mirror marker, refuses dispatch, and exits 4.
- The test then removes the mirror marker and proves that a fresh process can execute the queued request after owner recovery.
This is the right repair to the specific Rev-11 problem. The new-process test is materially stronger than the previous same-process latch test.

Sources: runner — exit and halt logic, runner — daemon exit, setup — systemd unit, P0-22k.

There is, however, a remaining mirror-durability issue discussed under Q3.

Q2 — Is independent mirror provisioning actually enforced?
Partially. The verification code is good, but the setup integration is incomplete.

The runner's --verify correctly rejects:
- An unconfigured mirror.
- A mirror equal to the state directory.
- A mirror on the same filesystem as the state directory.
- A mirror that cannot be written.
P0-22l tests these cases, including a separate-filesystem success case.

But I found a mismatch in the actual setup path:
1. Phase 1 creates the mirror directory and writes the systemd unit with --halt-mirror-dir.
2. It then executes systemctl enable --now m0-broker, starting the service.
3. The phase-2 cutover verification invokes:
   sudo -u "$BROKER" /usr/bin/python3 /opt/m0-broker/runner.py --verify
   It does not pass --halt-mirror-dir.
The runner's default for that argument is an empty string unless .m0-broker.json supplies a value. The setup script does not create that configuration file. Consequently, on the configuration established by this script alone, phase-2 verification reports that the mirror is not configured and aborts.

There is a second ordering issue: the service is started before the mirror verification. The unit does not use ExecStartPre to enforce the verification before the daemon can run.

Required repair:
- Pass the same $HALT_MIRROR value to the phase-2 --verify invocation, or provision a broker config that supplies it.
- Add an ExecStartPre verification using the same state and mirror paths, so systemd cannot start the broker with an invalid mirror configuration.
- Ensure the required separate filesystem is mounted before creating or starting the service; creating a directory at the mountpoint is not equivalent to mounting independent storage.
Sources: setup phase 2, setup mirror and service provisioning, runner argument defaults and verify.

This is a deployment-blocking defect, although it fails closed rather than permitting an unsafe cutover.

Q3 — Does the mirror provide the independent durability claimed in §3.3?
Not in every path. This is the most important remaining reliability concern.

In write_accounting_halt(), the implementation behaves differently depending on whether the primary marker write succeeds:
- If the primary write fails, the runner attempts the mirror write. This is the behavior exercised by P0-22g and P0-22k.
- If the primary write succeeds, the runner attempts the mirror write as best effort. If that write fails, it logs ACCOUNTING-HALT-MIRROR-FAILED and continues.
That second path matters.

Consider this sequence:
1. The primary state-root marker is written successfully.
2. The independent mirror write fails.
3. The broker exits 4, and systemd correctly leaves it stopped.
4. The state-root filesystem is subsequently lost.
5. An owner later attempts an explicit restart.
There is now no mirror marker to protect the fresh process. This is not the correlated loss of both volumes described as the residual in §3.3; the mirror write failed independently before the state-root loss.

The primary marker and exit-4 behavior still protect the immediate halt, but the claim that the mirror provides an independent stop surviving later state-root loss is too broad.

The suite tests the primary-failure/mirror-success path, the all-durable-paths-failed same-process residual, the fresh-process mirror-success path, and mirror-read failure. I found no test for primary-success/mirror-write-failure followed by state-root loss.

Required repair:
- Prefer making a mirror write failure an explicit, separately recorded recovery condition rather than treating it as a harmless best-effort failure.
- Add a regression test for primary marker success, mirror marker failure, state-root loss, and a fresh process.
- Either prove that the fresh process remains safely blocked until owner recovery, or narrow §3.3's residual statement to include this failure sequence.
Sources: runner — write_accounting_halt, P0-22g through P0-22k, protocol §3.3.

A related, smaller issue: the primary marker check uses halt_marker.exists() without the explicit OSError handling added for the mirror check. I recommend making primary-marker read errors fail closed with exit 4 as well, rather than allowing an unexpected filesystem error to become an ordinary daemon failure and restart path.

Q4 — Were the Rev-11 documentation and test defects corrected?
Yes. I verified the important corrections against the implementation and tests.

Previous issue | Rev-12 assessment
P0-22f overstated its injected failures | Corrected. It now describes counter failure plus primary-marker failure, with the completion record succeeding and no mirror configured for that leg.
P0-22h/i/j descriptions shifted | Corrected. The protocol and tests distinguish post-record state-save failure, pre-spawn started-save failure, and evidence-copy failure.
Pre-spawn STARTED-SAVE-FAILED behavior misstated | Corrected. The request is skipped; the pass continues to the next request.
P0-17e2c assertion was vacuous | Corrected. It requires BUDGET-EXHAUSTED and checks that the refusal record has no status key.
Queue corruption described as a global hold | Corrected. An undecodable queue line is refused individually; subsequent lines continue.
Mirror read failure could fail open | Corrected for the mirror path. P0-22m injects an OSError from Path.exists() and checks that the pass halts.

These are genuine improvements, not just wording changes.

Q5 — Are the suite artifacts and claim-table provenance credible?
Mostly, with one remaining overstatement.

I independently inspected the committed artifacts at the declared pin:

Broker test artifact: 83 PASS / 0 FAIL / 0 SKIP
Gates artifact: 27 PASS, 0 FAIL
Committed artifacts inspected; I did not execute the tests or gates.

The claim-table generator is materially improved:
- It reads the committed log at the declared code pin.
- It recounts PASS/FAIL/SKIP lines instead of hardcoding the suite result.
- It checks the summary line against the recount.
- Its anchor helper emits all matching source locations, and its single-match helper rejects duplicates.
- It checks the §3.8 slice and the post-pin file-change boundary.

I independently compared the code pin with the generator/table commit. That comparison shows one commit ahead, changing only the generator, claim table, and ledger. I also independently compared the §3.8 slice at the Rev-12 pin with the accepted Rev-11 slice: they are byte-identical.

One provenance issue remains: the run-artifact header says the claim-table import chain performs a fresh suite run in a worktree checked out at the code pin. The generator I inspected does not execute the suite; it reads and recounts the already-committed log. That recount is useful, but it is not a fresh test run. The header should not claim the generator performed one unless another committed, inspectable step actually does so.

Sources: test artifact, artifact header, gates artifact, generator.

Q6 — Remaining changes

Priority | Finding | Required action
P1 — deployment blocker | Phase-2 --verify does not receive the mirror path established in phase 1. | Pass the configured mirror path and ensure setup verification succeeds on the actual provisioning path.
P1 — deployment safety | The systemd service starts before the independent-mirror verification is enforced. | Add an ExecStartPre verification and ensure the separate volume is mounted before service startup.
P1 — durability | Mirror write is best effort after primary marker success; the claimed residual omits mirror-write failure followed by state-root loss. | Make the mirror failure condition explicit and test the subsequent fresh-process recovery path, or narrow the residual claim.
P1 — fail-closed consistency | Primary marker lookup lacks the mirror lookup's explicit I/O-error handling. | Convert primary-marker read errors into an accounting halt.
P1 — provenance | Header describes a fresh suite run by the claim-table import chain, but the generator only recounts the committed log. | Correct the provenance statement or provide the actual fresh-run mechanism.

Final council position
ACCEPT-WITH-CHANGES

Pin reviewed: 585a11506973392ac35ec076bad290da8d7e0c61
- Rev-11's central supervisor-restart defect is repaired in the tested mirror-success scenario.
- The independent-mirror verification logic is materially improved.
- The Rev-11 test-claim, queue-semantics, and vacuous-assertion issues are corrected.
- The accepted architecture and §3.8 limitation remain unchanged.
- The setup integration and mirror durability claims still need repair.

Wave 0 is NOT authorized. The same-pin 2/2 voting ACCEPT requirement remains unmet. Wave-0 rulings still require their own evidence pack and 2/2 validation. DESIGN-REVIEW §10 HARD STOP remains unchanged.

No owner cutover, C1/C2 preparation, destructive operations, deployment, or ticket execution is authorized.

The next revision should stay narrow: repair the setup verification path, close or accurately bound the mirror-write failure scenario, and correct the run-artifact provenance statement. I do not recommend an architectural redesign.
