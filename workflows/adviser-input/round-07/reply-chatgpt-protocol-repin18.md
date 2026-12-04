VERDICT: ACCEPT
ACCEPT
 Review pin: 132c92a63ebd45236debc603941f849bf48790d2

Rev-18 closes the blocking P1 from my rev-16 review. The new tests provide positive evidence that the production identity-loading path is used by flagless --once and --verify invocations. I accept the implementation at this pin.
1. Rev-16 P1 — closed
The new P0-22x tests address the exact evidence gap I identified.
Test	Observed assertion	Assessment
x1 — flagless --once	Exit 0, EXECUTED r22x, marker created	PASS
x2 — flagless --verify	VERIFY OK, no VERIFY FAIL	PASS
x3 — mismatch discriminator	Foreign sentinel causes exit 4, MIRROR-NOT-INDEPENDENT, zero dispatch	PASS

Source: P0-22x implementation.

The test uses the real runner main() and the production mirror_identity_load() code path. It supplies no development flag in sys.argv, removes M0_MIRROR_IDENTITY, and patches only the value of IDENTITY_FILE_DEFAULT to a temporary fixture.

That path substitution is a reasonable and adequately disclosed compromise for non-root CI. The test also checks that the real /etc/m0-broker.env is absent, avoiding accidental success against a pre-provisioned host.

Most importantly, x3 is a meaningful discriminator: a foreign sentinel causes the runner to halt because its token does not match the identity read from the fixture. This demonstrates that the identity is actually being read and compared—not merely that the runner happens to dispatch successfully.

I consider the P1 requirement satisfied.
2. Non-blocking evidence correction
I found one overstatement in the P0-22x disclosures.

The test's main22x() uses:
with mock.patch.dict(os.environ), \     mock.patch.object(runner_mod, "IDENTITY_FILE_DEFAULT", str(fp22x)):    os.environ.pop("M0_MIRROR_IDENTITY", None)



mock.patch.dict(os.environ) without clear=True preserves the existing environment. The code removes M0_MIRROR_IDENTITY, but does not remove or assert the absence of M0_RUNNER_DEV_IDENTITY_FILE.

Consequently, the header and claim-table statement that the environment is isolated and that both variables are asserted absent is stronger than the actual test.

Sources:
- P0-22x environment handling
- Run header disclosure
This does not reopen the P1: the development environment variable is only consulted when the development opt-in is enabled, and the test's argv does not enable it. The production fixed-path branch is still exercised.

I recommend either explicitly removing and asserting the absence of M0_RUNNER_DEV_IDENTITY_FILE, or narrowing the header and claim-table wording to describe exactly what is isolated. This is a test-evidence precision issue, not a production-path blocker.
3. Other findings and carry-forward
Rev-17 P1-1 — setup permission normalization: Still fixed. The unconditional chown root:"$BROKER" and chmod 0640 remain after the create-or-preserve branch. P0-22w executes the extracted setup block against the old 0600-file condition, with the non-root ownership substitution disclosed.

Setup normalization

Privileged ownership verification: Still not demonstrated in CI. The header explicitly discloses that root:broker ownership of the real /etc file cannot be verified by the non-root test environment. I accept that limitation; it is not a new blocker.

Claude NB3 — token exposure during setup: Remains open and deliberately unpatched. I verified that setup still creates the identity file using printf before applying the restrictive mode, without first setting a restrictive umask. The token is also passed in the sentinel-provisioning command line. Claude classified this as non-blocking, and I agree it does not invalidate this test-only re-pin. It should remain a recorded fix-forward item, not silently disappear.
4. Pin, artifacts, and counts
I independently checked the commit relationships:
Comparison	Result
c93aa3f8 → 132c92a6	8 commits; test suite and run artifacts added/modified, with reply and prompt/plumbing files
132c92a6 → 7f94b7a8	1 commit; generator and claim table
7f94b7a8 → 0676923f	1 commit; claim table relocated and ledger updated

The comparison confirms that the runner, setup, protocol, revoke script, and gates were not changed in the rev-18 code pin. The generator also contains explicit per-file identity checks and a §3.8 slice-hash check. I inspected those assertions but did not execute the generator.

I independently recounted the committed test log:
107 PASS
0 FAIL
0 SKIP

The gates artifact reports 27 total, 0 failures.

The header accurately distinguishes the suite execution from the later generator recount. I did not run the suite, gates, or generator; this was a paper review of the pinned source and committed artifacts.
5. Gate disposition
- Architecture: Accepted; no architectural change or redesign required.
- Implementation: ACCEPT at 132c92a63ebd45236debc603941f849bf48790d2.
- §3.8: The protocol is unchanged from rev-17, and the generator asserts the previously accepted slice hash c91a5b83e83c4235.
- Grok: The rev-16 ACCEPT and unchanged §3.8 support the carry-forward argument. However, the rev-16 reply is not itself a new rev-18 vote; Grok must explicitly re-assert ACCEPT at this same pin for the voting gate.
- Wave 0: NOT AUTHORIZED until both voting members have ACCEPT at this exact pin.
- Wave-0 rulings pack: Still requires its own separate 2/2 validation.
- R-4/R-5/R-7 and DESIGN-REVIEW §10: Existing exceptions and hard stop remain in force.
No owner cutover, C1/C2 preparation, destructive operations, deployment, or ticket execution is authorized by this review. 

Bottom line: The rev-16 P1 is closed. The fixed-path positive tests are sufficient for my ACCEPT. The environment-disclosure wording should be tightened, and Claude's setup exposure note should remain tracked, but neither warrants another implementation re-pin before this ACCEPT can count toward the council vote.

