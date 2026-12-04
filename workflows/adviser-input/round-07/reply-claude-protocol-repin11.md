<!-- archived 2026-11-29 verbatim from owner paste (re-pin-11, rev-12, pin 585a11506973392ac35ec076bad290da8d7e0c61). Advisor seat (runner scope). Vote: ACCEPT-WITH-CHANGES — 1 blocking item (startup mirror enforcement depends on setup-script unit line, unread by this seat). -->

Claude:
-------------------------------------------------------
The rev-12 runner is readable. The exit-4 path looks right, but I need the test file to check the fresh-process leg and the mirror-verify legs.

Council position: Claude (advisor, runner scope), rev-12, pin 585a11506973392ac35ec076bad290da8d7e0c61

Scope. I read scripts/m0-broker-runner.py and scripts/qa/test_broker_p0.py at this pin. I did not read the protocol (workflows/m0-interview-protocol.md), the setup script (m0-broker-setup.sh), the committed log or header, the gates, or the claim-table generator. Where a claim depends on those, I say so below. I ran nothing.

Re-pin-10 items, checked against the code and tests

Exit-4 split (ChatGPT P0-1): discharged in the runner. Every accounting-halt path returns EXIT_ACCOUNTING_HALT = 4. That covers the top-of-pass gate (latch, primary marker, or mirror), the publish-withheld path, and the SPAWN-FAILED record-write halt. Ordinary publication-pending stays at 3, and the daemon exits 4 immediately with no retry. P0-22a, b, d, f, g, h and k all assert rc 4.

Fresh-process restart (ChatGPT P0-1): discharged, with one caveat. P0-22k runs a real subprocess on a separate filesystem. The state root holds no marker, and the mirror alone refuses the fresh process with rc 4 and zero dispatch. Clearing the mirror lets the same invocation dispatch once. The latch is reset in-process to simulate the restart.

Mirror read fail-closed (Claude NB): discharged. An OSError from mirror_marker.exists() sets mirror_stop, logs MIRROR-READ-FAILED, and halts. P0-22m covers it.

P0-17e2c vacuous assertion (Claude/ChatGPT P1): discharged. The check now asserts "status" not in r17e3. A refusal record has no status key, so this is non-vacuous.

Mirror provisioning (ChatGPT P0-2): partly discharged. --verify fails on an unconfigured mirror, a mirror equal to the state dir, or a mirror on the same st_dev. P0-22l exercises all three and checks a passing cross-filesystem case. The runner itself does not check the mirror at startup. See the blocking item below.

STARTED-SAVE behavior (Claude blocking): code and test agree. STARTED-SAVE-FAILED logs, writes no state, skips that request, and continues. P0-22i asserts exit 0 and that the next request executes. Whether §3.3 says the same is unverified, since I didn't read the protocol.

Blocking: one item

Mirror enforcement lives only in --verify. When the daemon or --once runs, nothing checks that halt_mirror_dir is configured, separate, or on another filesystem. The rev-12 claim that provisioning "requires" the mirror holds only if the systemd unit runs --verify before starting the broker. I haven't read m0-broker-setup.sh, so I can't confirm that. Either the unit must run ExecStartPre=... --verify, or run_pass should refuse to dispatch when the mirror config is missing or invalid. Please also confirm the unit line in the setup script.

Non-blocking

The primary-marker read at the top of run_pass (halt_marker.exists()) is not guarded. An I/O error there crashes the pass with exit 1, which systemd will restart. This doesn't dispatch anything, so it's safe, but it's inconsistent with the mirror read, which fails closed explicitly.

P0-22k's RestartPreventExitStatus=4 check is a string match on the setup script, not a systemd behavior test. The claim should say "the unit text sets it," not that systemd was shown to honor it. I can't run systemd here either.

P0-22k uses /dev/shm as the independent filesystem. That's fine for the test, but the owner runbook should name a real separate volume.

Vote: ACCEPT-WITH-CHANGES. The exit-4 split, the fresh-process stop, the mirror read fail-closed path, and the P0-17e2c fix are all implemented and tested. The one blocking item is startup enforcement of the mirror, which depends on the setup script I haven't read. If the unit runs --verify as ExecStartPre, or the runner gains a startup check, I'll move to ACCEPT for runner scope.
