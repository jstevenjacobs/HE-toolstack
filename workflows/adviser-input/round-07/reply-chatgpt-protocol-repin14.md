# Re-pin-14 reply — ChatGPT (voting member)

Round-07 · protocol rev-15 · declared pin `1efe1d988ced99b68f58ff38f5c91e0c8c59e36f`. Received 2026-11-30 via owner paste; archived verbatim below. Paper-only; no execution.

**Vote: ACCEPT-WITH-CHANGES** (0/2 voting; blocking items = 2 P1s).

---

Rev-15 review — one important bypass remains

ACCEPT-WITH-CHANGES

The expected-identity design addresses the Rev-14 mount-substitution case when the broker receives M0_MIRROR_IDENTITY. The token is stored outside the mirror, copied into the mirror sentinel, and compared before fetch/dispatch. The new P0-22r test exercises the third-filesystem substitution using a fresh --once process.

But I found a gap in how that test supplies the token: it explicitly injects the expected token into the child process environment. The actual direct-invocation path does not appear to load /etc/m0-broker.env itself. That file is supplied by systemd's EnvironmentFile= directive, not by the runner. Consequently, a direct --once or --verify invocation that does not inherit the variable can enter the legacy no-token branch and bypass the expected-identity comparison.

This is significant because direct invocation is specifically part of the claimed protection, and the setup runbook itself documents direct runner invocations. I am checking the exact call paths and the committed evidence before settling the full disposition.

## 1. Blocking P1 — expected identity is optional in direct invocation

The relevant implementation is:

- mirror_identity_load() reads only os.environ["M0_MIRROR_IDENTITY"]. It does not load /etc/m0-broker.env.
- run_pass() performs the token comparison only when _tok is nonempty. With no token, it enters the legacy bootstrap branch.
- --verify also skips identity verification when _tok is empty.

Systemd supplies the token through EnvironmentFile=/etc/m0-broker.env, so the normal systemd service gets it. But that is not true of ordinary direct invocations.

There are two concrete paths affected:

A. The setup script's own phase-2 verification. It invokes the runner directly with sudo -u "$BROKER" and does not pass M0_MIRROR_IDENTITY. See setup lines 35–49. The runner therefore checks writability and st_dev, but skips the expected-token check.

B. The documented manual verification invocation. The setup runbook tells the operator to invoke the runner directly, again without importing or passing the environment file. See setup line 204.

The test does not catch this. P0-22r explicitly supplies extra_env=tok22s_env to each --once and --verify subprocess. See P0-22r. It proves the identity comparison works when the token is present; it does not prove that direct invocations cannot omit it.

With no token, a substituted third filesystem can pass the old st_dev inequality check. If its sentinel is absent, the legacy branch can even write a new sentinel there. This is the same class of mount-substitution vulnerability Rev-15 is intended to close.

Required repair
1. Make the expected identity mandatory for production runner invocations. Do not silently interpret a missing token as legacy/test mode.
2. Either load the identity from a broker-readable, protected configuration source in the runner, or explicitly pass it to every direct invocation—including phase-2 setup verification and the documented manual verification command.
3. Keep legacy bootstrap available only behind an explicit test/development mechanism that cannot be selected accidentally by a production invocation.
4. Add tests for:
   - Direct --once with no identity and an empty mirror on a third filesystem: exit 4, no sentinel creation, no fetch or dispatch.
   - Direct --once with no identity and a substituted filesystem carrying a foreign sentinel: exit 4, no dispatch.
   - Direct --verify with no identity: verification fails.
   - Phase-2 setup verification passes the expected token and rejects a substituted mirror.

This is a P1 because the direct-invocation protection is a stated part of the design, and the setup's own phase-2 verification currently skips the new identity check.

## 2. Additional P1 — invalid UTF-8 sentinel is not handled as an identity failure

There is a smaller but concrete error-path gap.

