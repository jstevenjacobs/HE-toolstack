# Continuation prompt — HE-toolstack Round-07: rev-13 cycle (re-pin-11 verdicts in hand)

Start by loading the skill `he-toolstack-council-repin` (skill_view) — it is the authoritative procedure. Then follow this brief exactly.

## Mission

Run the next narrow repair cycle (rev-13) of the HE-toolstack M0 interview protocol council loop, targeting the re-pin-11 findings below, then issue re-pin-12 aiming for the **2/2 voting ACCEPT** gate at a single declared pin (§9). Do NOT begin Wave 0 work (owner cutover, C1/C2, destructive ops) — the gate is NOT met: Grok ACCEPT, ChatGPT ACCEPT-WITH-CHANGES.

## Repo & environment (all verified as of 2026-11-29)

- Repo: `/opt/data/cache/scratch/HE-toolstack-review`, branch `dp/round-07-m0-interview`, remote GitHub `jstevenjacobs/HE-toolstack` (private).
- Push from container: `git -c core.askpass=/opt/data/.secrets/git-askpass.sh push` (gh CLI exists only on the WSL host, never needed for this loop).
- Council = ChatGPT + Grok (voting), Claude (advisor, runner scope). They cannot fetch — the owner pastes your raw-URL prompt to them and pastes replies back as attachments. Archive replies verbatim to `workflows/adviser-input/round-07/reply-{member}-protocol-repin{N}.md`.
- Environment: python 3.13.5, uid 10000 non-root (authentic EACCES legs). Never auto-patch live systems outside this repo; paper-only council round.

## Current pin state

- Current review/code pin: `585a11506973392ac35ec076bad290da8d7e0c61` (rev-12; code pin == review pin — run artifacts committed INSIDE it). Suite **83 PASS / 0 FAIL / 0 SKIP / exit 0**; gates **27/0**. §3.8 slice sha256[:16] `c91a5b83e83c4235` — byte-identical chain 8509096 = a695398 = 0cbba7d = 585a115; do not touch §3.8.
- HEAD after reply archival: `cfb9ada` (post-pin commits touched ONLY ledger / generator / table / prompt / reply files — reviewed files byte-identical pin..HEAD).
- Key files: `workflows/m0-interview-protocol.md` (title rev-12 — bump to rev-13), `scripts/m0-broker-runner.py`, `scripts/m0-broker-setup.sh`, `scripts/m0-broker-revoke-keys.sh` (frozen), `scripts/qa/test_broker_p0.py`, `scripts/qa/gates_v13.py`, generator pattern `scripts/qa/gen_claim_table_repin12.py` (copy to `gen_claim_table_repin13.py`), ledger `workflows/ledger.md`.

## Required repairs for rev-13 (from the re-pin-11 replies — the verbatim replies are at the bottom of this file)

