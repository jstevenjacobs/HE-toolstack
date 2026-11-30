CHATGPT:
-------------------------------------------------------
Round-07 Rev-13 independent review
ACCEPT-WITH-CHANGES
Reviewed pin: c1c8d3e208f40e04885fa88d816e98e649e8091f

Verdict: All five of my Rev-12 P1 findings are substantially addressed at this pin. Claude's startup-enforcement blocker is also discharged for the provisioned systemd service. However, I found one additional reliability gap: the runner does not continuously verify that the mirror remains on an independent filesystem after startup. I would not issue ACCEPT until that is addressed.

I reviewed the pinned implementation and artifacts as text. I did not execute scripts, tests, or gates.
Q1 — Are my five Rev-12 P1 findings closed?
P1-1 — Phase-2 verification omitted the mirror path
CLOSED
The phase-2 setup now reads the provisioned service unit to recover both paths:
- UNIT_MIRROR from ExecStart.
- UNIT_STATE from ExecStartPre.
It passes both explicitly to --verify:
sudo -u "$BROKER" /usr/bin/python3 /opt/m0-broker/runner.py --verify \
  --state-dir "$UNIT_STATE" --halt-mirror-dir "$UNIT_MIRROR"


This addresses the actual provisioning mismatch I identified in Rev-12. It also avoids relying on an undocumented default or a manually maintained configuration file.

Setup script — phase-2 verification
P1-2 — Service started before mirror verification
CLOSED
The systemd unit now includes:
ExecStartPre=/usr/bin/python3 /opt/m0-broker/runner.py --verify --state-dir $STATE_DIR --halt-mirror-dir $HALT_MIRROR
ExecStart=/usr/bin/python3 /opt/m0-broker/runner.py --daemon --halt-mirror-dir $HALT_MIRROR
Restart=on-failure
RestartPreventExitStatus=4


This is the correct approach. Verification is now a service-start precondition, using the same paths as the daemon.

The setup script also checks st_dev before installing the unit and refuses to proceed if the mirror and state directory share a filesystem.

I agree with the distinction made in the prompt: the committed unit text establishes RestartPreventExitStatus=4; it does not constitute a test of systemd's runtime behavior.

Setup script — systemd unit and filesystem check
P1-3 — Mirror-write failure after primary success
CLOSED — residual explicitly bounded
This is an appropriate repair.

When the primary marker succeeds but the mirror write fails, the runner now:
1. Rewrites the primary marker with mirror_write_failed=true.
2. Records the mirror-write error.
3. Emits ACCOUNTING-HALT-MIRROR-FAILED.
4. Makes the remaining recovery limitation explicit.
P0-22p then demonstrates the exact residual:
- Primary marker succeeds.
- Mirror write fails.
- Primary marker records the failure.
- State root is subsequently wiped.
- Mirror remains empty.
- A fresh process dispatches.
The test does not pretend to eliminate this failure. Instead, it proves the precise limitation and the protocol now identifies it.

That is the right engineering and documentation response. The remaining exposure is explicitly bounded rather than hidden behind a claim of independent durability.

Runner — accounting halt

Test suite — P0-22p
P1-4 — Primary marker read was not fail-closed
CLOSED
The primary marker read now explicitly catches OSError.

An unreadable primary marker:
- Logs PRIMARY-MARKER-READ-FAILED.
- Is treated as an accounting halt.
- Returns exit code 4.
- Prevents dispatch.
- Attempts to record the read-error condition on the mirror.
P0-22o injects the primary Path.exists() failure and checks that the mirror receives primary_marker_read_failed=true.

This closes the inconsistency I identified between primary and mirror marker handling.

Runner — primary marker handling
P1-5 — Run-artifact provenance overstatement
CLOSED
The header now explicitly states that the claim-table generator does not re-execute the test suite. It recounts the committed test log and checks the claimed anchors against the pinned source.

I agree with this disclosure. The distinction between an actual test run and a mechanical recount matters.

The generator also now checks the committed artifacts rather than relying on hardcoded counts.

Rev-13 test header

Rev-13 claim-table generator
Q2 — Is Claude's startup-enforcement blocker closed?
Yes, for the provisioned systemd startup path.

Claude's condition was that mirror enforcement must happen either through ExecStartPre or through a runner startup check.

Rev-13 implements both:
- ExecStartPre performs the full verification, including the independent-filesystem check.
- run_pass refuses to dispatch if the mirror is missing or equal to the state root.
P0-22n exercises a fresh process with an unconfigured mirror and a mirror equal to the state root. Both cases refuse dispatch with exit 4. A subsequent run with a distinct mirror succeeds.

I consider Claude's original blocking condition discharged.

