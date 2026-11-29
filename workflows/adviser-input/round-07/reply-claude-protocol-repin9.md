# Council reply — re-pin-9 (protocol rev-10), review pin 463ebe300023ee7fdb2b7178d555dcea2be8f33a
# Member: claude — pasted verbatim by the owner on 2026-11-28.

Claude:
-------------------------------------------------------
The rev-10 runner is readable now. The accounting halt looks right at first glance, but I want to check whether the daemon loop keeps any in-process latch when the marker write itself fails. Before I decide, I'll read the test file for the halt legs.

Council position: Claude (advisor, runner scope), rev-10, pin 463ebe300023ee7fdb2b7178d555dcea2be8f33a

Scope. I read scripts/m0-broker-runner.py and scripts/qa/test_broker_p0.py at this pin. I did not read the protocol text, the setup script, or the revoke script, and I did not fetch the committed log or header, so the 71/71 result is unverified by me. I ran nothing.

Discharged

Decode family (rows 9–13). Every durable read site now catches UnicodeDecodeError: Ledger.load, pending, the started-branch record read, usage_count, record_history_count, and verify_plan. The publish copy is byte-exact. P0-23 exercises state, usage, and history files with \xff bytes and checks that the pass exits 0, the corrupt bytes are untouched, and nothing executes. P0-22e covers a bad-byte completion record over a started state, which lands on UNPROVEN and does not re-execute.
Bump is called during a real spawn (row 8). P0-17e2b wraps the real bump_usage in a spy and checks the usage file delta of +1. That addresses my earlier isolation objection.
Generic post-spawn kill and reap (rows 14–15). The outer handler kills and then communicates on the child. P0-24 checks the killed and reaped flags. It does not check that the pid is gone, which the prompt describes. That is a minor gap.
Global history hold (NB1). The code holds every command that reaches the history check. In P0-23, r23c has a different argv from the corrupt usage file and is held by the corrupt history file, which is the global-hold behavior §3.3 documents. The changelog says the opposite: "the unrelated fresh request runs while sibling corrupt files stand held." The test asserts the request is held. The changelog text needs correcting.

Blocking: the accounting halt is not a latch across passes in one process

The rev-10 requirement is that a fresh request ID cannot get another run after a budget write fails. The durable marker is the only cross-pass latch. The accounting_halt flag is local to run_pass, so there is no in-memory latch either.

write_accounting_halt swallows an OSError and logs that the marker could not be written. In that case, the next run_pass in the same daemon sees no marker and dispatches normally. The daemon also keeps looping after rc 3 and only exits after PUSH_FAIL_LIMIT. Disk-full is the likely cause of the accounting failure, and it also breaks the marker write. So the double-failure case is realistic.

No test covers it. P0-22b runs with the marker present, which is the case the marker already handles. The untested case is a marker write that fails, followed by a second pass in the same process.

Required fixes:

Add an in-process latch that is set on any accounting halt. Every later pass in that process must return before dispatch, whether or not the marker exists. The daemon should exit immediately (rc 3) on an accounting halt, not sleep and retry.
Add a test that patches the marker write to raise OSError, runs run_pass twice in the same process with a fresh request ID in the second pass, and asserts that the second pass dispatches nothing.
State the residual honestly in §3.3. If the counter, record, and marker writes all fail, a restart with the marker absent can re-dispatch, because nothing durable records the run. The halt marker should include the use_key and argv of the command that ran, so the owner can account for it before clearing the halt. The owner runbook should require checking the side effects of the logged ACCOUNTING-HALT-MARKER-FAILED command before restarting the broker. The current log line says a restart "cannot be proven blocked" but does not say what the owner must check.

Non-blocking

Row 10 says the queue is decoded lossily with a bad-line log. The code decodes strictly and records a refusal per bad line. The behavior is correct; the claim text is wrong.
The publish loop calls src.read_bytes() without catching OSError, so an unreadable evidence file can crash the publish phase after a successful accounting pass.
L.save(rid, "started") runs outside any try block. If it raises, the pass crashes before any spawn, which is safe but produces a crash loop under a full disk.
P0-24 should check that the pid is actually gone, for example with os.kill(pid, 0) raising ProcessLookupError.

Vote: ACCEPT-WITH-CHANGES. Blocking: the in-process latch with its test, and the double-failure residual written into §3.3 with the marker recording what ran. The decode family, the bump proof, and the global-hold behavior are discharged. Once the latch test passes, I'll move to ACCEPT for runner scope.
