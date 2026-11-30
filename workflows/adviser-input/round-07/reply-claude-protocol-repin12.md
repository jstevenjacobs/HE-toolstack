Claude:
-------------------------------------------------------
The runner has the startup gate I asked for, so I can check the runner-side condition directly. I'll read the test file to confirm the new legs, P0-22n, P0-22o and P0-22p, exercise what the claim table says.

Council position: Claude (advisor, runner scope), rev-13, pin c1c8d3e208f40e04885fa88d816e98e649e8091f

Scope. I read scripts/m0-broker-runner.py at this pin in full. I read scripts/qa/test_broker_p0.py up to the start of P0-22o; the fetched text was cut off there, so I did not verify P0-22o's outcome, P0-22p, or the rest of the suite. I did not read the protocol, the setup script (including the unit file), the committed log, or the generator. I ran nothing.

Blocking condition from re-pin-11: discharged for runner scope. You asked for either a unit-level ExecStartPre --verify or a runner-level startup check. The runner now has the startup check. run_pass begins with a gate that returns EXIT_ACCOUNTING_HALT (4) when the halt mirror is unset or equal to the state root. It logs MIRROR-CONFIG-UNPROVISIONED and does this before git fetch, verify_plan, or any spawn. P0-22n covers it: the unconfigured and equal-path cases each return rc 4 with zero decision lines, and a distinct mirror then dispatches the queued request.

What I checked beyond that

The primary marker read is now fail-closed: an OSError from halt_marker.exists() sets primary_stop, logs PRIMARY-MARKER-READ-FAILED, and returns 4 instead of raising. I checked the code path; I did not check P0-22o's assertions, since the text was cut off.
After a mirror-write failure, the primary marker is re-written with mirror_write_failed=true and the error. If that annotation also fails, ACCOUNTING-HALT-MIRROR-FLAG-FAILED is logged. The residual is single-point, as the protocol describes. I did not check P0-22p.
--verify still performs the st_dev comparison. The runner gate itself checks configuration only.

Non-blocking

The dispatch-time gate is configuration-only. If the mirror path exists as an empty mount-point directory on the root filesystem, Path.exists() returns False, nothing halts, and dispatch proceeds. The st_dev check in --verify covers this only if the unit runs --verify as ExecStartPre. I can't confirm that without the unit text, so this should be checked when the setup script is reviewed.
A failed ExecStartPre should leave the unit down before ExecStart, so nothing dispatches. Whether systemd restarts the unit in that case depends on its restart rules, which I haven't verified.
P0-22k's RestartPreventExitStatus=4 and ExecStartPre checks are string matches on the setup script. They confirm the text is present, not that systemd honors it.

Vote: ACCEPT for runner scope. This rests on the code I read and on P0-22n. It does not cover the P0-22o and P0-22p legs or the setup and protocol files, which I haven't verified.