However, there is an additional issue with the runner-level check.
Q3 — New finding: independent-filesystem enforcement is not continuous
P1 — requires repair
The run_pass entry gate checks:
_mir_cfg = getattr(L, "halt_mirror_dir", "")if not _mir_cfg or Path(_mir_cfg) == Path(L.root):    ...    return EXIT_ACCOUNTING_HALT



This verifies that the mirror is configured and that its path differs from the state-root path.

It does not verify that the mirror is still on a different filesystem.

The full st_dev check occurs in --verify, including the systemd ExecStartPre. That is good startup protection, but it does not protect against a mirror mount disappearing after the service starts.

Consider this sequence:
1. The broker starts with a correctly mounted independent mirror.
2. An accounting failure occurs and the primary marker cannot be written.
3. The mirror marker is successfully written.
4. The mirror volume becomes unmounted or unavailable in a way that exposes its underlying mountpoint directory.
5. A later pass checks the mirror marker at that path and sees no marker.
6. The state root also has no durable marker.
7. The runner proceeds to fetch and process requests.
The in-memory latch does not protect a new process. The independent mirror's protection has disappeared, but the current runner gate does not establish that the path still refers to the provisioned independent filesystem.

There is a related bypass: a direct --once invocation does not execute systemd's ExecStartPre. It can reach run_pass with a mirror path that is distinct from the state directory but on the same filesystem.

Required repair:
1. Record or establish the expected mirror filesystem identity during verification.
2. At every run_pass entry, verify that the mirror is present, writable/readable as appropriate, and still on an independent filesystem.
3. Treat an unavailable mirror or an unexpected filesystem identity as exit-4 accounting halt before fetch or dispatch.
4. Add regression tests for:
   - A mirror path on the same filesystem but different directory.
   - A previously independent mirror that becomes unavailable or exposes its underlying mountpoint.
   - A fresh process encountering that condition.
   - A direct --once invocation that bypasses systemd.
Consider adding RequiresMountsFor= to the systemd unit as an additional startup dependency, but I would not consider that a substitute for the runner's own fail-closed check.

This is a narrow reliability repair. It does not require changing the accepted architecture.

Runner — run_pass entry gate

Setup — systemd unit
Q4 — Claim-table, pin, and evidence verification
I independently checked the pin relationships and committed artifacts.
Rev-13 committed evidence
86
PASS
0
FAIL
0
SKIP


Gates

27 PASS / 0 FAIL

Committed artifacts inspected and independently recounted. No tests or gates executed by me.
Additional checks:
- The code pin and review pin are the same full SHA.
- The six commits between Rev-12 and Rev-13 contain the intended implementation, protocol, and artifact changes.
- The one commit after the Rev-13 code pin adds only the claim-table generator, claim table, and ledger update.
- The generator checks that no reviewed file changes after the code pin.
- The generator uses all-match anchors and rejects ambiguous single-match anchors.
- The revocation script and gates file are unchanged from Rev-12.
- I independently compared the §3.8 slice at Rev-12 and Rev-13. The sections are byte-identical (641 characters in the extracted section).
The claim-table process is materially better. I have no new objection to its provenance or the code-pin/review-pin relationship.
Q5 — Previous findings and disposition
Finding	Rev-13 disposition
Rev-11 accounting halt could be bypassed after supervisor restart	Closed for the tested mirror-success case
Mirror provisioning not enforced at service startup	Closed
Phase-2 verification omitted mirror path	Closed
Mirror-write failure after primary success	Explicitly recorded and residual bounded
Primary marker read could fail open	Closed
Suite provenance overstated	Corrected
§3.8 architecture/threat-bound criterion	Byte-identical; accepted position stands
Independent mirror can disappear after startup	New P1 — open

Final council position
ACCEPT-WITH-CHANGES
I am not issuing ACCEPT at this pin.

Rev-13 is a substantial improvement. All five of my previous P1s are closed, and Claude's startup-enforcement blocker is closed for systemd startup. The remaining issue is that the runner's own dispatch gate does not continuously establish the independent filesystem property on which its cross-restart safety depends.

I recommend one narrow Rev-14 repair:
- Make mirror independence a per-pass invariant, not merely a setup-time condition.
- Test loss of the mount and direct --once execution.
- Preserve the existing bounded residual and §3.8 architecture.
- Re-run the evidence-generation process and produce a new pinned review.
Wave 0 is NOT authorized. Grok's archived Rev-12 ACCEPT does not constitute an ACCEPT at the Rev-13 pin. Both voting members must ACCEPT the same pin. Wave-0 rulings still require their own evidence pack and 2/2 validation. DESIGN-REVIEW §10 HARD STOP remains unchanged.

No owner cutover, C1/C2 preparation, destructive operations, deployment, or ticket execution is authorized.

The architecture does not need another redesign. The remaining work is to make the independent-mirror guarantee survive changes in the filesystem state after startup.
