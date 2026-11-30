# Council reply — CHATGPT, re-pin-13 (rev-14, pin 1a047c17269f8f47cc6ed7bfa2e3b134bfbf3489)
# Archived verbatim from owner paste, 2026-11-30.

CHATGPT:
-------------------------------------------------------
Rev-14 independent review
ACCEPT-WITH-CHANGES

The Rev-12 blocker is not fully closed. I would not issue a standing ACCEPT at 1a047c17269f8f47cc6ed7bfa2e3b134bfbf3489 yet.

The new per-pass gate is a meaningful improvement: it runs inside run_pass, before fetch or dispatch; it covers direct --once invocations; and its provision-then-compare ordering catches a newly created mirror directory on the same filesystem as the state root.

However, the sentinel proves only that the mirror path currently resolves to a filesystem different from the state root. It does not prove that it is still the expected mirror filesystem established at provisioning. That distinction leaves a mount-substitution gap.

1. New P1 — sentinel does not establish expected filesystem identity

The defect is in the distinction between these two properties:
- What the code verifies: the mirror filesystem is different from the state-root filesystem.
- What the repair needs to verify: the mirror is still the particular independent filesystem provisioned and approved for this broker.

At runner run_pass:
1. The runner stats .m0-mirror-independent.
2. If the sentinel is absent or its stat raises an OSError, _sent_dev becomes None.
3. The runner then creates the sentinel on whatever filesystem currently backs the configured mirror path.
4. It compares that filesystem's st_dev with the state root.
5. If they differ, the gate allows the pass to continue.

That leaves this scenario:
1. The originally provisioned mirror volume becomes unavailable.
2. A different filesystem is mounted at the same path, or the path otherwise resolves to a different filesystem.
3. That filesystem has no sentinel.
4. The runner provisions a new sentinel there.
5. Its st_dev differs from the state root, so the runner accepts it and can dispatch.

The runner has detected neither that the original mirror disappeared nor that a different filesystem replaced it. The sentinel travels with the filesystem it is supposed to identify; it is not an independent record of the expected identity.

The current P0-22q tests cover:
- A legitimate independent filesystem.
- A different directory on the state filesystem.
- A stale sentinel resolving on the state filesystem.
- Direct --once execution.

They do not cover replacement by a different filesystem that is also distinct from the state filesystem.

Required repair
1. Establish the expected mirror filesystem identity during provisioning, using an identity that is not stored exclusively on the mirror itself.
2. At each run_pass entry, compare the currently mounted filesystem against that expected identity.
3. Treat a missing or changed identity as exit-4 accounting halt. Do not silently provision a new sentinel during ordinary execution.
4. Add a regression test where the original mirror is replaced by a different filesystem with no sentinel, but that filesystem has a different st_dev from the state root. A fresh process and direct --once must both halt without fetching or dispatching.
5. Retain the existing same-filesystem and stale-sentinel tests.

The setup script can remain responsible for provisioning the sentinel, but the runtime should validate the provisioned identity rather than automatically trusting a newly encountered filesystem.

Relevant sources:
- Runner, per-pass gate
- Setup, sentinel provisioning
- P0-22q tests

2. Re-pin-12 findings disposition

| Previous finding | Rev-14 assessment |
|---|---|
| Per-pass mirror independence check | Partially closed. Same-filesystem and stale-sentinel cases are handled; replacement by another independent filesystem is not. |
| Direct --once bypass | Closed for the tested cases. The gate is inside run_pass, before fetch and dispatch. |
| Provision-then-compare ordering | Closed for first-contact same-filesystem paths. The post-provision comparison catches that case. |
| RequiresMountsFor= | Added. Useful systemd startup protection, but not a substitute for runtime identity validation. |
| Claude's runner-scope concern | Partially addressed. The new gate and tests improve the evidence; the replacement-filesystem case remains untested and unhandled. |

3. Other review checks

Verified at source level — Pin and change scope
- Rev-13 to Rev-14 is four commits ahead.
- The changed implementation files are the runner, setup, tests, and protocol, plus the committed run artifacts and review/archive plumbing.
- The one commit after the Rev-14 code pin changes only the claim-table generator, claim table, and ledger.
- I fetched the revoke script and gate file at both pins. Their Git blob SHAs match exactly.
- The claim-table generator contains per-file post-pin checks for the eight reviewed paths. I inspected the generator; I did not execute it.

Test and gate artifacts — 90 PASS / 0 FAIL / 0 SKIP
I independently recounted the committed Rev-14 suite log: 90 PASS, zero FAIL, zero SKIP, with the expected FAILS: none | SKIPS: none summary. The gates artifact reports TOTAL: 27 FAILS: 0.

I did not run the suite or gates. These are committed artifacts, not fresh execution by this review.

§3.8 trust-boundary statement
The current §3.8 retains the accepted limitation: the broker is a separate account, key, and commit identity on the same physical host, not a hardware root of trust; a colluding owner can alter it. The Rev-14 claim-table generator asserts byte identity with the accepted slice. The filesystem finding above does not require changing that architecture or expanding the threat model.

4. Gate disposition
- Architecture: remains accepted. I am not requesting a second machine, TPM, remote attestation, or a different broker architecture.
- Implementation: one P1 remains: expected mirror identity must be validated, not merely inequality with the state-root filesystem.
- Wave 0: NOT authorized. The same-pin 2/2 voting-member ACCEPT requirement has not been met.
- Wave-0 rulings: still require their own evidence pack and separate 2/2 validation.
- R-4/R-5/R-7: remain recorded exceptions pending the required live evidence.
- DESIGN-REVIEW §10: HARD STOP remains in force.

No owner cutover, C1/C2 preparation, destructive operation, deployment, or ticket execution is authorized by this review.

Bottom line: Rev-14 is a substantial improvement and closes the original same-filesystem fallback hole. But it still trusts a newly appearing, different filesystem as the mirror without proving it is the provisioned one. I would keep the verdict at ACCEPT-WITH-CHANGES and request that single targeted repair before standing ACCEPT.
