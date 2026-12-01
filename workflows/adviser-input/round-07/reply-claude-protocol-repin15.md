# Re-pin-15 reply — Claude (advisor, runner scope)

Round-07 · protocol rev-16 · declared pin `01f00bc250a89f8e9487c6a62429add8ba804fe0`. Received 2026-11-30 via owner paste; archived verbatim below. Runner-scope only; no test/setup/protocol read; no execution.

**Vote: ACCEPT** (runner scope; advisory seat — not a voting member).

---

Council position: Claude (advisor, runner scope), rev-16, pin 01f00bc250a89f8e9487c6a62429add8ba804fe0

Scope. I read scripts/m0-broker-runner.py at this pin in full. I did not fetch scripts/qa/test_broker_p0.py, so P0-22u and the other legs are unverified by me. I did not read the setup script, the unit file, the protocol, or the artifacts. I ran nothing.

My blocking item is discharged in code. The identity now comes from /etc/m0-broker.env, read by the runner itself, so a clean-environment invocation no longer drops it. mirror_identity_load(a) is used at the top of run_pass and in the --verify identity block.

- Identity file present, no token or unreadable: MIRROR-IDENTITY-UNPROVABLE, rc 4 in run_pass, a named VERIFY FAIL in --verify.
- No identity anywhere: rc 4 MIRROR-IDENTITY-UNPROVISIONED in run_pass, which runs before any sentinel stat or write. --verify fails the same way.
- Legacy bootstrap: reachable only with the hidden --dev-allow-unprovisioned-identity flag. Without it, neither an absent nor a foreign sentinel can lead to provisioning.
- Decode family: the sentinel read in run_pass and in --verify both catch UnicodeDecodeError, so malformed bytes halt cleanly instead of crashing into Restart=on-failure.

The direct `--once` bypass from my re-pin-14 review is closed. A hand-run --once with no identity file and no environment token now halts before touching the mirror.

## Non-blocking

- The dev flag is hidden from --help but still a normal argument. Any operator with a shell on the host can pass it. The safety depends on the unit's ExecStart never including it. I haven't read the setup script, so please confirm that.
- If the identity file is absent but M0_MIRROR_IDENTITY is set in the environment, that token is honored as a recorded identity. That's reasonable, but the protocol should say so.
- The sentinel parser splits on `Identity token:`, and setup writes that line with a separate literal. Two copies of the format can drift. You already logged this as a maintainability item, and I agree it can wait.
- mirror_token_write leaves its temp file behind if os.replace fails, and it doesn't fsync the directory. It's only used in the dev bootstrap, so it's low risk.
- The token is stored in plaintext in the sentinel. The protocol's threat statement covers this, which I accept.

**Vote: ACCEPT for runner scope.** This rests on the code I read. I haven't verified the P0-22u legs, the setup and unit wiring, or the protocol text. Non-blocking item 1 should be confirmed against the setup script before a 2/2 ACCEPT is treated as final.
