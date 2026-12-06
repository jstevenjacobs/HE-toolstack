# Re-pin-14 reply — Claude (advisor, runner scope)

Round-07 · protocol rev-15 · declared pin `1efe1d988ced99b68f58ff38f5c91e0c8c59e36f`. Received 2026-11-30 via owner paste; archived verbatim below. Runner-scope only; no test/setup/protocol read; no execution.

**Vote: ACCEPT-WITH-CHANGES** (runner scope; blocking = env-dependent identity).

---

Council position: Claude (advisor, runner scope), rev-15, pin 1efe1d988ced99b68f58ff38f5c91e0c8c59e36f

Scope. I read scripts/m0-broker-runner.py at this pin in full. I did not fetch scripts/qa/test_broker_p0.py, so I have not verified P0-22r or any other leg. I did not read the setup script (including the /etc/m0-broker.env provisioning and the unit file), the protocol, the artifacts, or the generator. I ran nothing.

## What the identity gate does right

The gate runs before fetch or spawn and never creates a mirror path. A stat failure on an existing sentinel halts. An absent sentinel with a recorded identity halts and provisions nothing. A sentinel on the state filesystem halts. A sentinel whose token differs from the expected token halts. --verify has a matching identity check. These are the properties you asked for, and they are implemented correctly when the identity is present.

## Blocking

The identity comes from the process environment, so a direct --once can bypass it. mirror_identity_load() reads only os.environ["M0_MIRROR_IDENTITY"]. The runner never reads /etc/m0-broker.env. Only the systemd unit's EnvironmentFile= sets that variable. Run --once by hand without sourcing the env file and _tok is empty. Then:

- A sentinel on a substituted filesystem passes the check whatever its token, because the token comparison is skipped when _tok is empty.
- If the substituted mirror has no sentinel, the legacy branch writes one with an empty token. The gate then passes.

Your re-pin-13 request was specifically that the runtime must not re-provision once an identity exists, and that direct --once must fail closed too. Both fail here whenever the environment is missing. --verify has the same dependence, so it also skips the identity check when the variable is unset.

Required fix: read the expected identity from a fixed on-disk path that setup writes, the same file the unit loads, in both run_pass and --verify, regardless of the caller's environment. If that file exists but its token is empty or unreadable, halt. Legacy first-contact provisioning should run only when no identity file exists at all. Add a test that unsets the variable (or runs with no env file) and checks two cases: an empty substituted mirror must return rc 4 with nothing written, and a foreign-token sentinel must return rc 4.

## Non-blocking

- mirror_token_read catches OSError only. A sentinel with invalid UTF-8 raises UnicodeDecodeError, which escapes as an uncaught exception. That's a restartable crash with no dispatch, but it's the same decode-family gap as before. Add UnicodeDecodeError to the handler.
- mirror_token_write leaves its temp file behind if os.replace fails, and it doesn't fsync the directory. The legacy path writes an empty token. Both are minor.
- The token is stored in plaintext in the mirror sentinel. The identity check therefore protects against accidental substitution, not an adversary who can read the mirror. That's the right threat model, but the protocol should say so.
- The sentinel parser splits on `Identity token:` . The setup script's sentinel write has to match that exact format. I couldn't confirm this, since I didn't read the setup script.

## Vote

ACCEPT-WITH-CHANGES. The identity gate is correct once the identity is present, and the never-create and stat-failure branches are sound. The blocking item is that the identity depends on the caller's environment, which leaves the direct --once bypass open. Once the identity is read from a fixed path in both run_pass and --verify, with the test above, I'll move to ACCEPT for runner scope.