1. **Setup phase-2 `--verify` invocation lacks `--halt-mirror-dir`** (ChatGPT P1, deployment blocker; also Claude's blocking item). Phase-2 cutover verification calls the runner `--verify` without the mirror path and setup provisions no config file supplying it → setup aborts on its own provisioning. Fix: pass `$HALT_MIRROR` (or provision the broker config) so the real provisioning path passes.
2. **No start-time enforcement of the mirror** (ChatGPT P1 safety + Claude blocking). Service starts before verification; unit has no ExecStartPre. Fix: add `ExecStartPre=… --verify` with the SAME state+mirror paths to the provisioned unit, and verify the mirror/volume is mounted BEFORE creating/starting the service (mkdir at a mountpoint ≠ independent storage — check mountpoint before proceeding). Claude moves to ACCEPT for runner scope if the unit runs `--verify` as ExecStartPre OR run_pass gains a startup mirror check — do BOTH (unit ExecStartPre + startup check in run_pass refusing dispatch with missing/invalid mirror config) to close it for both seats.
3. **Mirror write best-effort after primary success** (ChatGPT P1 durability). Sequence: primary marker OK → mirror write fails → exit 4 → later state-root loss → fresh process unprotected. Fix per ChatGPT's own menu: make mirror-write failure an explicitly RECORDED recovery condition (e.g. `mirror_write_failed: true` in the primary marker + loud log), add a regression leg (primary success + mirror failure + simulated state-root loss + fresh process — assert the recorded condition is visible and the path is honestly bounded), and NARROW the §3.3 residual sentence to include this sequence. Do not overclaim.
4. **Primary `halt_marker.exists()` unguarded** (ChatGPT P1 + Claude NB): wrap in the same explicit OSError handling as the mirror read → fail closed to accounting halt (exit 4), loud log. Add/extend a leg (mirror of P0-22m for the primary path).
5. **Artifact header provenance overstatement** (ChatGPT P1): the header must NOT claim the claim-table import chain performs a fresh suite run — the generator only recounts the committed log. Correct the RUN-MODE/provenance wording to the honest mechanism (working-tree run whose committed bytes are the pin; commit follows immediately; generator re-counts committed artifact).
6. **Claim wording discipline** (Claude NB): anywhere the claim table/prompt says the restart-prevention was "tested", say **the unit text sets `RestartPreventExitStatus=4`; systemd behavior not demonstrated on this rig** (string match on setup script). And in the §3.3 runbook name a REAL separate volume (not /dev/shm, which is test-only).
7. Keep everything else untouched: architecture, §3.8 byte-identical (Grok carry-forward criterion — verify sha256[:16] equality row), no scope creep. Suite families: new legs must be new P0-22x sub-legs or a declared new family; P0-21 stays reserved.

## Cycle procedure (execute mechanically; skill has the full detail)

1. Implement repairs; run suite to green (SKIP = FAILURE; exit `1 if (FAILS or SKIPS) else 0`). Expect ~86+ passes. Re-run gates (27/0). Protocol title rev-13 + changelog row citing re-pin-11 verdicts. Update test docstring result row to cite the committed artifact (rev-9 hygiene — never hardcode counts).
2. Verify §3.8 byte-identity (regex `^\*\*3\.8 —.*?(?=\n## |\Z)`, re.S|re.M → sha256[:16] == c91a5b83e83c4235).
3. Run suite/gates, write run-artifacts (header field **CODE-PIN**, honest RUN-MODE per repair #5), `git add` reviewed files, commit = **rev-13 code pin == review pin** (artifacts INSIDE the pin — this is the accepted provenance pattern). Full 40-char SHA.
4. Copy generator to `gen_claim_table_repin13.py`; update CLAIM_PIN default, rows for the new/changed behavior (one honest row per claim, ALL-match anchors, fail-loud), suite/gates re-counted from committed artifacts at the pin, §3.8 identity row vs `585a115`, per-file post-pin emptiness proof. Run it; expect it to abort several times on your own wrong needles — fix needles against `git show PIN:path` output, never against the claim.
5. Ledger rows `DP-R7-rev13` + `DP-R7-repin12`; copy generated table to `workflows/adviser-prompts/round-07/claim-table-repin12.md`; commit plumbing; push. Get the FULL plumbing SHA (`git rev-parse`) before writing URLs — never guess.
6. Write `prompt-repin-protocol-rev12.md` in `workflows/adviser-prompts/round-07/` following the rev-12 prompt structure: round header incl. Grok carry-forward sentence, declared pin + per-file post-pin proof, raw-URLs at exact full SHAs (protocol, runner, setup, revoke, test, artifacts+header, gates, the three re-pin-11 reply files AT the pin if committed in the pin, else at the archival commit — the replies WERE committed post-pin this time, in cfb9ada; cite that commit for them), embedded table verbatim (byte-equal to committed file), repair-mapping section quoting each adviser item, standing rules §9.
7. Pre-send audit (programmatic, never by eye): every raw-URL in the prompt → curl 200 AND sha256 == `git show`; `git log PIN..HEAD -- <each reviewed file>` empty; embedded table byte-equal. Commit ledger audit note, push.
8. Give the owner ONE raw URL (the prompt file at its own commit SHA) to paste to the council. When replies come: archive verbatim (strip widget-render artifacts only, note in the archive comment header), ledger verdict row, commit, push. 2/2 ACCEPT at one pin = STOP and report — Wave 0 authorization language belongs to the council, not to you; do not start Wave 0 yourself.

## Pitfalls (hard-won; violating any costs a cycle)

- Hermes shutdown-word matcher: terminal HEREDOCS containing "halt" exit -1 → use patch/write_file tools for those edits, or heredoc-free single-quote-safe commands.
- Protocol anchors in the generator MUST be byte-substrings of `git show PIN:file` (e.g. the §3.3 text says "refuses exactly its own line"; there is NO literal "q12-archive" in the protocol; "per-line disposition" is dead wording from a removed draft).
- Ledger table rows are pipe-separated: when patching inside a row, never swallow the ` | ` column separators — re-read the diff after each ledger patch.
- Compressed-context artifacts can leave `[REDACTED…]`-style markers inside on-disk files; if a Python file mysteriously fails to parse, read the raw bytes around the reported line before trusting your memory of what you wrote. Never embed credential strings in claim tables/generators (they trigger redaction machinery that corrupts string literals).
- Test log summary line format is `FAILS: none | SKIPS: none` (the generator asserts equality with that exact shape; suite/gates re-counts are mechanical).
- Suite family probe regex: `check\((?:f?)"P0-(\d+)` — expect 23 families today (P0-21 reserved); new families must be declared.
- Council pins: full 40-char SHAs only. Post-pin commits may touch ONLY plumbing files (ledger/generator/table/prompt/replies). No force-push, no amend-after-push; fix forward.
- Reviewers distrust self-descriptions: cite pinned source, mechanically-generated tables, disclose every provenance shortcut. ChatGPT independently re-diffs pin..plumbing and reads the generator — make claims that survive that.
- After the tool-iteration cap, the loop continues on "keep going" — leave the repo committed+pushed at every break so the next segment starts clean.

## Re-pin-11 council replies (verbatim, archived at cfb9ada in workflows/adviser-input/round-07/reply-{grok,chatgpt,claude}-protocol-repin11.md)

### Grok — ACCEPT

Pin reviewed: 585a11506973392ac35ec076bad290da8d7e0c61

Sources: protocol §3.8; runner EXIT_ACCOUNTING_HALT; test_broker_p0.py (P0-22k/l/m); scripts/qa/run-artifacts/rev12_test_atpin.header. Paper-only.

Q1 — ACCEPT carried forward at this pin?
Yes. ACCEPT stands at this pin.
§3.8 is byte-identical to the wording accepted since rev-3/rev-4 (fetched at this pin; claimed sha256[:16] c91a5b83e83c4235 matches prior accepted slice). Architecture, threat bound, and "no second machine / no TPM / no attestation against the owner" are unchanged.
Rev-12 changes since 0cbba7d stay inside that bound: exit-4 accounting halt with supervisor non-restart, mandatory independent halt mirror, mirror-read fail-closed, corrected STARTED-SAVE narrative, non-vacuous P0-17e2c. Spot-checks:

Area | Anchors at pin
Exit 4 + no auto-restart | EXIT_ACCOUNTING_HALT = 4 (runner L95); daemon exit path; setup unit RestartPreventExitStatus=4
Fresh-process stop on mirror | P0-22k
Mirror mandatory at verify | P0-22l; --verify st_dev / independent-FS checks
Mirror read fail-closed | P0-22m
Suite artifact | PASS-COUNT: 83, FAIL-COUNT: 0, SKIP-COUNT: 0, non-root uid 10000

No architectural expansion. Residual remains exactly §3.8.

Q2 — Pre-send gate
Yes — meets the standing bar.
Code pin == review pin for reviewed paths; fail-loud generator with multi-match anchors; suite/gates re-counted from committed artifacts at the pin; honest RUN-MODE / CODE-PIN provenance. No further process remedy required from this seat for this pin.

Vote
ACCEPT

2/2 voting ACCEPT at this pin ⇒ Wave 0 authorized to begin only (§9): owner cutover sequence, §3.6 multi-leg test, C1/C2 prep via broker, zero destructive ops.
Wave-0 rulings still need their own evidence pack and 2/2 validation before they bind (§2a). R-4/R-5/R-7 remain recorded exceptions until Wave-3 live evidence. DESIGN-REVIEW §10 HARD STOP untouched. No authorization beyond Wave 0 start.

### ChatGPT — ACCEPT-WITH-CHANGES

Round-07 Rev-12 independent review
Pin retrieved: 585a11506973392ac35ec076bad290da8d7e0c61

The uploaded prompt supplies a valid, more specific review pin than the earlier Rev-12 URL attempt. I can now inspect the actual pinned files. I'll treat the prompt's repair descriptions and generated claim table as claims to verify—not as evidence that the repairs work.

The key question is whether Rev-12 really closes the Rev-11 cross-process accounting-halt gap: a fresh broker process must not dispatch after accounting becomes uncertain, even if the primary state-root writes fail. I'm also checking whether the mandatory mirror is actually enforced by the provisioned service, not merely by an isolated --verify invocation.

Preliminary finding: one important failure path is still open
Rev-12 fixes the specific Rev-11 restart scenario when the mirror marker is successfully written: P0-22k launches a separate runner process, with the in-memory latch gone, and checks that the mirror alone blocks dispatch.

However, the runner still treats the mirror write as best-effort when the primary state-root marker succeeds. If the primary marker is durable but the mirror write fails, it logs the mirror failure and continues the halt path. That leaves no independent copy to survive a later loss of the state-root filesystem—the exact reason the mirror is required.

This is not the same as simultaneous loss of both volumes. It is a single mirror-write failure at the moment the halt is recorded, followed by a later state-root loss. I'm checking whether the setup and test evidence close that gap elsewhere before assigning the final severity.

Review results
ACCEPT-WITH-CHANGES

Architecture remains accepted. Rev-12 is a substantial improvement, but I would not vote ACCEPT at this pin. I found two implementation/provisioning issues and one evidence-provenance overstatement that should be corrected before another re-pin.

Q1 — Did Rev-12 close the Rev-11 supervisor-restart blocker?
Yes, for the failure scenario Rev-11 failed to handle.
The important changes are implemented:
- Accounting halt now exits with EXIT_ACCOUNTING_HALT = 4, distinct from publication-pending exit 3.
- The systemd unit sets RestartPreventExitStatus=4, while retaining Restart=on-failure for ordinary failures.
- The daemon exits immediately on accounting halt instead of retrying.
- P0-22k launches a genuinely separate runner process after the in-process latch has been reset. The new process sees the mirror marker, refuses dispatch, and exits 4.
- The test then removes the mirror marker and proves that a fresh process can execute the queued request after owner recovery.
This is the right repair to the specific Rev-11 problem. The new-process test is materially stronger than the previous same-process latch test.
Sources: runner — exit and halt logic, runner — daemon exit, setup — systemd unit, P0-22k.
There is, however, a remaining mirror-durability issue discussed under Q3.

Q2 — Is independent mirror provisioning actually enforced?
Partially. The verification code is good, but the setup integration is incomplete.
The runner's --verify correctly rejects: an unconfigured mirror; a mirror equal to the state directory; a mirror on the same filesystem as the state directory; a mirror that cannot be written. P0-22l tests these cases, including a separate-filesystem success case.
But I found a mismatch in the actual setup path:
1. Phase 1 creates the mirror directory and writes the systemd unit with --halt-mirror-dir.
2. It then executes systemctl enable --now m0-broker, starting the service.
3. The phase-2 cutover verification invokes: sudo -u "$BROKER" /usr/bin/python3 /opt/m0-broker/runner.py --verify — It does not pass --halt-mirror-dir.
The runner's default for that argument is an empty string unless .m0-broker.json supplies a value. The setup script does not create that configuration file. Consequently, on the configuration established by this script alone, phase-2 verification reports that the mirror is not configured and aborts.
There is a second ordering issue: the service is started before the mirror verification. The unit does not use ExecStartPre to enforce the verification before the daemon can run.
Required repair:
- Pass the same $HALT_MIRROR value to the phase-2 --verify invocation, or provision a broker config that supplies it.
- Add an ExecStartPre verification using the same state and mirror paths, so systemd cannot start the broker with an invalid mirror configuration.
- Ensure the required separate filesystem is mounted before creating or starting the service; creating a directory at the mountpoint is not equivalent to mounting independent storage.
Sources: setup phase 2, setup mirror and service provisioning, runner argument defaults and verify.
This is a deployment-blocking defect, although it fails closed rather than permitting an unsafe cutover.

Q3 — Does the mirror provide the independent durability claimed in §3.3?
Not in every path. This is the most important remaining reliability concern.
In write_accounting_halt(), the implementation behaves differently depending on whether the primary marker write succeeds:
- If the primary write fails, the runner attempts the mirror write. This is the behavior exercised by P0-22g and P0-22k.
- If the primary write succeeds, the runner attempts the mirror write as best effort. If that write fails, it logs ACCOUNTING-HALT-MIRROR-FAILED and continues.
That second path matters.
Consider this sequence:
1. The primary state-root marker is written successfully.
2. The independent mirror write fails.
3. The broker exits 4, and systemd correctly leaves it stopped.
4. The state-root filesystem is subsequently lost.
5. An owner later attempts an explicit restart.
There is now no mirror marker to protect the fresh process. This is not the correlated loss of both volumes described as the residual in §3.3; the mirror write failed independently before the state-root loss.
The primary marker and exit-4 behavior still protect the immediate halt, but the claim that the mirror provides an independent stop surviving later state-root loss is too broad.
The suite tests the primary-failure/mirror-success path, the all-durable-paths-failed same-process residual, the fresh-process mirror-success path, and mirror-read failure. I found no test for primary-success/mirror-write-failure followed by state-root loss.
Required repair:
- Prefer making a mirror write failure an explicit, separately recorded recovery condition rather than treating it as a harmless best-effort failure.
- Add a regression test for primary marker success, mirror marker failure, state-root loss, and a fresh process.
- Either prove that the fresh process remains safely blocked until owner recovery, or narrow §3.3's residual statement to include this failure sequence.
Sources: runner — write_accounting_halt, P0-22g through P0-22k, protocol §3.3.
A related, smaller issue: the primary marker check uses halt_marker.exists() without the explicit OSError handling added for the mirror check. I recommend making primary-marker read errors fail closed with exit 4 as well, rather than allowing an unexpected filesystem error to become an ordinary daemon failure and restart path.

Q4 — Were the Rev-11 documentation and test defects corrected?
Yes. I verified the important corrections against the implementation and tests.
Previous issue | Rev-12 assessment
P0-22f overstated its injected failures | Corrected. It now describes counter failure plus primary-marker failure, with the completion record succeeding and no mirror configured for that leg.
P0-22h/i/j descriptions shifted | Corrected. The protocol and tests distinguish post-record state-save failure, pre-spawn started-save failure, and evidence-copy failure.
Pre-spawn STARTED-SAVE-FAILED behavior misstated | Corrected. The request is skipped; the pass continues to the next request.
P0-17e2c assertion was vacuous | Corrected. It requires BUDGET-EXHAUSTED and checks that the refusal record has no status key.
Queue corruption described as a global hold | Corrected. An undecodable queue line is refused individually; subsequent lines continue.
Mirror read failure could fail open | Corrected for the mirror path. P0-22m injects an OSError from Path.exists() and checks that the pass halts.
These are genuine improvements, not just wording changes.

Q5 — Are the suite artifacts and claim-table provenance credible?
Mostly, with one remaining overstatement.
I independently inspected the committed artifacts at the declared pin: Broker test artifact: 83 PASS / 0 FAIL / 0 SKIP; Gates artifact: 27 PASS, 0 FAIL. Committed artifacts inspected; I did not execute the tests or gates.
The claim-table generator is materially improved:
- It reads the committed log at the declared code pin.
- It recounts PASS/FAIL/SKIP lines instead of hardcoding the suite result.
- It checks the summary line against the recount.
- Its anchor helper emits all matching source locations, and its single-match helper rejects duplicates.
- It checks the §3.8 slice and the post-pin file-change boundary.
I independently compared the code pin with the generator/table commit. That comparison shows one commit ahead, changing only the generator, claim table, and ledger. I also independently compared the §3.8 slice at the Rev-12 pin with the accepted Rev-11 slice: they are byte-identical.
One provenance issue remains: the run-artifact header says the claim-table import chain performs a fresh suite run in a worktree checked out at the code pin. The generator I inspected does not execute the suite; it reads and recounts the already-committed log. That recount is useful, but it is not a fresh test run. The header should not claim the generator performed one unless another committed, inspectable step actually does so.
Sources: test artifact, artifact header, gates artifact, generator.

Q6 — Remaining changes
Priority | Finding | Required action
P1 — deployment blocker | Phase-2 --verify does not receive the mirror path established in phase 1. | Pass the configured mirror path and ensure setup verification succeeds on the actual provisioning path.
P1 — deployment safety | The systemd service starts before the independent-mirror verification is enforced. | Add an ExecStartPre verification and ensure the separate volume is mounted before service startup.
P1 — durability | Mirror write is best effort after primary marker success; the claimed residual omits mirror-write failure followed by state-root loss. | Make the mirror failure condition explicit and test the subsequent fresh-process recovery path, or narrow the residual claim.
P1 — fail-closed consistency | Primary marker lookup lacks the mirror lookup's explicit I/O-error handling. | Convert primary-marker read errors into an accounting halt.
P1 — provenance | Header describes a fresh suite run by the claim-table import chain, but the generator only recounts the committed log. | Correct the provenance statement or provide the actual fresh-run mechanism.

Final council position
ACCEPT-WITH-CHANGES
Pin reviewed: 585a11506973392ac35ec076bad290da8d7e0c61
- Rev-11's central supervisor-restart defect is repaired in the tested mirror-success scenario.
- The independent-mirror verification logic is materially improved.
- The Rev-11 test-claim, queue-semantics, and vacuous-assertion issues are corrected.
- The accepted architecture and §3.8 limitation remain unchanged.
- The setup integration and mirror durability claims still need repair.
Wave 0 is NOT authorized. The same-pin 2/2 voting ACCEPT requirement remains unmet. Wave-0 rulings still require their own evidence pack and 2/2 validation. DESIGN-REVIEW §10 HARD STOP remains unchanged.
No owner cutover, C1/C2 preparation, destructive operations, deployment, or ticket execution is authorized.
The next revision should stay narrow: repair the setup verification path, close or accurately bound the mirror-write failure scenario, and correct the run-artifact provenance statement. I do not recommend an architectural redesign.

### Claude (advisor, runner scope) — ACCEPT-WITH-CHANGES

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