mirror_token_read() uses Path.read_text(). That can raise UnicodeDecodeError if the sentinel contains invalid UTF-8.

Both callers catch OSError, but not UnicodeDecodeError:
- Per-pass identity check
- Verify identity check

An invalid-UTF-8 sentinel therefore escapes the intended named failure path. In daemon operation, it can cause an unhandled exception and exit 1 rather than the intended exit-4 accounting halt. Since the unit uses Restart=on-failure, that also enters the restart path.

Required repair

Catch UnicodeError (or specifically UnicodeDecodeError) in both places and classify it as an unprovable mirror identity:
- run_pass: log a named mirror-identity failure and return exit 4.
- --verify: record a verification failure and exit nonzero.
- Add malformed-byte sentinel tests for both paths.

I regard this as a second P1 because the protocol and claim table describe unreadable sentinel content as a fail-closed accounting halt, not an unhandled process crash.

## 3. Re-pin-13 findings disposition

| Previous finding | Rev-15 assessment |
| --- | --- |
| Expected identity stored outside mirror | Implemented, but not mandatory when the environment variable is absent |
| Identity compared before fetch/dispatch | Implemented when token is present |
| No runtime re-provisioning | Implemented when token is present; legacy branch remains reachable without it |
| Third-filesystem substitution | Tested and closed when token is supplied |
| Never create missing mirror path | Implemented in the legacy branch; missing directory is not created |
| Existing sentinel stat failure | Closed; explicit OSError path halts |
| Claude's runner-scope concern | Partially closed; direct invocation can still fall back to legacy behavior |

The core Rev-14 mount-substitution finding is therefore conditionally repaired, not fully closed. The condition is that every invocation must receive the expected identity. Rev-15 does not enforce that condition itself.

## 4. Pin, provenance, and artifact checks

Verified ✅ Code and review pin
- Rev-14 to Rev-15 is three commits ahead; the changed implementation files are runner, setup, and tests, with the protocol updated.
- The four commits after the Rev-15 code pin, through the supplied claim-table commit, touch only generator/table/prompt/ledger plumbing.
- The generator implements per-reviewed-file git log CODE_PIN..HEAD -- F checks. I inspected the generator; I did not execute it.
- The claim table's code-pin/review-pin assertion is consistent with the commit comparison.

Verified ✅ Preserved artifacts
- Suite log: 91 PASS / 0 FAIL / 0 SKIP. I independently recounted the committed outcome lines.
- Gates log: 27 total / 0 failures.
- The header accurately states that the generator recounts the committed log; it does not perform a fresh suite run.
- §3.8 is byte-identical between Rev-14 and Rev-15: 641 characters in both slices.
- The revoke script and gate file are byte-identical between those pins.

I did not execute the test suite, gates, or claim-table generator. These counts are from committed artifacts, not fresh test execution by this review.

## 5. Gate disposition

- Architecture: remains accepted. The identity-token approach is an implementation repair within the existing trust boundary.
- Implementation: not ready for standing ACCEPT. The missing-token fallback is the principal blocker; malformed sentinel encoding is an additional fail-closed repair.
- Wave 0: NOT authorized. The same-pin 2/2 voting-member ACCEPT requirement remains unmet.
- Wave-0 rulings: still require their own evidence pack and separate 2/2 validation.
- R-4/R-5/R-7: remain recorded exceptions pending the required live evidence.
- DESIGN-REVIEW §10: HARD STOP remains in force.

No owner cutover, C1/C2 preparation, destructive operation, deployment, or ticket execution is authorized by this review.

Bottom line: Rev-15 makes the right architectural move and its third-filesystem test is valuable. But the implementation currently treats absence of the expected identity as permission to use the legacy bootstrap path. The setup script's own direct verification invocation demonstrates that this is not merely a hypothetical test-only condition. Make identity mandatory across all production entry points, handle malformed sentinel encoding as an exit-4 halt, and add the missing regressions. My verdict is ACCEPT-WITH-CHANGES.
