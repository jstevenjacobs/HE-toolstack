Claude:
-------------------------------------------------------
The prompt is readable, and the code links it lists are at the review pin 0cbba7d. I'll try the runner.

The runner is readable at 0cbba7d. I see a claim-to-code mismatch on the started-save path, and I need the test file to see how P0-22h and P0-22f are exercised.

Council position: Claude (advisor, runner scope), rev-11, pin 0cbba7d7e60e8cfa2b3448f2042b2d7ee4c2ffe2

Scope. I read scripts/m0-broker-runner.py and scripts/qa/test_broker_p0.py at this pin. I did not read the protocol text, so I can't confirm the §3.3 wording directly. I did not fetch the committed log or header, the claim-table generator, or the revoke script. I ran nothing.

Discharged

In-process latch (my re-pin-9 blocking item). write_accounting_halt sets ACCOUNTING_LATCH when the marker write raises OSError. run_pass checks the latch before any dispatch, and the daemon exits on halt rc 3. P0-22f's second in-process pass runs with a fresh ID and dispatches nothing, and that is the exact property I asked for.
Mirror and daemon exit. The mirror write runs at the end of the halt path, and a mirror failure is logged without unlatching. P0-22g proves that a fresh process with a fresh ID refuses on the mirror marker alone, and that the daemon exits with DAEMON-EXIT. P0-22g2 shows the total-failure case stays latched in the same process.
Accountability fields. All three accounting sites pass use_key and argv into write_accounting_halt, and P0-22g checks them in the mirror marker.
Publish honesty. A failed copy adds the ID to copy_failed, which keeps it unpublished and exits 3. P0-22j confirms the next pass publishes it.
P0-24 pid check. The test sends signal 0 to the real pid and expects ProcessLookupError. That is stronger than the flags alone.

Blocking: three items

The bounded residual only holds when a mirror is configured. --halt-mirror-dir is optional, and the default is no mirror. In that configuration, if counter, record, and marker writes all fail, the latch stops only the current process. A restart then has no durable stop, and P0-22g2 shows that a fresh ID can re-dispatch. §3.3 must either make the mirror mandatory for Wave 0 (ideally checked by --verify) or state the unmirrored residual explicitly with an owner runbook. The phrase "only if ALL durable paths die" is true only in the mirrored configuration.
Several claims don't match the code or the tests.
Row 1 says P0-22f fails "all four" writes: usage, record, marker, and mirror. The test fails only the counter and the marker. The record write succeeds and no mirror is configured. The latch behavior is proven, but the description overstates the test.
Row 6 says P0-22h covers a pre-spawn started-save failure that writes an accounting halt and exits 3. The code does not do that. A started-save failure logs STARTED-SAVE-FAILED and continues, and P0-22i asserts exit 0 and the next request runs. P0-22h covers the post-record executed-save failure, which does halt. The row and the §3.3 text should match the code. The continue behavior is safe, because no child is created.
Row 8 says P0-17e2 asserts usage equals 1 and deletes the record. The P0-17e2 body in this file has neither: it checks any(count >= 1) and the stdout. P0-17e2c does check usage equals 1 exactly. Correct the row 8 claim.
Row 17 says the queue "decodes lossily." The code decodes each line strictly and refuses bad lines on record. The lossy decode applies only to captured output. Row 16 is closer to correct, but the prompt's narrative that the code holds the whole queue on a malformed line is also wrong. Later lines are processed.
P0-17e2c has a vacuous assertion. The check "refused" in (r17e3.get("status", "") or "refused") is always true, because a refusal record has no status key and the or supplies the string. Replace it with a check on the actual field. Also, the surviving timeout record is kept, so P0-17e2c shows that usage equals 1 and that the refusal is consistent with the surviving evidence, but not that the usage file alone causes it. If the stronger proof is wanted, also delete that record in one leg.

Non-blocking

Path.exists() raises on some I/O errors, such as a stale network mount. A mirror on network storage could then crash run_pass on every pass. That fails closed (no dispatch), but it causes a restart loop. Wrap the mirror checks.
The SPAWN-FAILED record write is outside any guard. An OSError there crashes the pass after started was saved, which restarts as UNPROVEN. That is safe, but it is an uncaught crash path.

Vote: ACCEPT-WITH-CHANGES. The in-process latch, the mirror legs, the daemon exit, and the publish fix are sound and tested. The blocking items are the unmirrored residual and the claim-to-test mismatches. Once §3.3 and the rows are corrected, and the P0-17e2c assertion is fixed, I'll move to ACCEPT for runner scope.
