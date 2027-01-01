# M0 Interview Protocol (Round-07) — rev-27

**Purpose.** Progress through the M0 gate with the human operator contributing only judgment (plus the bounded owner-run cutover sequence, §3.1), never mechanical labor. Every mechanical act — typing commands, running drills, hashing outputs, drafting evidence — runs through the plan-gated broker (§3) or is verified by the council. This protocol is a PROCESS design: it changes no ticket, no gate, no §9 row, no D-number, grants no authorization, and changes no council standard (evidence rules, 2/2 verdicts, three-state discipline, §9 exceptions, DESIGN-REVIEW §10 HARD STOP all unchanged). It defines who does what during M0 execution and what counts as evidence. The operator's total contribution across all of M0 is: ~20 sentences of authority (one per approval/ruling/signature, verbatim), one cold-session paste plus one challenge response, one archive fetch, and the bounded owner-run cutover sequence with the owner's own hands (§3.1, counted honestly in §8). Nothing else typed into a shell, nothing manually assembled.

**rev-2.** Council round-1 at pin `fd024d8f`: Grok ACCEPT-WITH-CHANGES (amendments 1–4) and ChatGPT ACCEPT-WITH-CHANGES (amendments 1–5). All adopted; source replies in `workflows/adviser-input/round-07/`.
**rev-3.** Council round-2 at pin `2951d35`: Grok ACCEPT (amendments 1–4 verified adopted; §3 residual accepted as bounded to the single-operator threat model) + ChatGPT ACCEPT-WITH-CHANGES (Q3: §3 must specify an execution broker + independently controlled capture so Hermes cannot control the evidence boundary, plus a bypass-detection test). Rev-3 implements that design on existing infrastructure: a dedicated m0broker account, plan-gated execution, evidence-repo write separation, §3.6 cutover test — and keeps Grok's limitation statement as §3.8. Nothing else in the protocol changes. Rev-3 goes to council re-verification; both members must ACCEPT the same pin.
**rev-4.** Council re-pin-2 at pin `cf4a804`: Grok **ACCEPT** (§3.8 limitation preserved; §8 labor honesty accepted; Q4 sequencing confirmed) + ChatGPT **REJECT** — architecture accepted, implementation rejected: plan authorization was a recomputed digest rather than a verified owner signature, runner failure paths unchecked, evidence could fail to publish silently, setup labor understated, credential revocation unproven. Rev-4 is that narrow implementation repair, per ChatGPT's own instruction ("no architectural redesign… no second machine, TPM, or remote-attestation infrastructure"). All seven required repairs are implemented and exercised by `scripts/qa/test_broker_p0.py` (8/8 green, real `ssh-keygen -Y` signatures + real git remotes, no mocks). Source replies archived in `workflows/adviser-input/round-07/`. Rev-4 goes to re-pin-3; both members must ACCEPT the same pin.
**rev-5.** Council re-pin-3 at pin `1ce2b3c`: Grok **ACCEPT — stands at this pin** (§3.8 substance unchanged; every rev-4 delta assessed as implementation repair inside the accepted architecture; no change required) + ChatGPT **REJECT — narrower** (architecture, §3.8, plan authorization, capture fields all ACCEPTED items; five implementation P0s block: in-memory processed-set ⇒ replay after restart; no uncertain-execution recovery; blanket authorized_keys emptying could strand owner access; per-fingerprint re-probe promised not implemented; malformed queue lines vanish silently; plus P1s: §6 labor-count inconsistency, `--once` claimed but absent — a false claim in the re-pin-3 prompt, recorded honestly — public retention repo unprotected). Rev-5 is the targeted reliability repair ChatGPT recommended: durable execution-state lifecycle (`started`/`executed`/`published`, UNPROVEN on uncertain outcomes, never automatic re-execution), disposition-for-every-line, selective by-fingerprint revocation with declared owner recovery + per-credential verification record, real `--once`, public-repo protection contract, §6 count fixed. Test suite expanded to 11 scenarios / 18 assertions, all green. Source replies archived in `workflows/adviser-input/round-07/`. Rev-5 goes to re-pin-4; both members must ACCEPT the same pin.
**rev-6.** Council re-pin-4 at pin `85090961562649a16885c382b5be5e9520810d97`: ChatGPT **REJECT — rev-5** (four P0 implementation repairs demanded beyond what rev-5's text delivered: fsync durability of the durable ledger, artifact pinning verified BEFORE spawn, request-ID collision handling, inventory-wide expected-state verification with strict recovery-declaration grammar) + Claude (advisor seat, runner scope) **ACCEPT-WITH-CHANGES** (four conditions: artifact digests in the signed plan verified pre-spawn; `max_runs` use-budget keyed to plan+argv digest; plan ABSENT ⇒ PENDING not refusal; spawn OSError ⇒ definite record not UNPROVEN) + Grok **ACCEPT — stands** (§3.8 byte-identical; no change required). Rev-6 is the targeted implementation repair of those inputs, no architecture change: `durable_write` fsyncs file AND parent directory; plan commands carry pinned `artifacts` + `max_runs` and the runner verifies digests and enforces the use-budget BEFORE spawning; reused request ids with different line content produce an explicit `ID-COLLISION` refusal preserving both request-line hashes; plan-absent requests stay PENDING (absence never blacklists an id); spawn-OSError writes a definite never-executed record; revocation verification becomes inventory-wide with `EXPECTED=… OBSERVED=… OK|FAIL` consolidated into `cutover-verification.txt`, strict `local-console | keep:<SHA256:fpr>` recovery grammar (the old `recovery:<fpr>` form is REMOVED and refused — §3.1), and an inventory-less run FAILS by design. The re-pin-4 prompt's false claims are recorded honestly: P0-12…P0-17 were named in the docstring but had NO bodies at that pin, and P0-11 asserted rev-5 output strings — fixed here. Test suite now 17 scenarios / 31 assertions, all green against real `ssh-keygen -Y` signatures and real git remotes (no network mocks). Source replies archived in `workflows/adviser-input/round-07/`. Rev-6 goes to re-pin-5; both voting members must ACCEPT the same pin.
**rev-7.** Council re-pin-5 at pin `3f3b04a3ea0a83afd4964e1a17287467a0121988`: Grok **ACCEPT — stands** (§3.8 byte-identical; claim→code→test one-to-one; process-hygiene rule proposed — every future prompt claim cites `path:symbol` or test-id + anchor at the declared pin, and a claim→evidence table generated FROM the pin) + ChatGPT **REJECT — rev-6** (three P0 blockers: ID-collision check must run BEFORE every lifecycle branch including `started`; recovery must read the durable record BEFORE classifying `started` as UNPROVEN — a `spawn_succeeded:false` record is a definite failure; corrupted use-budget must FAIL CLOSED. Plus P1s: explicit inventory-less regression test; honest atomicity claims for P0-12b; accurate test inventory; adopt claim-to-source verification) + Claude (advisor seat, runner scope) **ACCEPT-WITH-CHANGES** (1 required: a PRESENT-but-unsigned/signature-FAILED plan must never write terminal refusals — queued requests stay PENDING for a later valid signature, and P0-1/P0-2 must change to match; 5 non-blocking: per-command budget key, catch-all spawn exceptions, §3.3 residual trust base, "no mocks" docstring correction, per-line queue decode so one bad byte can't stop a pass). Rev-7 is the targeted reliability repair ChatGPT itself recommended as FINAL (no architecture change — identity, execution certainty, authorization limits): (1) the ID/hash comparison now precedes ALL status handling including `started` — a collision against a crashed request preserves both hashes as `ID-COLLISION` and records the original's uncertainty separately (P0-8c, P0-13c/d); (2) restart recovery inspects the durable record before UNPROVEN classification — `spawn_succeeded:false` recovers as the definite failure it documents (P0-18), and the spawn catch is broadened to ANY exception so a crash mid-handler cannot fake uncertainty (P0-17c); (3) usage-ledger state is fail-closed — missing = zero, valid = recorded, corrupt = integrity refusal, never a fresh allowance (P0-19); plus Claude's required change: absent/unsigned/signature-failed/unreadable plan ⇒ UNVERIFIABLE ⇒ PENDING, never terminal (P0-1 rewritten, P0-2c added — resign supersedes), per-command budget keying (budget survives plans that add other commands), full new-directory-chain fsync on nested first writes (P0-12c), byte-read + per-line-decode queue (one bad byte refuses only its own line — P0-9b), explicit inventory-less fail-closed test (P0-11e) with the revoke script's rev-6 WARN+proceed path REMOVED (unset inventory now REFUSES the run), post-sign budget re-check before dispatch, `spawn_succeeded:false` never-spawned attempts excluded from budget. The re-pin-5 prompt's own false claims are recorded honestly here: P0-12b was claimed to exercise concurrent readers (it asserts the completed atomic write only — the claim is corrected, the test stays honest at what it checks); P0-11b2 was claimed to be the inventory-less test (it actually tests a declared-but-absent recovery key — the real inventory-less regression is NEW P0-11e); and the suite was claimed to run "a real sshd" for revocation legs (it does not — revoke tests operate on temporary authorized_keys files + real `ssh-keygen`; corrected in the test docstring). Test suite now 19 scenarios / 45 checks, **45 PASS / 0 FAIL**, gates 27/0, against real `ssh-keygen -Y` signatures and real git remotes (real rejecting pre-receive hook; no network; `unittest.mock` used ONLY to count `os.fsync` calls and trap one spawn-exception injection — corrected wording). §3.8 byte-identical to the accepted slice (diff-verified against `8509096`). Rev-7 goes to re-pin-6; both voting members must ACCEPT the same pin.
**rev-8.** Council re-pin-6 at pin `6c19da3dda22cba681ab69d5ae530e214e56fa49`: Grok **ACCEPT — stands** (§3.8 byte-identical since the accepted slice; every anchor verified at the pin; claim→evidence table format confirmed as a standing pre-send gate) + ChatGPT **ACCEPT-WITH-CHANGES** (1 blocking: P0-17d — a command that DID spawn but whose output decode failed (invalid UTF-8 under `text=True`) was caught by the rev-7 catch-all and written as `spawn_succeeded:false` — an executed command with NO budget consumption, so a restart could re-execute it, bypassing the use-budget; plus 3 non-blocking P1s: `Ledger.load` swallow, `_sync_dir_chain` docstring honesty, structurally-invalid-but-parsable budget/usage JSON silently treated as zero) + Claude (advisor seat, runner scope) **ACCEPT-WITH-CHANGES** (2 blocking: the same spawn/decode budget bypass, and a docstring/body mismatch — P0-16c named in the test docstring with no body, breaking the one-to-one claim→test rule Grok's process-hygiene rule requires; 1 non-blocking: corrupt-but-unreadable request-state file was treated as “never seen” → re-execution hazard). Rev-8 is the targeted repair of those inputs, no architecture change: (1) spawn is split — `subprocess.Popen` CONSTRUCTION is the only definite never-started path (no budget consumed); a failure after construction (communicate timeout hit, output decode) is recorded as EXECUTED-with-error and `bump_usage` runs, so an executed command can never consume zero budget (P0-17d/d2/d3); output is captured as bytes and decoded lossily (`errors=“replace”`) so decode can no longer fail at all; (2) docstring/body parity restored — the phantom P0-16c entry is removed; the behavior it named (bad-signature plan → PENDING → later valid signature executes) is covered by P0-9c/P0-9c2, which the docstring now names (Claude blocking 2); (3) fail-closed corrupt-state everywhere: `usage_count` returns an explicit `CORRUPT:` sentinel for structurally-invalid-but-parsable JSON (e.g. `[]`, `null`) instead of reading zero (ChatGPT 3A, P0-20d), `record_history_count` returns `CORRUPT:<file>` for unreadable/unshape-valid history records → dispatch refuses `BUDGET-STATE-CORRUPT` and never silently decrements (ChatGPT 3B, P0-20e; the corrupt record standing also refuses EVERY later dispatch until the owner removes it — proven in-test), `Ledger.load` of a corrupt request-state file yields an `unreadable-corrupt` sentinel that `run_pass` HOLDS (`LEDGER-STATE-CORRUPT`, never executed, never treated as unseen) (Claude non-blocking 1, P0-20f); plus `verify_plan` rejects a non-object plan / non-list `commands` as UNVERIFIABLE→PENDING rather than crashing (ChatGPT re-pin-6 P1, P0-9d), and the `_sync_dir_chain`/`durable_write` docstrings now state the 16-ancestor-level cap honestly (ChatGPT 3B wording). Test suite now 22 scenarios / **57 checks, 57 PASS / 0 FAIL**, gates 27/0, against real `ssh-keygen -Y` signatures and real git remotes (real rejecting pre-receive hook; no network; `unittest.mock` used ONLY to count `os.fsync` calls and trap spawn-exception injection — P0-17c now traps `subprocess.Popen` construction, matching the rev-8 code). §3.8 byte-identical to the accepted slice (diff-verified against `6c19da3`, itself diff-verified against `8509096`). Rev-8 goes to re-pin-7; both voting members must ACCEPT the same pin.
**rev-9.** Council re-pin-7 at pin `a695398`: Grok **ACCEPT — stands** (§3.8 byte-identical confirmed by independent fetch at the pin; the claim→evidence-table pre-send gate meets the process bar; Wave-0-start scope restated) + ChatGPT **ACCEPT-WITH-CHANGES** (1 P0 blocker: an exception raised INSIDE the `TimeoutExpired` cleanup (`kill()`/reap failing) escaped the handler before `bump_usage` and the durable record — the child ran, no record, budget unconsumed, a fresh id re-executed the same signed command; 3 P1 non-blocking: `Ledger.load` missed `OSError` (unreadable state file crashed the pass) and treated valid-JSON-non-object as unseen, the claim table's suite row cited a scratch-dir log instead of a committed artifact and hardcoded the check count, P0-9c2 anchor wording) + Claude **ACCEPT-WITH-CHANGES** (1 blocking: corrupt usage/history `BUDGET-STATE-CORRUPT` was a TERMINAL refusal — the same-ID recovery re-pin-4 cond. 3 requires was impossible after the owner repaired the file, and the tests hid it by re-queuing a fresh id; 4 non-blocking: `UnicodeDecodeError` escaped `verify_plan` (invalid-UTF-8 signed plan crashed every pass), `digest_artifacts` crashed on an unreadable artifact, the post-spawn generic handler never killed/reaped the child, the test docstring pinned `b134df3` — not a reviewed pin — and named a scratch log). Rev-9 is the targeted repair, no architecture change: (1) the ENTIRE post-spawn region after a successful `Popen` construction is guarded end-to-end — `exit_code`/`err` bound before the try, timeout cleanup failures folded into the recorded error at the site, the generic post-spawn handler kills+reaps the child, and `bump_usage` + a durable `spawn_succeeded: true` record follow on EVERY path (P0-17e/17e2: a timeout whose `kill()` itself raises still consumes budget and stays durable; the same signed command is `BUDGET-EXHAUSTED` for a fresh id); (2) corrupt usage / corrupt execution-history state is retyped from terminal refusal to HOLD — `BUDGET-STATE-CORRUPT` logs loudly, executes nothing, writes NO disposition, and after the owner repairs the file the SAME request id runs again (P0-19a/b, P0-20d/e/e2 rewritten to hold semantics with repair-then-rerun-same-ID legs; a corrupt broker-local file must never permanently blacklist a request the way a corrupt plan never blacklists — Claude blocking); (3) `Ledger.load` catches `OSError` and rejects non-object JSON with the `unreadable-corrupt` hold sentinel (P0-20g/20h), `Ledger.pending` skips corrupt state files safely during publication, `verify_plan` catches `ValueError` so an invalid-UTF-8 signed plan yields PENDING not a crash (P0-9e), `digest_artifacts` records `UNREADABLE` for an unreadable artifact instead of crashing; (4) claim hygiene: the test docstring's result row now cites the run artifact COMMITTED at `scripts/qa/run-artifacts/` with the review pin recorded in the artifact header (no hardcoded counts, no scratch logs), and the claim-table generator reads the suite row from that artifact. Test suite now 20 scenarios / **63 checks, 63 PASS / 0 FAIL** (new P0-17e/17e2, P0-20g/20h, P0-9e), gates re-run at the rev-9 pin, against real `ssh-keygen -Y` signatures and real git remotes (real rejecting pre-receive hook; no network; `unittest.mock` used ONLY to count `os.fsync` calls and trap spawn/timeout injection — P0-17e traps `subprocess.Popen` IN-PROCESS, argv-scoped, matching the rev-9 code). §3.8 byte-identical to the accepted slice (diff-verified against `a695398`, itself verified against `6c19da3` and `8509096`). Rev-9 goes to re-pin-8; both voting members must ACCEPT the same pin.
**rev-10.** Council re-pin-8 at pin `0d156d7`: Grok **ACCEPT — stands** (§3.8 byte-identical verified at the pin) + ChatGPT **ACCEPT-WITH-CHANGES** (1 blocking P0: post-spawn ACCOUNTING failure — `bump_usage` or the durable completion-record write raising — was caught by the rev-9 generic handler but only halted the CURRENT pass; a daemon retry or systemd restart walked past it and handed a fresh id a free re-execution of an already-run command, so the halt must fail closed ACROSS passes; 3 non-blocking: budget-consumption proof in P0-17e2 was inferential, gate/suite SKIP-as-masquerade, stale over-claim comment) + Claude **ACCEPT-WITH-CHANGES** (2 blocking: `UnicodeDecodeError` escapes the ledger/state/history reads — a child that prints non-UTF-8 crashes every later pass, a subclass of `ValueError` invisible to the `OSError` catches; the accounting-failure halt likewise in-pass only — same across-pass gap; 4 non-blocking incl. lossy-decode evidence and docstring hygiene). Rev-10 is the targeted repair, no architecture change: (1) accounting failure at the spawn→durability boundary is now fail-closed ACROSS passes — a durable `accounting-halt.json` marker in the state root, written at EVERY post-spawn accounting-failure site (`write_accounting_halt`), and its mere existence blocks ALL dispatch at the top of `run_pass` (exit 3, publication withheld): neither a daemon retry nor a restart can hand any id another attempt until the owner repairs the ledger, confirms the affected child outcome, and removes the marker; a failed counter write STILL writes the durable completion record (flagged), so record-history accounting — the second ledger — exhausts the budget for fresh ids even after the marker is cleared (P0-22a/b/c/d); (2) `UnicodeDecodeError` is folded into the corruption class at every ledger read — `load`/`pending`/`record_history_count`/the started-branch record read (rev-9 caught ONLY malformed JSON there) — and the publish copy-loop is BYTE-EXACT `read_bytes`/`write_bytes` (an undecodable evidence file is copied verbatim, never decoded; P0-22e surfaced this fifth site live), lossy child-output decode evidence asserted (P0-23); (3) proof hygiene: P0-17e2b proves `bump_usage` EXECUTES during a real spawn with a mechanical +1 counter delta (no longer inferred from a later budget refusal), the suite harness treats any SKIP as a FAILED archive run (non-zero exit — council evidence requires every scenario executed), and the stale rev-9 comment claiming the restart UNPROVEN path 'catches' finally-reaped children is corrected to what it actually protects (no re-execution, NOT no silent accounting loss). Test suite now 25 scenario-ids / **71 checks, 71 PASS / 0 FAIL / 0 SKIP**, against real `ssh-keygen -Y` signatures and real git remotes (real rejecting pre-receive hook; no network; `unittest.mock` used ONLY for `os.fsync` counts and argv-scoped in-process spawn/accounting injection). §3.8 byte-identical to the accepted slice (diff-verified against `0d156d7`, itself chain-verified to `a695398`, `6c19da3`, `8509096`). Rev-10 goes to re-pin-9; both voting members must ACCEPT the same pin.
**rev-11.** Council re-pin-9 at pin `463ebe3`: Grok **ACCEPT — stands** (paper-only re-check at the pin: §3.8 byte-identical, spot-checks of P0-17e2/22/23/24 anchors match the committed artifact (71/0/0, non-root run-env); Wave-0-start scope restated) + ChatGPT **ACCEPT-WITH-CHANGES** (1 blocking P0: the halt marker write itself is best-effort — if `durable_write` fails at the halt site (full disk) the marker never lands, a fresh-id request in a NEW process executes anyway, and the daemon slept 60s on rc 3 and retried on the same broken disk; demanded the halt fail stop even when the marker cannot be persisted, with a regression leg injecting simultaneous usage + record + marker write failures and a fresh-id run that must not execute; 4 P1 non-blocking: P0-17e2 exact-usage-file proof leg (P0-17e2b doesn't replace it), claim-table generator provenance (hardcoded wrong pin, comparison not using the parsed artifact SHA), claim wording accuracy (P0-23 'runs' → 'is held'; P0-22c described as counter repair when the test leaves the counter unwritten), missing dedicated state-save-failure regression leg) + Claude **ACCEPT-WITH-CHANGES** (1 blocking: the same across-process halt gap — best-effort marker, no in-process latch, daemon retry walk-past; 4 non-blocking: §3.3 must STATE the double-failure residual and the owner-clears-halt runbook with use_key/argv recorded in the marker, prompt row-10 P0-23 wording, daemon rc 3 immediate exit, started-save site outside try). Rev-11 is the targeted repair, no architecture change: (1) the halt itself fails stop — module-level `ACCOUNTING_LATCH` set inside `write_accounting_halt` and checked at every `run_pass` entry (an unpersistable marker still holds the process), an independent durable mirror `--halt-mirror-dir` written at the END of the halt path (a mirror failure can never abort the primary marker; both paths checked at pass entry AND by the daemon), daemon exits IMMEDIATELY on accounting-halt rc 3 (no sleep-retry), all three halt call-sites now pass `use_key` + full `argv` into the marker so the owner confirms THAT command's side effects before clearing (P0-22f/22g/22g2); (2) publish correctness — rev-10's own P0-22e guard surfaced that the publish tail blindly marked every pending id `published` regardless of copy outcome: an `OSError` copy now logs `PUBLISH-COPY-FAILED`, the id keeps a non-`published` state, and the pass exits 3 for a later retry; the `started` save (previously OUTSIDE the try) is guarded — `STARTED-SAVE-FAILED` → accounting halt, never a full-disk crash-loop (P0-22h/22i/22j); (3) proof hygiene: P0-17e2c executes the exact isolated-budget leg (sole usage file == 1 canonically, all other usage files + spawn-succeeded records deleted, fresh id refused `BUDGET-EXHAUSTED` from the surviving evidence), P0-22h adds the dedicated state-save-failure leg, P0-24 adds the pid-gone enhancement, claim-table row texts corrected (P0-23 held-not-runs, P0-22c history-based), generator re-written to take the declared review pin as its source, to drive the code-identity comparison from the artifact-header SHA it parses, and to run anchors against `git show <PIN>:file`. Test suite now **80 checks, 80 PASS / 0 FAIL / 0 SKIP** (new P0-17e2c, P0-22f/22g/22g2/22h/22i/22j), gates re-run at the rev-11 pin, against real `ssh-keygen -Y` signatures and real git remotes (real rejecting pre-receive hook; no network; `unittest.mock` used ONLY for `os.fsync` counts and argv-scoped in-process spawn/accounting injection — P0-22f traps usage/record/marker/mirror writes together, argv-scoped, matching the rev-11 code). §3.3 now states the double-failure residual, the independent-mirror design, and the owner recovery runbook (ChatGPT + Claude re-pin-9 §3.3 requests). §3.8 byte-identical to the accepted slice (diff-verified against `463ebe3`, itself chain-verified to `0d156d7`, `a695398`, `6c19da3`, `8509096`). Rev-11 goes to re-pin-10; both voting members must ACCEPT the same pin.
**rev-12.** Council re-pin-10 at pin `0cbba7d`: Grok **ACCEPT — stands** (§3.8 byte-identical; suite row matches the committed artifact 80/0/0 non-root) + ChatGPT **ACCEPT-WITH-CHANGES** (1 blocking P0: under `Restart=on-failure` the accounting halt's exit 3 makes systemd RESTART the broker — the in-process latch dies with the process, and when the mirror was never configured `--verify` passed anyway, so the §3.3 cross-restart stop was not true of the deployed config; demanded a supervisor-visible halt distinct from pending-publish retry AND an enforced mirror in provisioning; 7 P1: rows 6/7/8/17/25 claim wording, vacuous P0-17e2c assertion `"refused" in (r17e3.get("status","") or "refused")` always true, anchor helper first-match-only, artifact header field naming) + Claude **ACCEPT-WITH-CHANGES** (blocking: §3.3's queue narrative — a malformed line does NOT hold the whole queue, per-line processing continues, only the PENDING skip is in-order — and the P0-22f row overclaiming four injected failures when the leg injects counter + halt-marker only; non-blocking: `Path.exists()` on a stale network mount raises OSError unguarded at the mirror check, SPAWN-FAILED record write unguarded). Rev-12 is the targeted repair, no architecture change: (1) `EXIT_ACCOUNTING_HALT = 4` — the accounting halt exits with its own status and the provisioned systemd unit sets `RestartPreventExitStatus=4` (pending-publish keeps rc 3 + restart-retry, which is safe); (2) the mirror is a PROVISIONING REQUIREMENT — `--verify` FAILS unless `--halt-mirror-dir` is configured, writable, and on a different `st_dev` than the state root, setup provisions it, and an unreadable mirror is a halt (fail closed); (3) the fresh-process stop is now TESTED, not narrated — P0-22k: whole state root unwritable, latch reset, a genuinely fresh runner process refuses a fresh id rc 4 on the mirror alone, owner clears → dispatches; P0-22l enforces the --verify gate; P0-22m covers the stale-mount fail-closed; (4) proof honesty — P0-17e2c assertion fixed (refusal record has NO status key; checks `BUDGET-EXHAUSTED` reason + absence), P0-22f description states exactly its two injections, §3.3 rewritten to the true per-line queue semantics, SPAWN-FAILED write guarded, all halt log strings moved 3→4. Test suite now **83 checks, 83 PASS / 0 FAIL / 0 SKIP** (new P0-22k/22l/22m), gates 27/0, against real `ssh-keygen -Y` signatures and real git remotes (real rejecting pre-receive hook; no network; `unittest.mock` used ONLY for `os.fsync` counts and argv-scoped in-process spawn/accounting injection). §3.8 byte-identical to the accepted slice (diff-verified against `0cbba7d`, itself chain-verified to `463ebe3`, `0d156d7`, `a695398`, `6c19da3`, `8509096`). Rev-12 goes to re-pin-11; both voting members must ACCEPT the same pin.
**rev-13.** Council re-pin-11 at pin `585a115`: Grok **ACCEPT — stands** + ChatGPT **ACCEPT-WITH-CHANGES** (repairs: the `--verify` gate is only as strong as whoever remembers to run it — demanded start-time enforcement; the mirror-write failure after a primary halt success must be a RECORDED recovery condition with its residual honestly bounded, not prose-overclaimed) + Claude **ACCEPT-WITH-CHANGES** (blocking: the unit runs no `--verify` and the runner has no startup check, so a host reboot into an unprovisioned config resumes dispatching; non-blocking: primary-marker `Path.exists()` unguarded, runbook should name a REAL separate volume over `/dev/shm`). Rev-13 is the targeted repair, no architecture change: (1) START-TIME ENFORCEMENT — the provisioned unit gains `ExecStartPre=… --verify --state-dir … --halt-mirror-dir …` and every `run_pass` entry carries its own gate: mirror equal to the state root ⇒ rc 4 `MIRROR-CONFIG-INVALID`, zero fetch/spawn (P0-22n); an unconfigured mirror is a legal degraded mode under the 2026-12-31 owner ruling (rev-27), logging `MIRROR-OPTIONAL-UNCONFIGURED` — closes Claude's blocking condition for every CONFIGURED mirror at BOTH enforcement points; (2) the PRIMARY marker read is fail-closed like the mirror read — `OSError` ⇒ rc 4, loud `PRIMARY-MARKER-READ-FAILED`, error recorded on the mirror (P0-22o); (3) mirror-write failure after primary success re-annotates the primary marker `mirror_write_failed=true` + error, logged loud, and P0-22p PROVES the bounded residual rather than asserting it (annotation wiped with the root, mirror empty, fresh process demonstrably dispatches — the exact single-point sequence §3.3 now names); (4) §3.3 rev-13 + setup wording name a REAL separate durable volume and state that `tmpfs`/`/dev/shm` are stand-ins in tests, NOT acceptable in production; phase-2 verify reads mirror/state back from the provisioned unit (the unit is the provisioning record) and a st_dev-equal abort names SAME filesystem in phase 1. Test suite now **86 checks, 86 PASS / 0 FAIL / 0 SKIP** (new P0-22n/22o/22p; every in-process ledger leg re-pointed at provisioned mirrors — the gate is exercised, never weakened), gates 27/0, against real `ssh-keygen -Y` signatures and real git remotes (real rejecting pre-receive hook; no network; `unittest.mock` used ONLY for `os.fsync` counts and argv-scoped in-process spawn/accounting injection). §3.8 byte-identical to the accepted slice (diff-verified against `585a115`, itself chain-verified to `0cbba7d`, `463ebe3`, `0d156d7`, `a695398`, `6c19da3`, `8509096`). Rev-13 goes to re-pin-12; both voting members must ACCEPT the same pin.
**rev-14.** Council re-pin-12 at pin `c1c8d3e`: Grok **ACCEPT — stands** (§3.8 byte-identical, claim→code→test one-to-one, suite row matches the committed artifact 86/0/0) + ChatGPT **ACCEPT-WITH-CHANGES** (1 new P1: independence is verified only at provisioning/start — after startup the mirror volume can unmount and re-expose an empty underlying directory on the state filesystem, and a direct `--once` run bypasses `ExecStartPre` entirely, so the cross-restart stop degraded back to a start-time property; demanded per-`run_pass` verification that the configured mirror is on a DIFFERENT filesystem than the state root, with regress cases for same-fs-different-dir, previously-independent mirror becoming unavailable, a fresh process hitting that condition, and the direct `--once` bypass) + Claude **ACCEPT** (runner scope; NB1: a same-filesystem FIRST pass must not slip through a stat-before-provision check). Rev-14 is the targeted repair, no architecture change: (1) PER-PASS INDEPENDENCE — every `run_pass` entry gates on a durable sentinel `.m0-mirror-independent` inside the mirror: stat sentinel → `st_dev` equal to the state root ⇒ rc 4 `MIRROR-NOT-INDEPENDENT`, zero fetch/spawn; absent ⇒ provision the sentinel, then RE-COMPARE (provision-then-compare, closing Claude NB1); provisioning write fails ⇒ halt fail-closed; state-root stat fails ⇒ halt — independence unprovable is never a miss; (2) the provisioned unit gains `RequiresMountsFor=$HALT_MIRROR` and setup writes the sentinel at provisioning, so a systemd start needs the mount while the per-pass gate owns everything after start, direct `--once` included; (3) test proof — new P0-22q: control leg (fresh process provisions on the independent fs and dispatches), cases (a)+(d) (direct `--once`, same-fs different-dir mirror ⇒ rc 4, post-provision compare catches the first-contact write), cases (b)+(c) (fresh process, stale sentinel resolving on the state fs ⇒ rc 4 on the sentinel stat itself, no provisioning trust), restore leg (same pending queue dispatches exactly once each the moment the independent mirror is back — gate is config-conditional, not sticky); P0-22k additionally asserts the provisioned unit text contains `RequiresMountsFor=` and the sentinel name; every mirror fixture moved to the `/dev/shm` cross-fs stand-in so the gate is exercised, never weakened, by the whole suite. Test suite now **90 checks, 90 PASS / 0 FAIL / 0 SKIP** (new P0-22q ×4 legs + P0-22k additions), gates 27/0, against real `ssh-keygen -Y` signatures and real git remotes (real rejecting pre-receive hook; no network; `unittest.mock` used ONLY for `os.fsync` counts and argv-scoped in-process spawn/accounting injection). §3.3 states the per-pass invariant. §3.8 byte-identical to the accepted slice `c91a5b83e83c4235` (diff-verified against `c1c8d3e`, itself chain-verified to `585a115`, `0cbba7d`, `463ebe3`, `0d156d7`, `a695398`, `6c19da3`, `8509096`). Rev-14 goes to re-pin-13; both voting members must ACCEPT the same pin.
**rev-15.** Council re-pin-13 at pin `1a047c1`: Grok **ACCEPT — stands** (§3.8 byte-identical at the pin; per-pass sentinel gate + P0-22q anchors spot-checked against the committed 90/0/0 artifact) + ChatGPT **ACCEPT-WITH-CHANGES** (1 new P1: the sentinel proves only INEQUALITY with the state root, never that the mirror is the provisioned filesystem — after the volume disappears, a DIFFERENT filesystem answering at the path with no sentinel gets silently re-provisioned and accepted, dispatch included; demanded an expected identity recorded outside the mirror at provisioning, per-pass identity comparison, rc-4 halt with NO silent re-provisioning, and a substitution regression in a fresh process + `--verify`) + Claude (runner scope) **ACCEPT-WITH-CHANGES** (blocking: the same third-filesystem substitution case — the gate must never create a missing mirror path, so only owner-provisioned storage can be trusted; NB1: stat failure on an EXISTING sentinel must halt, never overwrite). Rev-15 is the targeted repair, no architecture change: (1) EXPECTED IDENTITY — setup generates a 32-byte random token at provisioning (`openssl rand -hex 32`, never silently replaced), stores it OUTSIDE the mirror in `/etc/m0-broker.env` (0600, `EnvironmentFile=` in the unit), and writes it INTO the sentinel; every `run_pass` and `--verify` requires the mirror sentinel's token to match the configured identity: mismatch, unreadable sentinel, or recorded-identity-with-missing-sentinel ⇒ rc 4 `MIRROR-NOT-INDEPENDENT`, zero fetch/spawn, and **the runtime NEVER re-provisions an identity** — only setup does, as an explicit owner act; provision-then-compare survives ONLY as the no-token legacy bootstrap, which additionally now requires the mirror path to EXIST (the gate never creates it); existing-sentinel stat failure halts (Claude NB1); (2) test proof — new P0-22r: token-matched mirror dispatches; provisioned volume removed and replaced by an empty directory on a genuinely THIRD filesystem (`st_dev` asserted ≠ state root AND ≠ mirror fs) halts a fresh `--once` process rc 4 while provisioning NOTHING on it, and `--verify` fails on the same state; a substituted fs carrying its own FOREIGN-token sentinel halts rc 4; restoring the provisioned volume resumes rc-0 passes with the executed id idempotently never re-run; P0-22q gains the never-create leg (fresh process, absent mirror path ⇒ rc 4, no directory created); the whole suite re-grounded on setup-style provisioned mirrors (the gate is exercised, never weakened); (3) §3.3 states identity, not just inequality. Test suite now **91 checks, 91 PASS / 0 FAIL / 0 SKIP**, gates 27/0, against real `ssh-keygen -Y` signatures and real git remotes (real rejecting pre-receive hook; no network; `unittest.mock` used ONLY for `os.fsync` counts and argv-scoped in-process spawn/accounting injection). §3.8 byte-identical to the accepted slice `c91a5b83e83c4235` (diff-verified against `1a047c1`, itself chain-verified to `c1c8d3e`, `585a115`, `0cbba7d`, `463ebe3`, `0d156d7`, `a695398`, `6c19da3`, `8509096`). Rev-15 goes to re-pin-14; both voting members must ACCEPT the same pin.
**rev-16.** Council re-pin-14 at pin `1efe1d98`: Grok **ACCEPT — stands** (§3.8 byte-identical at the pin, carry-forward met; identity anchors spot-checked) + ChatGPT **ACCEPT-WITH-CHANGES** (blocking P1: the expected identity loaded ONLY from the process environment, which only systemd's `EnvironmentFile=` supplies — a direct `--once`/`--verify` with a clean env fell into the legacy no-token branch, re-opening exactly the mount-substitution bypass rev-15 closed; the setup script's own phase-2 verification and its documented manual verification run directly and skipped the identity check; the P0-22r test injected the token explicitly and so could not catch it; demanded: identity mandatory on every production entry point, loaded from a fixed protected on-disk source or passed explicitly, legacy bootstrap reachable ONLY behind an explicit non-accidental dev mechanism, plus four regressions; second P1: invalid-UTF-8 sentinel raised `UnicodeDecodeError`, which `OSError` handlers do not catch — an uncaught crash into the `Restart=on-failure` loop instead of the promised named fail-closed halt) + Claude (runner scope) **ACCEPT-WITH-CHANGES** (same blocking root cause — read the expected identity from a fixed on-disk path in both `run_pass` and `--verify` regardless of caller environment; file exists but token empty/unreadable ⇒ halt; legacy provisioning only when NO identity file exists at all; plus the decode-family NB and the threat-model wording note). Rev-16 is the targeted repair, no architecture change: (1) FIXED-PATH IDENTITY LOAD — `mirror_identity_load` reads `/etc/m0-broker.env` itself (the same 0640 root:$BROKER file the unit consumes; setup now enforces that ownership/mode at provisioning), so a clean-environment direct invocation CANNOT drop the identity; the file existing with no/unreadable token is a named halt (`MIRROR-IDENTITY-UNPROVISIONED` / `MIRROR-IDENTITY-UNPROVABLE`), and a production `--once`/`--verify` with no recorded identity ANYWHERE halts rc 4 with zero fetch/dispatch instead of falling through to legacy; (2) the legacy first-contact bootstrap is reachable ONLY behind the hidden explicit `--dev-allow-unprovisioned-identity` opt-in (loud `DEV-MODE` line), which the test suite passes as a dev caller and production code never sets — Phase-2 setup verification and the documented manual verification need NO env plumbing: they self-load the identity from the fixed file; (3) both sentinel-read sites catch `UnicodeDecodeError` — malformed bytes are a named rc-4 halt / VERIFY FAIL, never a traceback, never the restart loop; (4) test proof — new P0-22u (6 legs, all fresh flagless subprocesses with `M0_MIRROR_IDENTITY` stripped from the environment): no-identity `--once` on an empty substituted third-fs mirror ⇒ rc 4, sentinel NOT created, zero dispatch; same against a FOREIGN-sentinel substituted fs ⇒ rc 4 (rev-15 dispatched here); no-identity `--verify` ⇒ fails with a named identity reason; WITH-identity foreign-sentinel control still halts on the rev-15 token mismatch; invalid-UTF-8 sentinel halts rc 4 with no `Traceback` in either `--once` or `--verify`. The suite's 22 in-process `run_pass` legs and every subprocess leg now flow through the explicit dev opt-in — the production branch is exercised only by P0-22u, so the gate is proven, never weakened. §3.3 states the mandatory-identity property, the dev-only bootstrap, the decode halt, and (per Claude) the plaintext-token threat bound explicitly. Test suite now **97 checks, 97 PASS / 0 FAIL / 0 SKIP**, gates 27/0. §3.8 byte-identical to the accepted slice `c91a5b83e83c4235` (diff-verified against `1efe1d98`, itself chain-verified to `1a047c1`, `c1c8d3e`, `585a115`, `0cbba7d`, `463ebe3`, `0d156d7`, `a695398`, `6c19da3`, `8509096`). Rev-16 goes to re-pin-15; both voting members must ACCEPT the same pin.
**rev-17.** Council re-pin-15 at pin `01f00bc2`: Grok **ACCEPT** (§3.8 byte-identical; fixed-path identity, mandatory-production, decode fail-closed and P0-22u anchors spot-checked against the committed 97/0/0 artifact) + Claude (runner scope) **ACCEPT** (direct-`--once` bypass closed; non-blocking NB1: confirm the unit's ExecStart never carries the dev flag — setup script was outside Claude's read; NB2: document the env fallback) + ChatGPT **ACCEPT-WITH-CHANGES** (P1-1: rev-16 applied `chown`/`chmod 0640` ONLY in the new-file branch — a rev-15-era install's existing 0600 root-owned identity file kept its mode, the broker could not read it, and `ExecStartPre --verify` fails the upgrade; demanded unconditional normalization + a real existing-file regression. P1-2: the public `--identity-file` argument made the fixed path caller-overridable, so the production guarantee depended on callers omitting the flag; demanded removal from production selection + positive clean-env identity-FILE tests (matching and foreign sentinel) + executing the real setup permission path. P2: the claim table overstated P0-22u — u4-u6 ran WITH the dev flag; demanded they be production-mode flagless or the claim corrected). Rev-17 is the targeted repair, no architecture change: (1) setup normalizes `chown root:$BROKER` + `chmod 0640` UNCONDITIONALLY after create-or-preserve (upgrade-safe, idempotent); (2) the public identity-file override is GONE — production always loads the fixed configured path; the alternate path (`--dev-identity-file` / `M0_RUNNER_DEV_IDENTITY_FILE`) is honored ONLY combined with the hidden dev opt-in, ignored otherwise; (3) new P0-22v (5 legs): clean-env (no `M0_MIRROR_IDENTITY`) `--once`/`--verify` against a token-matched identity FILE + sentinel dispatches/verifies rc 0 (positive proof identity comes from the file, not the environment — closing the ChatGPT evidence gap), unprovable file halts rc 4, a flagless invocation with a caller-supplied file + dev env var cannot fake the identity (UNPROVISIONED halt) and a flagless invocation with the file present is provably INERT (dispatch proceeds on the honored env fallback — an obeyed override would halt on mismatch; these legs are written specifically so the override seam fails them if it ever returns); (4) new P0-22w (2 legs) EXECUTES the real extracted setup identity block against a rev-15-style 0600 file — mode normalizes to 0640, token preserved, never world-readable, idempotent re-run — with the non-root CI disclosure that the single `chown root:` token is substituted to a legal self:self (mode assertions unaffected; the positional check proves both commands sit AFTER the create/else branch). P2 fixed: P0-22u u4-u6 are now `no_dev=True` flagless production-mode subprocesses (all 6 legs flagless), and the claim is exact. Claude NB2 stated in §3.3; NB1 closed by inspection: the unit's `ExecStart`/`ExecStartPre` (setup script, `systemd-unit` heredoc) contain no dev flag — now also mechanically checkable. Test suite now **104 checks, 104 PASS / 0 FAIL / 0 SKIP**, gates 27/0. §3.8 byte-identical to the accepted slice `c91a5b83e83c4235` (diff-verified against `01f00bc2`, itself chain-verified to `1efe1d98`, `1a047c1`, `c1c8d3e`, `585a115`, `0cbba7d`, `463ebe3`, `0d156d7`, `a695398`, `6c19da3`, `8509096`). Rev-17 goes to re-pin-16; both voting members must ACCEPT the same pin.


**rev-19.** Round-07 Wave-0 pre-cutover halt `DP-W0-pre-cutover-halt` (ledger 2026-12-02) + owner ruling branch (b): Wave 0's pre-phase-1 probes found the container's git credential (a fine-grained Personal Access Token served via `core.askpass`) is NOT scoped to the control repository — it can API-read the private evidence repository (`GET /repos/jstevenjacobs/HE-toolstack-evidence` -> 200) while its git-protocol endpoints answer 401/403; admin disproven via admin-gated `branch-protection` GETs 403 on BOTH repos (GitHub's owner-view `permissions.admin:true` is account identity, not token grant); push rights deliberately left UNPROBED pre-cutover (no write attempted against the anchor repo). §3.1's revocation inventory is SSH-shaped, so a github.com credential is outside the cutover's revocation reach. Owner ruling (b) accepts the credential's READ scope as a governed residual risk and amends the protocol rather than weaken the boundary: §3.1 inventory-scope clause; §3.2 residual-risk clause; new §3.6 leg (g) credential-class post-cutover re-probe (six legs -> seven; any observed evidence-repo WRITE capability is a FAILED gate); §3.7 push-rights wording tied to leg (g); §8 honest-labor addendum for two extra owner web acts observed in real Wave 0 (creating the private empty evidence repo; the github.com credential disposition). Zero script changes; §3.8's slice byte-untouched (standing carry criterion). Defects disclosed, left in place per §6a (append-only corrections, no silent repair): rev-18's changelog row was never committed at the accepted pin 132c92a63ebd45236debc603941f849bf48790d2 (rev-15/16/17 rows ARE present — this row corrects the earlier session-message claim that rev-16/17 were missing); a stray `/usr/bin/bash` line sits inside the ledger appendix table between rows `DP-R7-rev18` and `DP-R7-repin18-replies`, present since 8b9d26f4458339eb301da6057fca5ce2c94355f1. Draft text under re-pin-19 review — binding only on the council's 2/2 at the re-pin-19 pin.
**rev-27 (this file; 2026-12-31, OWNER RULING — independent halt mirror is now OPTIONAL):** the owner ruled JSJ-OFFICE carries no multiple independent storage devices — all storage sits on one mirrored NVMe pair presenting as a single filesystem, so the rev-12/rev-13 independent-mirror requirement was unsatisfiable on the only deployment target. The requirement is REMOVED as a mandate and retained as an OPTION: an unconfigured `--halt-mirror-dir` is a legal degraded mode (every pass logs `MIRROR-OPTIONAL-UNCONFIGURED`; the state-root accounting-halt marker is the sole durable cross-restart stop; owner-accepted residual: a state-filesystem failure can erase ledger AND halt marker together). A CONFIGURED mirror keeps every rev-12..rev-17 requirement UNCHANGED (separate st_dev, sentinel, identity, per-pass gate, ExecStartPre verify) — an independent mirror is optional, a fake one is not: mirror equal to the state root still halts fail-closed (the token `MIRROR-CONFIG-UNPROVISIONED` becomes `MIRROR-CONFIG-INVALID`). Setup: `M0_HALT_MIRROR` defaults to unset; the systemd unit heredoc stays byte-identical to the pinned rev-13 text (P0-22k pins it) — in degraded mode setup strips the mirror flags and `RequiresMountsFor=` from the GENERATED unit after write. Suite: P0-22l/22n re-scoped, new P0-22y proves marker-only mode still fails a fresh process closed; suite total 124 checks. Owner ruling 2026-12-31 — binding immediately; council re-pin at owner discretion.
**rev-26 (this file; 2026-12-05, owner rulings Q1–Q7 at the re-pin-25 result, ledger `DP-W0-repin25-result` + `DP-W0-rev26-owner-rulings`, rulings archived verbatim at `workflows/adviser-input/round-07/owner-rulings-rev26-verbatim.md`):** re-pin-25 returned **1/2** — Grok ACCEPT, ChatGPT ACCEPT-WITH-CHANGES (Claude advisor ACCEPT-WITH-CHANGES, non-voting) — gate not met; every finding mechanically re-derived from the pinned bytes before acting (all real). Rev-26 executes the seven owner rulings: **Q1** §3.6(d') 5(a) span descriptor amended to the EMITTED key set (`commit_count`/`first_commit`/`last_commit`/`first_date`/`last_date`) — the text follows the implemented, council-reviewed schema; ledger reconciliation row is the authority, the superseded rev-25 row stands as history (append-only). **Q2** manifest publication moves INSIDE the failure-handled region, atomic no-clobber hard-link after the tar's fsync+dir-sync; any post-tar manifest failure refuses exit 2 NAMING the published tar and the missing manifest, NEVER deletes the tar (append-only trail); an orphaned tar is NOT admissible evidence on its own even if its digest is quoted by the owner's announcement, the wave's capture-completeness claim stays UNPROVEN until a complete export is delivered, and the sanctioned recovery is a fresh `--export-out` directory; the write-stage handler broadened to catch any (OSError, RuntimeError) failure. **Q3** the §3.1 evidence-remote gate becomes TWO executable checks — `get-url --all` AND `get-url --push --all` (`--all` load-bearing: `--push` alone shows only the first push URL) — each emitting exactly one entry equal to ONE canonical string, a `pushurl` override elsewhere FAILS. **Q4** merge-handling text made honest and precise: membership is the per-commit `git show --name-status` union cross-checked against the net diff; the runner refuses ONLY a net-diff path missing from the union (merge hole); merge-containing intervals whose merges touch no exclusive paths export normally; a file touched ONLY inside a merge commit is NOT covered by 5(c); merge-containing waves are declared consistency-checked-only for that property, Wave-3 revisit trigger if a real wave contains a merge. **Q5** pre-check `exists()` loop wrapped in try (EACCES re-raises — exit 2 EXPORT-REFUSED, no traceback); post-publication refusals name the published tar instead of claiming "no artifact written". **Q6(b)** `--branch` documented ADVISORY for export mode — export anchors on explicit checkpoint/HEAD SHAs. **Q7** header provenance: `SUITE-CODE-PIN:` literal 40-hex from `git rev-parse HEAD` in a mechanically clean tree, from rev-26 headers forward; rev-25 artifacts not rewritten. Runner + test suite changed by ruling (allow-list §3.5 as amended unchanged; P0-45e leg is INSTRUMENTED via the disclosed M0_TEST_FAULT_AFTER_TAR hook, inert without the env var); `m0-broker-setup.sh` / `m0-broker-revoke-keys.sh` / `gates_v13.py` byte-identical to 132c92a6; §3.8 architecture slice byte-identical (standing carry criterion). Suite at this revision: 123 PASS / 0 FAIL / 0 SKIP (120 carried + 3 new P0-45 legs: instrumented post-tar manifest fault, orphaned-tar recovery contract, unreadable-output-dir exit-2 pre-check). **Containment (disclosed per §3.5 pin discipline, rev-26):** the pushed commit `9edc2342a30b5da77fb5af474e4646ec86fc52b2` carried the rev-26 code changes but PREDATES this cycle's run artifacts and claim-table generator (the at-pin run produced them after it was pushed); the commit carrying this row is the rev-26 CODE PIN proper — it carries `scripts/qa/gen_claim_table_repin26.py` and the `rev26_*` run-artifacts, its runner/test bytes are IDENTICAL to `9edc2342`'s (only this protocol changelog sentence differs, and protocol is read by no gate or test), and the suite header's `SUITE-CODE-PIN` literal (owner ruling Q7) names `9edc2342`'s full sha — the commit whose bytes the run exercised. Prior rows are history and stand as written. Draft text under re-pin-26 review — binding only on the council's 2/2 at the re-pin-26 pin.
**rev-25 (2026-12-04, owner rulings at re-pin-24 result, ledger `DP-W0-rev25-owner-rulings`):** closes the re-pin-24 findings — ChatGPT ACCEPT-WITH-CHANGES (P1-1..P1-4 + 3 non-blocking) and Claude ACCEPT-WITH-CHANGES runner scope (2 required fixes); Grok stood at ACCEPT. (1) P1-1 — **owner ruling (a): document the flag CLI**: §8 now prints the ONE copyable canonical export command using the interface the pinned runner actually parses (`--export-wave CHECKPOINT HEAD --export-out DIR` + explicit `--repo/--branch/--state-dir`), and states that rev-24's `export-wave --wave-id …` subcommand form never existed; the fictional form is superseded text, disclosed not deleted (§6a). (2) P1-2 — **owner ruling (b): amend §3.6(d') 5(a) to the real manifest schema**: the manifest IS the implemented schema (checkpoint, head, exported, export filename/sha256/bytes, span, counts), per-member detail lives in the in-bundle `export-index.json`; wave identity/state-root/code-pin are dispatch-side fields, and the amendment states why a manifest inside the credential-writable channel is self-describing, never authoritative. (3) ChatGPT blocking 1 + Claude required-1 — **no-clobber publication (runner change by ruling)**: `export_wave` pre-checks existing tar/manifest/torn `.wave-export.part` and refuses BEFORE the work, and publishes via `os.link` (EEXIST on any pre-existing name) instead of `os.replace`, closing the check-to-write race — a published digest can never be silently replaced. (4) Claude required-2 — **`tmp = None` before try + guarded unlink**: a write-stage failure that happens before the partial path is assigned (e.g. `--export-out` naming a regular file ⇒ mkdir FileExistsError) now prints EXPORT-REFUSED and exits 2 instead of dying with UnboundLocalError + exit 1 traceback. (5) P1-4 — **§3.1 evidence-remote equality gate rewritten to the ONE executable check**: `git -C /opt/m0-broker/evidence remote get-url origin` compared against the dispatch-named repository (rev-24's runner-config `show` reference named a command that does not exist); mismatch/empty/missing clone is a FAILED pre-cutover check; setup script stays byte-identical. (6) ChatGPT channel clarification — 5(e)/§8 now state the binding owner announcement is an ACTUAL OWNER-AUTHORED MESSAGE in the council channel, NOT a row in `workflows/m0-interview-transcript.md` or any PAT-writable repo file; transcript read-back is admissible only as the council's copy of an in-channel announcement. (7) **Owner ruling (c): everything stays in the list** — documented-not-repaired per §6a in 5(a)/5(c): the `.tar.xz` digest is verified by recomputing over the delivered artifact byte-for-byte, NEVER by re-tarring on a council machine (xz bytes not liblzma-reproducible); merge commits contribute no `git show` name-status lines so interval touched-files come from the 5(d') per-file mapping; the interval position scan is quadratic, harmless at realistic wave sizes. Runner + test suite changed by ruling (allow-list §3.5 as amended unchanged); `m0-broker-setup.sh` / `m0-broker-revoke-keys.sh` / `gates_v13.py` byte-identical to 132c92a6; §3.8 architecture slice byte-identical (standing carry criterion). Suite at this revision: 120 PASS / 0 FAIL / 0 SKIP (115 carried + 5 new P0-45 legs: no-clobber tar/manifest, torn-part refusal, exit-2 contract with partial path unassigned, manifest-schema lock). Prior rows are history and stand as written. Draft text under re-pin-25 review — binding only on the council's 2/2 at the re-pin-25 pin.
**rev-24 (2026-12-04, owner rulings at re-pin-23 result: P1-1 owner override + A2 ADOPTED as script change):** closes the four re-pin-23 blocking findings under direct owner authority. (1) P1-1 (ChatGPT) + Claude item 1 — **owner override (ledger `DP-W0-rev24-owner-rulings`): use of the credential-writable evidence repository as the export delivery channel is PERMITTED BY OWNER DIRECTIVE**; step-5(b) is rewritten to say exactly that — the repo IS writable by the §3.6(g) inventory credential, this is accepted, recorded, and never papered over — and the integrity controls are named as what they actually are: full pinned commit SHA + council-recomputed export digest/count/span from an independent fetch + the **digest-taken-from-owner-transcript rule (Claude re-pin-23)**: the binding digest/count/span of an export are the ones the OWNER states in the council channel, cross-checked against the branch artifact; a branch-resident file alone never self-authenticates an export. The §3.5 anti-fabrication logic (a rewritable channel cannot manufacture history for periods it did not record) is unaffected by the override. (2) P1-2 (ChatGPT) — owner ruled **proposal A2 ADOPTED as a script change now**: the runner gains `export-wave` (durable-state wave export: mechanical interval membership via `git log -1 -- <path>` per §3.6(d')3, containment outside both stores, manifest + tar bundle with SHA-256/count/span, NO push, NO key access, writes refuse existing paths); the runner and test suite are consequently CHANGED BY RULING in this cycle — the five-frozen-script byte-identity clause is replaced by an explicit change allow-list (§3.5 as amended): runner + `test_broker_p0.py` changed by ruling, `m0-broker-setup.sh` / `m0-broker-revoke-keys.sh` / `gates_v13.py` byte-identical to 132c92a6, §3.8 architecture slice byte-identical (standing carry criterion unchanged). The §8 labor budget and human-keyboard-moments list are re-counted honestly for the recurring wave-close export act (one runner invocation + one commit/push pair of owner-produced artifacts per wave close, commands named) — ChatGPT re-pin-23 P1-2: the protocol no longer claims the old budget while assigning new work. Suite at this revision: 115 PASS / 0 FAIL / 0 SKIP (107 carried + P0-45 export-wave scenario, 8 assertions, incl. the §3.6(d') whole-interval reconciliation over an export-shaped store and all fail-closed paths). (3) P1-3 (ChatGPT) — the step-5(e) pre-cutover blanket statement is replaced by the §3.5 four-way classification applied EXPLICITLY pre-cutover: no anchor + no export = consistency-checked-only; anchor-only or export-only = UNPROVEN, cannot bind; both verified = anchored. The pre-cutover rule no longer overrides the mixed-state rule. (4) P1-4 (ChatGPT) — the evidence-remote mismatch is closed BY PROTOCOL REQUIREMENT, not by assumed environment: §3.1 gains a pre-cutover gate that the stored evidence remote MUST be verified (by reading the runner config) to equal the repository named in the wave dispatch before cutover is declared complete; the setup script default (`HE-toolstack-evidence`) differs from the current-architecture declaration (Q12 standing: the private evidence repo IS `HE-toolstack`) and running setup without `EVIDENCE_REMOTE` override is a FAILED pre-cutover check — the script default itself is NOT changed this cycle (setup script stays byte-identical; the gate is protocol-level and mechanical). (5) P2 repairs: §3.5 export-branch protection cross-reference corrected (force-push/deletion-disable contract stated in §3.5 itself, applied to `evidence-m0-exports` specifically — ChatGPT P2-1); generator docstring stale tail fixed by replacement gen24 (gen23's pinned blob kept as history, disclosed — P2-2); `--check` strengthened to extract the prompt's embedded table and compare it byte-for-byte with the committed table blob (P2-3). Claude's owed re-pin-23 attribution sweep (their fetch was platform-blocked) is an audit question in the rev-24 dispatch. Prior rows are history and stand as written. Draft text under re-pin-24 review — binding only on the council's 2/2 at the re-pin-24 pin.
**rev-23 (2026-12-03, owner ruling (b) + owner delivery-channel ruling (GitHub); protocol-only, no script changes):** closes ChatGPT re-pin-22 P1-2 (wave-0 blocking), P2-1, P2-2 and Claude re-pin-22 required-fixes. (1) §3.6(d') step-5(a) export duty reassigned to an **owner host-side export procedure** — mechanical (interval record/refusal files enumerated via the step-5(d') commit mapping, tarred, SHA-256 + count + span) and executable TODAY with the frozen runner: P1-2's premise (runner has no export path) is answered by ATTRIBUTION, not by unfreezing; proposal A2/A3 remain separately ruled, A3 broker signing stays deferred. (2) §3.5 duty re-attribution per Claude re-pin-22: each wave-close duty names WHO performs it with WHAT code; the frozen runner performs NO retention pack, NO public checkpoint, NO public-repo write — those broker attributions are declared NOT-YET-IMPLEMENTED; the broker's implemented publication duty is the evidence-branch commit (§3.7), unchanged. (3) §3.5 delivery clause (owner ruling: the council channel is GitHub): step-5 exports land on a DEDICATED PROTECTED branch of the private evidence repo (`evidence-m0-exports`, §3.6(f) protection contract identical; export commits sit OUTSIDE the broker-completeness interval so §3.6(d') anomaly rules cannot collide with them) and the retention pack lands on the PUBLIC toolstack repo — council members retrieve by PINNED RAW URL and recompute digest/count/span from their own fetch; chat paste is a declared fallback requiring the manifest digest embedded in the dispatch prompt body. (4) §3.5 classification completed per both advisers (ChatGPT P2-2): anchored = BOTH channels verified; consistency-checked-only = NEITHER; any partial state = UNPROVEN per step-5(d), binds nothing. (5) §3.7 anchor duties carry the same attribution (owner-recorded external anchor unchanged; Rekor publication = owner-or-unimplemented). Five frozen scripts byte-identical to 132c92a6. Generator rev-23 repairs ChatGPT P2-3 (committed-table verification via `git rev-parse HEAD:<path>`, never working-tree `hash-object` alone) and P2-4 (docstring states the generator ships IN the code pin). The rev-22 and earlier rows below are history and stand as written. Draft text under re-pin-23 review — binding only on the council's 2/2 at the re-pin-23 pin.
**rev-22 (2026-12-03, protocol-only per ChatGPT re-pin-21 ruling; owner directive = targeted repair, no script changes):** closes ChatGPT re-pin-21 P1-1/P1-2 and adopts Claude re-pin-21 advisor conditions WITHOUT script changes. P1-1 resolution (disclosed): the rev-21 claim-table table was generated by the FIXED generator and committed at `57122552c404622952142a9884651223c4e6176b`; the dispatch header pinned the generator at `66bfb042` — the pre-fix commit whose step-5 needle aborts at generation — because the header pinned generator history instead of the latest generator blob; the council therefore reviewed a generator/protocol pair that could not produce the reviewed table through the advertised path. Rev-22 pins the generator INSIDE the rev-22 code pin (single-commit, self-contained), re-pins it in the next dispatch, and the claim table is regenerated there. P1-2 resolution: §3.6(d') step 5 gains an executable journal-acquisition specification — (a) broker-side export with digest/count/span, (b) owner out-of-band delivery (never Hermes, never a §3.6(g) credential), (c) council byte-exact digest/count/span/both-directions verification, (d) failure disposition UNPROVEN + owner surfaced, never waived, (e) trust properties: owner-held storage + council accounts + transcript read-back only; unavailable-by-construction pre-cutover with mandatory disclosure. §3.5 names two anchored-wave classes (anchored vs consistency-checked-only) as required manifest + vote fields. The companion runner-signing/SHA-persistence proposal was REJECTED as drafted by Claude re-pin-21 (its cited anchors do not exist in the pinned runner); it is re-anchored mechanically at this pin and resubmitted for its separate ruling — still proposal-only, ZERO script changes applied. Runner and all frozen scripts byte-identical to 132c92a6. §3.8 architecture slice byte-untouched (standing carry criterion). Prior rows are history and stand as written. Draft under re-pin-22 review — binding only on 2/2 at the re-pin-22 pin.

**rev-21 (this file; 2026-12-03, owner ruling (e): protocol-only rev-21 + separate script-change proposal to council):** closes ChatGPT re-pin-20 P1-1/P1-2 and Claude re-pin-20 advisor findings WITHOUT script changes. §3.6 leg (d) now includes AND is executed via the new **§3.6(d') full branch-history reconciliation** (checkpoint = last council-fetched-and-accepted HEAD; ancestry check `merge-base --is-ancestor` — rewritten history is itself a FAILED gate; enumerate EVERY commit in the interval, never an author-filtered subset; per-commit content mapping to broker-journal record IDs via the commit's own diff; any unmatched commit / unexplained file / missing record / gap = FAILED gate, never waived by `m0broker` author metadata). §3.6(g) anti-bypass sentence restated to depend on (d') + the §3.5 anchor and to declare the property **UNPROVEN by construction until both execute at a wave close** (Claude re-pin-20). §3.5 gains an **anchor-independence clause**: the retention pack committed through the agent-accessible path is NOT an anchor against the owner-accepted residual (rewritable by it); the operative wave-close anchor is recorded by the owner OUTSIDE every credential in the §3.6(g) inventory — Sigstore/Rekor publication where supported and/or an owner-held offline ledger entry — and a wave without such an anchor must state its branch provenance is consistency-checked only, NOT anchored, with no forgery-resistance claim. Claim-table generator re-pin-21 asserts §3.6(g)/(d') language mechanically instead of hand-paraphrase (ChatGPT rev-20 P1-2); B1/B3/B4 rows corrected per P1-2/P2-1/P2-2: write probes NOT attempted (not 'expected refused'), effective evidence-repo write/admin grant UNRESOLVED (owner-view permissions block != token grant), evidence-repo write status = owner-accepted / not independently tested. Runner and all frozen scripts byte-identical to 132c92a6 (zero script changes in this rev; owner ruling (e) defers the runner sign/record-SHA-persistence change to a separate council-ruled proposal). The rev-19 and rev-20 rows below are history and stand as written. Draft text under re-pin-21 review — binding only on the council's 2/2 at the re-pin-21 pin.
**rev-20.** Round-07 Wave-0 re-pin-19 returned 1/2: Grok ACCEPT at `82e13de52b0ebe9053d493764c73f11ee34b8255`; ChatGPT ACCEPT-WITH-CHANGES with two blocking P1s (P1-1: §3.6(g) must separate authenticated read from write and must not read an anonymous 401 as evidence; P1-2: the held credential's WRITE capability is UNPROVEN, so §3.7's "none held" is unsupported — deny must be established pre-cutover or the claim restated). Claude (advisor) carried the runner ACCEPT and independently flagged the same §3.7 gap, proposing the owner-side token settings page as the non-mutating discriminator. Post-pin read-only re-probes (ledger `DP-W0-post-pin-token-probe`, `DP-W0-perms-block-reprobe-stable`) returned a stable owner-view permissions block including push:true on both repos; the block's reading (account role vs token grant) is NOT established by any non-mutating probe; the evidence repo was never written with the credential. Owner ruling (d) then directed (verbatim): "proceed with the PAT you have with the current read-write scope. The risk is very minimal" — widening the accepted residual from read-only (ruling (b)) to read-AND-write-class GitHub access held by the container credential (write-class effectiveness is empirically demonstrated on the control repo by this session's own documented plumbing pushes; on the evidence repo it remains accepted-by-ruling, never exercised, provenance-guarded by §3.6(d) reconciliation). Amendments, protocol text only, zero script changes: §3.2 residual clause restated as an ACCEPTED READ+WRITE residual (P2-1: append-only provenance explicitly does NOT establish confidentiality); §3.6 leg (g) restated probe-and-record with ChatGPT's read/write outcome table and the anonymous-vs-authenticated 401 distinction, cross-referencing leg (d) as the forgery-detection path, incomplete inventory = FAILED (P2-2 inventory record format embedded); §3.7's "none held" replaced by the ruling-accurate statement; §3.1 inventory-scope clause re-pointed to §3.6(g) recording duty. D1/D2 remain disclosed per §6a. §3.8 slice byte-untouched (standing carry criterion). Draft text under re-pin-20 review — binding only on the council's 2/2 at the re-pin-20 pin.


**Precedent.** This is the round-05 interview pattern (engineering walk: one line per
row, transcript pinned, council cross-examined) extended from paper rows to live M0
execution. The council accepted the pattern's discipline at `adca8a4`; nothing here
weakens it — it only removes keystrokes from the human path.

## 1. Roles

- **Owner (the only human):** approvals, risk acceptance, open-decision rulings,
  sign-offs. Answers in one sentence each. Runs the one-time broker setup script with
  own hands (§3.1 — the only owned execution act, and the act that removes Hermes's
  host authority). Otherwise never executes commands, never assembles evidence, never
  types into a shell beyond the single cold-session paste (§4) and the single archive
  fetch (§8).
- **Broker (m0broker — the only execution path after cutover):** a dedicated host
  account that Hermes has no credentials for. Executes only plan-listed commands and
  pushes capture records to the evidence repo under its own key (§3). This is what
  moves the evidence boundary out of the executor's hands.
- **Hermes (interviewer/scribe, NOT a trust root and NOT an executor after cutover):**
  prepares command blocks, drafts plans + evidence packs, commits manifests and
  transcript rows. After cutover it holds no host credentials (§3.1) and cannot write
  the broker's evidence commits (§3.4); its own commits are audited against the
  broker's record (§3.7).
- **Council (Grok + ChatGPT, quorum 2/2):** independent review of every wave's evidence
  at pinned SHAs, 2-of-2, same discipline as rounds 01–06, fetching the broker's raw
  record URLs directly (§3.7). Council validates EVIDENCE (was the recorded evidence
  complete and does it show what is claimed); only the owner authorizes.

### 1a. Design Review §9 mapping (explicit; per ChatGPT C1/C4)

Four things stay distinct and are never collapsed into one another:
(i) the owner's authority/signature statements; (ii) the owner's engineering + ops
walk rows under the registered single-human exception; (iii) council 2/2 evidence
validation; (iv) the §9 limitation — a council reviewer is independent of artifact
authorship, **not** an independent human and **not** an authority to accept operational
risk; the owner alone retains residual-risk acceptance. A 2/2 council verdict is a
required review outcome under the registered exception scheme, never a substitute for
the owner's risk acceptance. Owner signatures do not make the owner the engineering or
ops reviewer; the registered council-plus-owner arrangement remains explicit on every
sign-off row.

## 2. The interview: question shapes

Every question Hermes asks is exactly one of these shapes. One question at a time.
Before every authority or risk-acceptance question Hermes presents a short, neutral
decision surface: the alternatives, material consequences, reversibility, and the
rationale for any recommendation (ChatGPT C3.2). The owner's answer must identify the
specific decision being made; silence, ambiguity, or an answer that does not identify
the requested action is never treated as approval.

| Shape | What the owner says | Example prompt |
|---|---|---|
| (a) Destructive-op approval | proceed / no, after seeing the blast radius in the question | "C3 removes the ORIGINAL MinIO volume containing 414 GB of buckets (drill copy already verified). One-word approval?" |
| (b) Risk acceptance | accept / decline, after seeing the neutral risk statement + alternatives | "F-1: sidecar has no auth. Accepted because loopback-only bind + no host port are enforced by CI/compose. Accept residual?" |
| (c) Authority signature / ruling | one verbatim sentence from the fixed vocabulary, citing council verdict + evidence pin | "Say: 'I accept council VERDICT on evidence pin SHA for row-set.'" |

Owner answers give **authority and preference only** — never technical claims, never
verbatim technical measurements (round-05 discipline: no byte counts or digests typed
by hand). Pass/fail of any T-test comes from command-output evidence committed to git
and reviewed by the council — never from an owner answer.

### 2a. Signature sentence-shape (Grok amendment 2)

Authority signatures must take the form
**"I accept council <VERDICT> on evidence pin <SHA> for <row-set>."**
Never a first-person technical pass/fail claim (not "T-13 passed"; the owner accepts the
council's verdict on a pinned pack). This keeps human-as-authority and never lets the
answer become human-as-measurement.

**Wave-0 binding (divergence resolved conservatively).** Council round-1 split: Grok —
protocol ACCEPT is necessary but not sufficient; the Wave-0 rulings pack needs its own
council validation; ChatGPT — protocol ACCEPT + owner answers bind Wave-0 rulings. The
protocol adopts Grok's stricter reading: protocol ACCEPT alone binds nothing; every
wave's answer/evidence pack, including Wave 0's rulings, is itself council-validated
before it binds.

## 3. Evidence capture: broker architecture (rev-5; ChatGPT re-pin-3 reliability repair at `1ce2b3c…`)

Round-2 finding adopted: shell telemetry plus an externally pinned digest makes
submitted records tamper-evident but does NOT prove complete capture — an executor that
controls the shell also controls the evidence boundary, and Hermes is both executor and
scribe. Rev-3 moved execution and capture out of Hermes's control. Rev-4 makes the
implementation match that architecture, exactly as ChatGPT's re-pin-2 recommended: no
design change, no second machine, no TPM, no remote attestation. The §3.8 limitation
statement is unchanged from rev-3.

**3.1 — Broker setup (owner-run; honestly counted).** Before Wave 0 consumes any command whose
truth depends on capture completeness, the owner provisions a dedicated Unix account
(`m0broker`) on the host by running one committed script — `scripts/m0-broker-setup.sh`
— with the owner's own hands, after reading it. The script is two-phase and its labor is
counted exactly in §8: phase 1 provisions (creates m0broker with no sudo and no
privileged group beyond docker, asserted by an `id -nG` gate; installs the broker runner
as a systemd unit under that account and starts it — active service is a hard gate for
phase 2; generates the broker-only GitHub deploy key, which the owner registers with
write access to the evidence repo's broker branch and proves with `git ls-remote`).
Phase 2 (`--confirm-cutover`) lists EVERY authorized_keys entry on the host by
fingerprint with its source file — no name-substring matching — and, only after the
owner re-runs it with `M0_CUTOVER_CONFIRMED=yes`, performs SELECTIVE revocation via
`scripts/m0-broker-revoke-keys.sh` (rev-5; ChatGPT re-pin-3 finding 4): credentials are
removed BY FINGERPRINT from an owner-supplied revocation list — never blanket file
emptying, which could strand owner/admin access — and the script REFUSES to run unless
the owner declares a recovery path in one of exactly TWO strict forms
(rev-6; ChatGPT re-pin-4 repair 2 + Claude-adjacent grammar tightening):
`M0_RECOVERY=local-console` (the owner attests physical/console access, no SSH recovery
key claimed) or `M0_RECOVERY=keep:<SHA256:fpr>` (one owner key retained and verified
PRESENT after revocation). Any other form — including rev-5's `recovery:<fpr>`
removed-but-announced variant — is REFUSED outright and never falls through to an
implicit local-console assertion. Verification is then INVENTORY-WIDE, not list-wide:
the pre-cutover inventory (`hermes-credentials.txt`, the same `ssh-keygen -lf` ledger
phase 2 printed) is an INPUT — every inventoried credential gets an expected state
(revoked ⇒ ABSENT, retained ⇒ PRESENT), each re-probed live, every result consolidated
as `EXPECTED=… OBSERVED=… OK|FAIL` lines into one `cutover-verification.txt`; any wrong
state exits non-zero and is an automatic cutover failure, and a run with `M0_INVENTORY`
unset is itself a FAILED verification (incomplete = failed, rev-6). Revocation is then PROVEN, not assumed: §3.6 re-attempts every inventoried
Hermes credential from the container and the broker records each result. Abort between
phases is
recoverable and non-destructive (Hermes keeps working, broker idle). The script's
terminal output is committed as a Wave-0 evidence row — owner-run acts are owner
records — and the council verifies the POST-cutover state from the broker side per
§3.6, not from the script's promises. The broker account holds docker-group access,
which is host-root-equivalent: that is a known, stated property of the design (§3.8),
acceptable because the broker enforces §3.3's plan gate before it uses that privilege,
and it is why the runner's fail-closed behavior is tested, not assumed. **Evidence-remote equality gate (rev-25 rewrite per ChatGPT re-pin-24 P1-4: the rev-24 text referenced reading the
runner's stored config `show`-style — no such runner command or config field exists; this
clause named the ONE executable check; rev-26 makes it TWO — fetch and push — per owner
ruling Q3): before cutover is declared complete the owner
runs `git -C /opt/m0-broker/evidence remote get-url --all origin` AND
`git -C /opt/m0-broker/evidence remote get-url --push --all origin` (rev-26 rewrite
per ChatGPT re-pin-25 P1-3 + owner ruling Q3: fetch alone does NOT verify the PUSH
destination — with `remote.origin.pushurl` set, `get-url origin` prints the fetch URL
while `git push origin` goes elsewhere; and `--push` alone prints only the FIRST push
URL, so `--all` is load-bearing). Each command must emit EXACTLY ONE entry and BOTH
entries must equal the canonical evidence repository named in the wave dispatch — ONE
canonical string recorded once for both checks (and for the push target of any other
working clone of the evidence repo, e.g. the state host's); a `pushurl` override
pointing anywhere else FAILS the gate. Any mismatch, empty output, a set of size ≠ 1,
or missing clone is a FAILED pre-cutover check, never an assumed environment setting. The setup script's DEFAULT remote
(`HE-toolstack-evidence`) differs from the dispatch declaration, so running setup without an
explicit `EVIDENCE_REMOTE` override — or leaving a stale default in the clone's origin — is
the exact condition this gate catches; the setup script itself is NOT changed (it stays
byte-identical to the frozen pin; the gate is protocol-level and mechanical). Scope of inventory (rev-19; recording
duty restated rev-20 under owner ruling (d)): §3.1's inventory enumerates SSH credentials only; a non-SSH credential class the agent holds and that is usable against github.com is NOT revoked by §3.1 — it is an owner-ACCEPTED residual governed under §3.2's residual-risk clause and recorded inventory-wide under §3.6 leg (g) — never silently omitted from cutover's scope.

**3.2 — No direct execution after cutover.** Every M0 host operation runs only through
the broker. Hermes holds no host credentials, no docker socket access, and no key to the
evidence repo's protected branches — so it cannot bypass, disable, or alter broker
capture. (The container→host SSH channel is the single point of execution authority
today, which makes §3.1's revocation step the load-bearing one.)

**Residual risk — held non-SSH GitHub credential (rev-19; restated rev-20 under owner ruling (d), round-07 ledger `DP-W0-owner-ruling-readwrite`).** The paragraph above is true of the broker boundary; it now carries one governed exception of fact: the agent container holds a github.com Personal Access Token usable against the private evidence repository and the control repository (§3.1's inventory is SSH-only, so cutover revokes none of it). Under owner ruling (d) — verbatim: "proceed with the PAT you have with the current read-write scope. The risk is very minimal" — the owner accepts this credential's access as a residual risk **including read-AND-write-class scope**, inside the owner's own trust boundary. Facts kept distinct from decisions, honestly: (1) READ against the evidence repository is demonstrated (API 200 pre-cutover, `DP-W0-pre-cutover-halt`); (2) WRITE-class effectiveness is demonstrated on the CONTROL repository (every re-pin plumbing push of this session was authenticated through this credential via the documented askpass channel), and on the EVIDENCE repository it is accepted by ruling while never having been exercised — no write or write-adjacent probe was ever attempted there; (3) the owner-view `permissions` block GitHub returns for the token (admin/maintain/push all true, `DP-W0-perms-block-reprobe-stable`) is NOT established as token-effective grant versus account identity — that ambiguity was never resolved by a non-mutating probe and is no longer load-bearing, because the owner has accepted the access either way; (4) admin-gated branch-protection probes answered 403 (the credential's admin-class capability, if any, was never exercised anywhere). What this residual disclosure now states plainly, replacing rev-19's read-only framing: reading the evidence repository discloses the repository's contents to the credential holder — append-only history, server timestamps and council reconciliation (§3.7) establish PROVENANCE, they do NOT establish CONFIDENTIALITY (P2-1); the owner has accepted that disclosure. And the credential's write class means evidence-repo content could in principle be added without the broker: the mechanical defense against that is NOT a claimed absence of capability (rev-19's "write capability absent" expectation is WITHDRAWN as a statement of fact under ruling (d)) but §3.6 leg (d) — every broker-authored evidence commit is independently fetched and reconciled by the council, so a commit without a matching broker journal entry surfaces as a provenance anomaly and a FAILED gate, regardless of which credential could forge it. Incomplete recording of this residual is a failed verification (§3.6(g)). What no broker can mechanically exclude remains an owner act, owner-signed, auditable.
**3.3 — Plan-gated execution with authenticated authorization.** Each wave carries a plan
file — the exact commands with full argv — listed in the interview and owner-confirmed
in the §6a read-back. The plan is CRYPTOGRAPHICALLY authorized, not merely hashed: before
the broker may execute anything, `workflows/m0-plans/open.json` must carry an OpenSSH
detached signature (`open.json.sig`) that verifies via `ssh-keygen -Y verify` against an
owner-pinned `allowed_signers` file (namespace `file`; the owner principal is pinned in
the broker's own config — `allowed_signers` + `owner_principal` — which lives on the
broker account and is not writable by the host; a plan signed by any key not in that
file authorizes nothing — rev-5 wording fix per ChatGPT re-pin-3 §2 repair 1). A matching digest
proves consistency; only the signature proves authorization — rev-4's central repair
(ChatGPT re-pin-2, property 3). The broker recomputes every request digest from the argv
it itself would execute and matches it against the signed plan; a caller-supplied digest
is recorded but never trusted. A plan that is ABSENT, UNSIGNED, signature-FAILED, or
structurally unreadable is authorization UNVERIFIABLE — never terminal (rev-7, per
Claude re-pin-5 required change): every queued request stays PENDING with no
disposition written, so a later valid owner signature authorizes the same ids; an
unverifiable plan can never be used to permanently blacklist requests (neither by
pushing the plan commit before the signature commit, nor by anyone with branch push
rights pushing a bad plan). A request whose argv is not in a VALID signed plan gets a
broker-committed refusal record citing the reason. EVERY queue line whose disposition
is decidable receives one (rev-5; ChatGPT re-pin-3
finding 5): valid+authorized ⇒ execute; valid+unauthorized ⇒ refusal record; malformed
JSON or non-object line ⇒ `invalid-<hash>` refusal record; missing or invalid request id
⇒ `noid-<hash>` / `invalid-<hash>` refusal record. No input disappears silently; silent
skip is itself the bypass this section forbids. Dispositions are written as RECORDS —
the broker never rewrites or removes queue entries; the queue file is the requester's
append surface and its content is immutable history (rev-6, P0-16). Execution is a
DURABLE LIFECYCLE
(rev-5's central repair, ChatGPT re-pin-3 principal finding): before any subprocess the
broker writes a `started` state to its private durable ledger (outside the evidence
repo, outside Hermes); after the subprocess it writes `executed` with the full record;
after a CONFIRMED push it writes `published`. On restart the broker answers three
questions per request from durable state alone — authorized? outcome certain? evidence
published? — and an interrupted request whose state is stuck `started` is answered
**UNPROVEN**: a refusal record with `unproven: true`, NEVER automatic re-execution;
re-running an uncertain operation requires a separate explicit owner recovery decision.
Executed-but-unpublished evidence is replayed by content re-publish (never re-execution),
so at-least-once execution is structurally impossible. Every ledger write is
durability-hardened (rev-6, ChatGPT repair 1; hardened rev-7 per ChatGPT re-pin-5 P1):
`durable_write` writes a temp file,
`fsync`s it, renames it into place, and `fsync`s the parent DIRECTORY — and when the
write CREATES a nested layout, every newly created directory up the chain is fsynced
as well, so each new directory's own entry is durable too (P0-12c). Request identity
is collision-
checked (rev-6, ChatGPT repair 3; extended rev-7 per ChatGPT re-pin-5 blocker 1): a
request id reused with DIFFERENT line content
produces an explicit `ID-COLLISION` refusal that preserves BOTH the original and the
conflicting `request_line_sha256`; the colliding argv never executes and the original
disposition stands. The hash comparison runs BEFORE every lifecycle-state branch,
`started` included: a collision against a crashed (`started`) request is identified
as a COLLISION first, with the original's uncertain execution separately recorded as
UNPROVEN — never is the collision evidence lost by answering the conflicting line
with the original's hash (P0-8c). Before ANY spawn the runner enforces the plan's pinned artifacts and
use-budgets (rev-6, Claude conditions 1+2): every plan command carries `artifacts`
(path + SHA-256) and `max_runs`; digests are verified pre-spawn — a post-signature swap
yields an `ARTIFACT-MISMATCH` refusal citing observed vs pinned digests with nothing
executed — and `max_runs` is a USE budget keyed PER COMMAND to the canonical digest of
its own argv + artifacts + max_runs (rev-7, Claude re-pin-5 request 1: a re-signed plan
that adds commands resets no other command's budget; a re-sign that changes a
command's argv, artifacts, or max_runs starts a genuinely different budget), so a
FRESH request id cannot reset it (`BUDGET-EXHAUSTED`). A corrupted usage ledger FAILS
CLOSED (rev-7, ChatGPT re-pin-5 blocker 3): a missing budget file means zero uses, a
valid file means its recorded count, and a corrupt/inconsistent file is never a fresh
allowance. Rev-9 (Claude re-pin-7 blocking) retypes that integrity failure from a
TERMINAL disposition to a HOLD: corrupt usage state logs `BUDGET-STATE-CORRUPT`,
executes nothing, and writes NO disposition — so once the owner repairs or removes the
corrupt file the SAME request id runs again (recovery is not an owner re-queue of a
fresh id; a corrupt broker-local file must not permanently blacklist a request the way
a corrupt plan would, P0-19a/b). Rev-8 closes two silent-zero
holes in that fail-closed rule: a usage file that PARSES but is structurally invalid
(`[]`, `"str"`, `null`) is CORRUPT, not zero (ChatGPT re-pin-6 P1-3A, P0-20d); and an
unreadable or
unshapely EXECUTION-HISTORY record yields `CORRUPT:<file>` so the per-command
history count fails closed rather than silently under-counting past
runs (ChatGPT re-pin-6 P1-3B, P0-20e — while such a record stands, every dispatch
for any command is HELD until the owner repairs it; rev-9 per Claude re-pin-7: HELD,
not terminal-refused, same repair-then-rerun-same-id path as corrupt usage). Likewise a corrupt
REQUEST-STATE file — malformed JSON, valid-JSON-but-not-an-object, or a file that
exists but cannot be read (`OSError`; rev-9, ChatGPT re-pin-7 P1: unreadable is the
same corruption class, never a crash and never a silent "never seen") — is an
`unreadable-corrupt` sentinel the broker HOLDS
(`LEDGER-STATE-CORRUPT`, request neither executed nor treated as unseen;
P0-20f/20g/20h) — "never seen" must never be the reading of a file that exists but
cannot be parsed (Claude re-pin-6 non-blocking 1). A plan-file-ABSENT — like an
unsigned or signature-FAILED plan — is
authorization UNVERIFIABLE, not verified-absent (rev-6, Claude condition 3; extended
rev-7 per Claude re-pin-5 required change to cover present-but-unverifiable plans): queued
requests stay PENDING with no disposition written, so a later owner signature
authorizes the same id — unverifiable authorization can never permanently blacklist. A spawn
whose PROCESS CONSTRUCTION fails (OSError, empty argv, NUL byte, or any other
exception raised before the process exists) is a DEFINITE never-executed outcome
(rev-6, Claude condition 4; scoped precisely rev-8 per ChatGPT/Claude re-pin-6
shared blocker): a complete failure record with `spawn_succeeded: false` is written
immediately with NO budget consumed, never a `started` state awaiting UNPROVEN on
restart. A failure AFTER construction — the process ran but communicate timed out
or its output was undecodable — is recorded as an EXECUTED-with-error outcome and
DOES consume budget (rev-8): an executed command can never be downgraded to
never-spawned to evade the use-budget, and output is decoded lossily so decode
itself cannot fail (P0-17d). Rev-9 (ChatGPT re-pin-7 P0 blocker) closes the last
escape hatch in that post-spawn region: an exception raised INSIDE the timeout
cleanup — `kill()` or the reap failing — used to leave the handler before budget
accounting, so the whole region after a successful `Popen` construction is now
guarded end-to-end: cleanup failures are folded INTO the recorded error, and on
EVERY post-spawn path the child is killed/reaped, `bump_usage` runs, and a durable
record with `spawn_succeeded: true` is written before control leaves (P0-17e/17e2 —
a timeout whose kill() itself raises still consumes the budget and is durable;
P0-20h/9e — an OSError'd state file or an invalid-UTF-8 signed plan can neither
crash a pass nor re-run executed work). Rev-10 (ChatGPT re-pin-8 P0 + Claude
re-pin-8 blocking) closes the ACROSS-PASS gap in that same region: when a
post-spawn ACCOUNTING write itself fails — the budget counter or the durable
completion record cannot be written — an in-pass halt is not enough, because a
daemon retry or systemd restart would walk past it and hand a fresh id a free
re-execution of a command that already RAN. The halt is therefore durable: a
`accounting-halt.json` marker in the state root is written at every such site
(`write_accounting_halt`), and while that marker EXISTS every pass dispatches
NOTHING — it refuses at the top of `run_pass`, before plan verification, exit 4
(rev-12: `EXIT_ACCOUNTING_HALT`, distinct from the pending-publish exit 3; the
provisioned systemd unit sets `RestartPreventExitStatus=4` so the supervisor
cannot auto-restart past a halt), publication withheld (P0-22b proves a later
pass cannot walk past it). A failed
counter write additionally still writes the completion record (flagged with the
counter failure), so execution-history accounting — the second ledger — exhausts
the budget for any fresh id carrying the same signed command EVEN AFTER the owner
clears the marker and repairs the counter (P0-22c); the marker can never buy a
free retry. OWNER RECOVERY for an accounting halt: repair or remove the failed
ledger file, confirm the affected child's actual outcome from the durable record,
then REMOVE the marker — the same repair-then-rerun-same-id discipline as every
other integrity HOLD, never a terminal blacklist. A failed completion-RECORD
write holds state at `started` (a restart classifies it UNPROVEN, never re-runs
it) and writes the marker (P0-22d): no path may end with a child executed and no
record and no halt. The HALT ITSELF FAILS STOP (rev-11, ChatGPT + Claude re-pin-9
shared blocker): in rev-10 the marker write was best-effort, so if it failed like
the other writes a fresh id could execute anyway, and the daemon treated its rc 3
as transient and retried after sleep. Rev-11 closes this three ways: (a) an
IN-PROCESS LATCH — `write_accounting_halt` sets a process-level flag and every
pass entry checks it, so a halt whose marker could not be persisted still blocks
every later pass for the life of the process (P0-22f: the counter write fails
AND the halt-marker write fails, with the record write succeeding and no mirror
configured for that leg — the latch still blocks every later in-process pass;
rev-12 states the leg exactly, per Claude/ChatGPT re-pin-10. The mirror-landed
variant is P0-22g, the total-failure in-process variant P0-22g2); (b) an INDEPENDENT
DURABLE MIRROR — the marker is mirrored to `--halt-mirror-dir`, a directory the
owner provisions on separate durable storage at broker setup (OPTIONAL since the
2026-12-31 owner ruling, rev-27: with no mirror configured the primary marker is
the sole durable stop, P0-22y); the mirror write
sits at the END of the write path (a mirror failure can never abort the primary
marker), and every pass entry and the daemon check BOTH paths (P0-22g/22g2);
(c) the daemon exits IMMEDIATELY on the accounting-halt rc 4 — never sleep-and-
retry (P0-22g). Rev-12 (ChatGPT re-pin-10 P0: while `Restart=on-failure` could
auto-restart the process, the in-process latch died with it and a fresh id could
re-dispatch): the accounting halt exits with its OWN status 4 and the provisioned
systemd unit sets `RestartPreventExitStatus=4` (keeping `Restart=on-failure` for
transient classes), so no new process exists until the owner acts; AND
`--halt-mirror-dir` is no longer optional in a provisioned deployment — `--verify`
FAILS unless the mirror is configured, exists, is writable, and sits on a
DIFFERENT filesystem (`st_dev`) than the state root, so the bounded-residual
statement below is true of the DEPLOYED configuration, not only of one an owner
might choose (P0-22l); a mirror whose read itself fails (a stale-mount
`Path.exists()` raising `OSError`) is treated as a halt, never as a miss
(P0-22m). With that provisioning, total durable-write failure inside
the state root still leaves the mirror as the durable stop a genuinely fresh
process honours: fresh id, fresh process, rc 4, zero dispatch until the owner
clears the mirror (P0-22k). Rev-13 makes honouring the mirror a START-TIME
ENFORCEMENT instead of an owner habit: the provisioned unit runs
`--verify --state-dir … --halt-mirror-dir …` as `ExecStartPre`, and every
`run_pass` entry carries its own startup gate — a process whose mirror is
configured EQUAL to the state root dispatches NOTHING (rc 4,
`MIRROR-CONFIG-INVALID`, before any fetch or spawn; P0-22n), so the
cross-restart stop for any configured mirror no longer depends on someone
remembering to pass the flag (ChatGPT re-pin-11 repair 2 / Claude blocking).
OWNER RULING 2026-12-31 (rev-27): the host carries ONE storage device, so an
UNCONFIGURED mirror is a legal degraded mode — passes proceed, every pass logs
`MIRROR-OPTIONAL-UNCONFIGURED`, and the state-root marker alone is the durable
stop (P0-22y proves the marker still fails a fresh process closed; residual
owner-accepted: a state-filesystem failure can erase ledger AND halt marker
together). An independent mirror is OPTIONAL; a fake one is not — every
rev-13..rev-17 requirement stands unchanged for a CONFIGURED mirror. Rev-14 makes independence a PER-PASS invariant rather than a start-time condition: the mirror volume can unmount AFTER startup and re-expose an empty underlying directory on the state filesystem, and a direct `--once` invocation never ran `ExecStartPre` at all. Enforcement is a durable sentinel `.m0-mirror-independent` written into the mirror at provisioning and re-checked at EVERY `run_pass` entry: the gate stats the sentinel AFTER first-contact provisioning (provision-then-compare, so a same-filesystem first pass cannot slip through), an `st_dev` equal to the state root — provisioned into an exposed mountpoint, or a previously-good sentinel left stale by a lost mount — is a halt (rc 4, `MIRROR-NOT-INDEPENDENT`, zero fetch or spawn; P0-22q covers both landing positions in genuinely fresh processes, the direct `--once` bypass included), an absent sentinel that cannot be provisioned (unmounted root-fs mountpoint, EACCES) is a halt, and a state root that cannot be statted is a halt — independence unprovable is never a miss. Rev-15 upgrades the check from INEQUALITY to EXPECTED IDENTITY (ChatGPT + Claude re-pin-13): inequality with the state root cannot tell the provisioned mirror from a DIFFERENT filesystem that merely answers at the path after the volume disappeared. The sentinel now carries a random identity token generated at setup provisioning, recorded OUTSIDE the mirror in `/etc/m0-broker.env` (root:$BROKER 0640 — the SAME file the unit loads via `EnvironmentFile=`, and which rev-16 makes the runner load ITSELF from that fixed on-disk path, so a direct invocation with a clean environment cannot drop the identity; an explicitly exported `M0_MIRROR_IDENTITY` is honored as a recorded identity too): every pass (and `--verify`) requires the mirror sentinel's token to MATCH the recorded identity, and rev-16 makes the identity MANDATORY — a production `--once`/`--verify` with no recorded identity anywhere is a halt (rc 4, `MIRROR-IDENTITY-UNPROVISIONED`), never a silent fall-through to the legacy branch (P0-22u). A recorded identity with a missing, unreadable, or foreign-token sentinel is a halt — the runtime NEVER (re-)provisions an identity, only setup does, as an explicit owner act — and the gate never creates a missing mirror path, so only owner-provisioned storage can ever be trusted (P0-22r: substituted empty directory on a third filesystem halts fresh-process `--once` AND `--verify`, provisions nothing; foreign-token sentinel halts; restoring the provisioned volume resumes normal passes). An existing sentinel whose stat fails is a halt, never a silent overwrite. Provision-then-compare survives ONLY as an explicitly selected development bootstrap — the hidden `--dev-allow-unprovisioned-identity` opt-in (rev-16, ChatGPT re-pin-14 fix 3): a production invocation cannot reach it by forgetting an env file, and its use is loud (`DEV-MODE` line). A sentinel whose recorded bytes cannot be decoded (invalid UTF-8) is an unprovable identity — named rc-4 halt at the compare site and a `VERIFY FAIL` at `--verify`, never an uncaught `UnicodeDecodeError` crash into the `Restart=on-failure` loop (rev-16, ChatGPT re-pin-14 P2). The sentinel token is plaintext inside the mirror: the identity check defends against ACCIDENTAL substitution (lost mount, wrong volume, stale path), not against an adversary who can read the mirror itself — same single-operator threat bound as §3.8 (Claude re-pin-14, stated here explicitly). Rev-17 (ChatGPT + Claude re-pin-15): the identity file's ownership and mode (root:$BROKER 0640) are normalized UNCONDITIONALLY by setup after the create-or-preserve branch, so an install upgrading from a rev-15-era 0600 root-owned file has its permissions repaired before the runner is started or verification is attempted (P0-22w executes the real extracted block against a rev-15-style 0600 file and asserts mode 0640, token preserved, nothing world-readable); production identity loading is tied to the FIXED configured path — there is NO production-selectable identity-file override (the alternate-path option exists only behind the hidden dev opt-in, and P0-22v proves a flagless invocation ignores both the flag and the dev env var); and the explicit-env fallback is stated property: with NO identity file present, an explicitly exported `M0_MIRROR_IDENTITY` is honored as a recorded identity (Claude re-pin-15 NB2 — an absent file means "not yet provisioned on this host", which is exactly the dev-bootstrap window; once the file EXISTS it is authoritative and an unreadable/tokenless file halts fail-closed, the env token cannot substitute for a corrupt production identity file). The provisioned unit additionally declares `RequiresMountsFor=$HALT_MIRROR` (P0-22k asserts the unit text), so systemd itself will not start the daemon while the mirror volume is missing; the per-pass gate carries the property from there. The PRIMARY marker read at pass
entry is guarded the same way the mirror read is: an `OSError` there (a stale
mount under the state root) is a halt, never a miss — rc 4, loud
`PRIMARY-MARKER-READ-FAILED`, and the read error is recorded on the mirror if it
is readable (P0-22o). A mirror-write FAILURE after a primary success is a
RECORDED recovery condition, not a silent degrade: the primary marker is
re-written with `mirror_write_failed=true` + the error and logged loud
(`ACCOUNTING-HALT-MIRROR-FAILED`), and the residual of that record is HONESTLY
BOUNDED by proof, not prose — the annotation lives in the PRIMARY marker only,
so the named residual is exactly the single-point sequence (mirror write failed,
THEN the state root is later lost with the mirror still empty), and P0-22p
demonstrates that sequence dispatches rather than claiming it is covered.
Provisioning requires a REAL separate durable volume for the mirror: `st_dev`
difference is enforced mechanically, and `tmpfs`/`/dev/shm` satisfy it while
being volatile — named explicitly as NOT acceptable for production (the
P0-22k/22l legs use `/dev/shm` only as a distinct-device stand-in). The residual
is now precisely: (i) the correlated loss of BOTH real independent volumes —
state root AND separately-mounted mirror — and (ii) the single-point
mirror-write-failure-then-root-loss sequence named above; no mechanism can
distinguish either from a fresh install; they remain the declared
§3.8 residual, and re-authorized execution then follows the protocol. The marker RECORDS the
firing site's `use_key` and full argv — the owner confirms that command's side
effects from the surviving record or the child itself BEFORE clearing the halt,
then removes the marker file(s) (P0-22c exercises clear-then-hold). Rev-11 also
fixes publish correctness surfaced by its own P0-22e guard: an evidence copy that
fails with `OSError` is logged (`PUBLISH-COPY-FAILED`), the id is NOT marked
`published`, and the pass exits 3 so a later pass retries the copy (rev-10's tail
blindly marked every pending id published whatever the copy did) — the
pre-spawn started-save site is likewise guarded — but there the child was never
created, so the honest disposition (Claude re-pin-10: rev-11 prose claimed a halt
that the code never performed) is a loud `STARTED-SAVE-FAILED` log, NO state, no
dispatch for that request only, and the pass CONTINUES to the next request —
nothing executed, so there is no accounting uncertainty to halt for (P0-22i
asserts exit 0 and the next request running). The post-record executed-save
failure IS the accounting halt (P0-22h); the publish copy failure leaves the
record unpublished for the next pass (P0-22j). Rev-10 also folds `UnicodeDecodeError` (a `ValueError`,
invisible to rev-9's `OSError` catches) into the SAME corruption class at every
ledger read — `Ledger.load`, `pending`, `record_history_count`, and the
started-branch record read, where rev-9 caught ONLY malformed JSON — so a child
that printed non-UTF-8 into a terminal can never crash every later pass
(P0-22e/23: bad-byte state, usage, and history files yield the same HOLDS, and
the bad bytes are never rewritten or silently skipped); the publish copy-loop is
byte-exact (`read_bytes`/`write_bytes` — evidence is copied verbatim, never
decoded: P0-22e surfaced that rev-10's own copy step was a decode site, fixed in
the same rev). Restart recovery INSPECTS THE DURABLE RECORD BEFORE classifying a
`started` state as uncertain (rev-7, ChatGPT re-pin-5 blocker 2): a `started` state
whose record proves `spawn_succeeded: false` recovers as the DEFINITE spawn failure
the record documents, never as UNPROVEN — a definite outcome can never degrade into
uncertainty merely because the host crashed between two durable writes (P0-18). The
queue is read as BYTES and decoded PER LINE (rev-7, Claude re-pin-5 request 5): one
undecodable byte refuses exactly its own line (`invalid-<hash>`) and cannot stop the
rest of the pass. RESIDUAL TRUST BASE (rev-7, Claude re-pin-5 request 3, stated
rather than implicit): the signed plan pins only the LISTED artifacts — a script that
sources another file, or the interpreter resolved from PATH, is outside the signed
set; and artifact verification reads the worktree at `origin/branch` from which the
command then runs, so the protection assumes nothing else writes to that worktree.
A refusal record is a detected bypass attempt — visible to the
council, never silently dropped. The initial Wave-0 plan is drafted, digest-established,
owner-confirmed, and broker-authenticated in exactly that order (ChatGPT re-pin-2 §6);
an unverifiable plan is a PENDING state (rev-6, Claude condition 3; rev-7 extension),
never an execution
exception to plan-gating and never a permanent refusal.

**3.4 — Capture outside the execution boundary.** The broker pushes the full record of
every operation — request, exact argv, start/end timestamps, exit code, complete
stdout/stderr including failures, digests of produced artifacts, and the authenticated
plan digest the request matched — directly to the evidence repo under its own key, as
commits Hermes neither authors nor relays. Hermes may cite URLs; it cannot author, edit,
or reorder those bytes. Publication is not silent: every git step (fetch, write, commit,
push) is exit-checked, each request's durable state reaches `published` only from a
CONFIRMED push, evidence left unpushed is re-published on the next cycle WITHOUT
re-executing the command (the durable ledger proves the outcome), and repeated push
failure exits the runner non-zero so systemd restarts it with backoff and a stalled
evidence pipeline becomes loud rather than quiet (§3.5). The runner's `--once` mode
performs exactly one fetch/process/publish cycle and exits — the mode the test harness
and any manual verification use; `--daemon` is the systemd loop (rev-5: `--once` is
implemented, not merely claimed — proven by regression test P0-10).

**3.5 — No-unlogged-path rule + per-wave manifest.** Any M0-relevant operation class
that cannot be routed through or observed by the broker is excluded from the wave and
recorded in the explicit "what was not run" list, treated as unproven — never silently
assumed captured. Each wave commits: the broker's full wave record, the pass AND
fail/skip rows, the wave's transcript rows, and the not-run list. Any planned operation
missing from the broker record is a delta row with a stated reason (delta duty).
Because capture is full, retention is bounded: raw evidence lives in the private
evidence repo under branch protection for the project's duration; at each wave close the
OWNER publishes a retention pack (rev-23 re-attribution per Claude re-pin-22: the frozen
 runner builds and publishes nothing beyond its evidence-branch commit — the pack is an
owner host-side git act from the step-5 export + manifest unless/until a separately
council-ruled script change gives it to the broker) — the wave manifest, every record's
request/argv/timestamps/exit-code/plan-digest, full record and artifact SHA-256s, and
the evidence-branch HEAD at close — committed to the PUBLIC toolstack repo
(`workflows/m0-retention/`). Public-record permanence therefore rests on small digests
plus pack hashes that survive any private-repo deletion, while bulk stdout/stderr stays
private without pretending months-to-years of private history is a public anchor
(ChatGPT re-pin-2, repair 6). **Anchor independence (rev-21; Claude re-pin-20 advisor
finding + ChatGPT re-pin-20 P1-1).** The retention pack as written above is committed
through the agent-accessible path and therefore cannot ANCHOR anything against the
owner-accepted write-class residual (which holds admin on the public repo): a pack
committed under that credential is rewritable by it. The wave-close anchor the council
must actually rely on is therefore recorded OUTSIDE every credential in the §3.6(g)
inventory, by the owner (no agent involvement): each wave close's evidence-branch HEAD
SHA and retention-pack digest are written to an owner-held external record at wave
close — GitHub Sigstore/Rekor publication of the pack commit where the owner's
toolchain supports it (append-only, third-party-verified), and/or the owner's own
offline ledger entry — and the council treats branch content as unanchored until the
anchor for that wave exists outside the residual's reach. Where neither external
recording was made, the protocol must state that branch provenance for that wave is
consistency-checked only (internal history + diff-to-journal mapping), NOT anchored,
and must not claim forgery-resistance for it (Claude re-pin-20: no non-PAT-writable
reference channel exists otherwise). **Two anchored classes (rev-22; ChatGPT re-pin-21
P1-2 items 3–4):** an *anchored wave* carries BOTH a §3.5 external wave-close anchor
(owner-recorded HEAD SHA + retention-pack digest, outside every §3.6(g) credential) AND
a §3.6(d') step-5 journal export delivered and verified per that step's (a)–(e); a
*consistency-checked-only wave* carries neither, must state so explicitly in its
evidence pack, and may not be presented as anchored or forgery-resistant. The wave
class is a required field of every wave manifest and every council vote record; a wave
that fails step-5 verification under §3.6(d') is dispositioned UNPROVEN per step-5(d),
never silently downgraded; ANY partial state — external anchor present without a verified
export, or a verified export without an anchor — is likewise UNPROVEN and binds nothing
(ChatGPT re-pin-22 P2-2 + Claude: anchored requires BOTH, consistency-checked-only
requires NEITHER, no mixed state binds). **Wave-close duty attribution (rev-23; Claude
re-pin-22 required fix; rev-24 amended for the A2 adoption):** every wave-close duty names WHO performs it with WHAT code.
**Change allow-list (rev-24; replaces the five-frozen-script byte-identity claim for this
cycle ONLY — ChatGPT re-pin-23 P1-2 + owner ruling A2 ADOPTED):** `scripts/m0-broker-runner.py`
and `scripts/qa/test_broker_p0.py` are CHANGED BY RULING in rev-24 (runner gains the read-mostly
`export-wave` subcommand; the suite gains P0-45 covering it; no other runner behavior is
touched); `scripts/m0-broker-setup.sh`, `scripts/m0-broker-revoke-keys.sh` and
`scripts/qa/gates_v13.py` remain byte-identical to 132c92a6; the §3.8 architecture slice remains
byte-identical (standing carry criterion). The claim table must enumerate the changed files
mechanically (`git diff --name-only <132c92a6-lineage-base> <pin> -- scripts/`) rather than assert
blanket identity. Under rev-24 code the broker runner performs exactly two publication-adjacent
duties: the evidence-branch commit via its deploy key (§3.7 — the only duty with push or key
access), and `export-wave`, which by construction performs NO push, reads NO signing key, opens NO
network, and writes only the owner-named output paths. Retention-pack construction/publication,
the public transparency checkpoint, and any public-repo write are NOT runner duties under
rev-24 code — they are owner-performed host-side acts (git commit/push from the export +
manifest) or, if ever automated, require a separately council-ruled script change; this
protocol must never attribute them to the broker where no implementing code exists, and where a
duty is not yet implemented it says NOT-YET-IMPLEMENTED instead of implying capability
(ChatGPT re-pin-22: an unapplied proposal is not an implemented capability).
**Export delivery channel (rev-24; owner ruling — the council channel is GitHub, already
the council's pinned-URL retrieval substrate of §3.7/§3.9):** the export bundle + its
manifest are committed by the owner to a DEDICATED protected branch `evidence-m0-exports`
of the private evidence repo (the §3.5 protection contract — force-push + deletion
disabled — applies to `evidence-m0-exports` itself; rev-24 P2-1 fixes rev-23's wrong
cross-reference to §3.6(f); export commits sit OUTSIDE the §3.6(d') broker-completeness
interval so they trigger no anomaly rule), and the retention pack to the PUBLIC toolstack
repo `workflows/m0-retention/` per above; council members retrieve via pinned raw URLs
(`raw.githubusercontent.com/<repo>/<full-SHA>/<path>`) and recompute digest, record count,
and interval span from their own independent fetch, cross-checked against the digest/count/span
the OWNER stated in the council channel (rev-24: a repo-resident manifest never self-authenticates
— Claude re-pin-23); a complete file is proven by the owner-stated digest matching the council's
recomputed digest, truncation fails loudly by digest
mismatch. Chat paste of the export is a declared FALLBACK for export sizes the council
can retrieve otherwise, and requires the manifest digest embedded in the dispatch prompt
body so paste-channel truncation stays detectable. **Pinned-pin discipline (rev-22; ChatGPT re-pin-21 P1-1) is a council obligation:**
the council re-derives every pin mechanically (`git log -1 --format=%H <pin> -- <path>`,
`git show <pin>:<path>`) instead of trusting any artifact's own naming. Every council-facing artifact
names the exact pins it was produced from, and a claim-table
generator cited by a dispatch is admissible ONLY as the blob AT the code pin: an earlier
commit of the generator's history can carry needles that abort at generation and cannot
have produced the reviewed table — pinning such a blob is the exact defect rev-22 closes.
The five numbered claim-table pins of a dispatch (protocol, runner scope, generator blob,
claim table, run artifacts) are re-derived BEFORE any finding of that dispatch is
accepted. Where re-derivation is impossible — an export the council suspects owner-edited, or a pinned blob whose pin does not resolve to the named content — the
item is dispositioned UNPROVEN per §3.6(d') step 5(d) and surfaced to the owner, never
accepted on the artifact's own word.
The PUBLIC retention repository carries the SAME protection
contract as the private one (rev-5; ChatGPT re-pin-3 repair 5): force-push and branch
deletion disabled, each wave's pack commit pinned by digest in that wave's evidence pack,
and the council independently retrieves the pack and verifies pack digest +
evidence-branch HEAD at every wave close — a Wave-0 configuration and verification
requirement, with a test pack published and council-fetched during Wave 0 itself. Absence
of Rekor is never classified as a failure when this mechanism verifies (ChatGPT re-pin-3 §6).

**3.6 — Cutover bypass-detection test (Wave-0 gate; ChatGPT's required test).**
Immediately after cutover, before any later wave consumes a command whose truth depends
on capture completeness, all seven of the following are executed and committed (rev-19: legs (a)–(f) + (g); (g) restated rev-20):
(a) the Hermes identity attempts host SSH — must be refused, host-side log line
captured; (b) the Hermes identity probes the docker socket — must be permission-denied;
(c) an out-of-plan request to the broker — must produce a refusal record; (d) a
broker-authored evidence commit — the council fetches the evidence repo raw URL and
verifies the commit author and payload directly; AND the full
branch-history reconciliation of §3.6(d') below — enumerating every commit added to
the evidence branch since the last council-accepted checkpoint, not only commits
whose author metadata appears to be the broker; (e) the broker's signed-plan gate — the
council fetches `workflows/m0-plans/open.json` + `open.json.sig` raw, runs
`ssh-keygen -Y verify` itself against the owner's pinned key, and confirms a tampered
variant is refused (the test suite's P0-2 is the reproducible sim of this); (f) the
durability contract — the council verifies from the broker's unit file and the test
suite (P0-6/7/8/12) that restart cannot re-execute a decided request, an uncertain
execution surfaces as UNPROVEN, and ledger writes fsync file AND directory. Together,
(a) + the setup script's pre-cutover fingerprint inventory VERIFY revocation — every
credential the inventory listed gets an expected state re-probed live, results
consolidated as EXPECTED=/OBSERVED= lines in `cutover-verification.txt` (rev-6;
inventory-wide; per-container copies get
their own probe checklist) — rather than assuming the
removal step succeeded. An inventory-less invocation REFUSES at entry (rev-7:
`M0_INVENTORY` unset ⇒ refuse + non-zero exit, replacing rev-6's WARN-then-fail;
regression test P0-11e) — an incomplete verification is a failed verification.
(g) **Credential-class re-probe — non-SSH (rev-19; restated rev-20 under owner ruling (d) from re-pin-19 P1-1/P1-2; round-07 `DP-W0-pre-cutover-halt`, `DP-W0-owner-ruling-readwrite`).** Every non-SSH credential the agent held pre-cutover and usable against github.com (Personal Access Token in any holder: env, file, askpass helper) is re-probed post-cutover and recorded inventory-wide in `cutover-verification.txt`. For EACH credential the record states, without exposing the secret: class and provider; holder/source (env var name, file path, or credential-helper identity); repository/account scope; expected read outcome; expected write outcome; observed result; pass/fail disposition. An incomplete inventory record is a FAILED verification — silence is not a pass (P2-2). Outcomes are recorded per credential and distinguish authentication states (P1-1): an anonymous 401/403 proves nothing about a credential's access and never counts as evidence of denial.

| probe | expected outcome under ruling (d) | disposition if observed |
|---|---|---|
| credential-authenticated API read (evidence repo) | ALLOWED — this is the accepted residual (§3.2) | record as accepted access; not a failure |
| credential-authenticated git-protocol read (evidence repo) | record observed result (200 or 403 are both acceptable facts) | record observed; expected read access is never a failure |
| credential-authenticated push/write (evidence repo) | NOT attempted by any party — no write or write-adjacent probe is executed in Wave 0 | if a write authorization or a non-broker evidence-branch commit is ever OBSERVED (via §3.6(d) fetch), it is a provenance anomaly: reconciled and surfaced; FAILED gate if it lacks a broker-journal match |
| broker deploy-key write | successful broker-authored commit | covered by leg (d) independent council fetch; leg (g) cross-references (d) — deploy-key success is never evidence about any other credential's scope |

Ruling (d) (owner directive, verbatim: "proceed with the PAT you have with the current read-write scope. The risk is very minimal") WITHDRAWS rev-19's demand that write capability be established absent: under ruling (d) it is an owner-accepted residual, so leg (g) records rather than refuses. The anti-bypass property moves to §3.6(d)/(d'): the council independently fetches the evidence branch, enumerates EVERY commit added since the last council-accepted checkpoint, and reconciles each commit's SHA and per-file content against the broker journal under the §3.6(d') procedure, verified against the §3.5 anchor — so a write made through any other credential, however its author metadata is dressed, lacks a journal-and-anchor match and surfaces as a FAILED gate regardless of the accepted capability. Until §3.6(d') and the §3.5 anchor are both executed at a wave close, this property is UNPROVEN by construction (Claude re-pin-20 advisor finding), and no evidence row from that wave binds. Any read or write authorization via a credential ABSENT from this leg's record is a failed verification — a credential that IS in the record showing its recorded accepted access is the disclosed residual itself, not a bypass. This leg exists because §3.1's inventory is SSH-shaped and would otherwise pass while a held github.com credential outlived the cutover unmentioned.
**3.6(d') — Full branch-history reconciliation (rev-21; ChatGPT re-pin-20 P1-1;
owner ruling (e) — protocol-only).** The anti-bypass property is proven ONLY by the
following procedure, executed by the council at each wave close and at cutover
verification. Checking that broker-authored commits exist and match is NOT sufficient:
author and committer metadata are plain text any write-capable credential can set, so
the procedure must account for EVERY commit in the interval.
1. **Checkpoint.** The starting point is the last evidence-branch HEAD the council
   independently fetched and ACCEPTED in a prior vote record (for the first run: the
   HEAD recorded at cutover verification). A checkpoint the council has not itself
   fetched and accepted is not a checkpoint.
2. **Enumerate the whole interval.** Fetch the evidence branch directly (raw/HTTPS
   git fetch, not through Hermes) and list EVERY commit with
   `git rev-list <checkpoint>..<wave-close HEAD>` — not a filtered or author-selected
   subset. `git merge-base --is-ancestor <checkpoint> <HEAD>` must succeed: a history
   where the checkpoint is not an ancestor (rewritten or grafted branch) is itself a
   gate FAILURE, not merely an anomaly.
3. **Reconcile each commit.** For every commit in the interval: its SHA, author
   metadata, and the exact per-file diff must map to broker journal content — the
   record IDs its diff touches (`records/<id>.json`, `refusals/<id>.json`), each
   record's request/argv/timestamps/exit-code/plan-digest, and the wave manifest. A
   commit may be accepted as broker-published ONLY on this content mapping; author
   metadata reading `m0broker` proves nothing on its own and never closes a mismatch.
4. **Fail loud.** Any unmatched commit, unexplained changed file, record present in
   the journal but absent from the branch (or vice versa), or gap in history is a
   FAILED gate — surfaced to the owner, never waived by metadata appearance.
5. **Reference-channel requirement (rev-22 executable specification; ChatGPT
   re-pin-21 P1-2).** The journal data supporting step 3 must reach the council through
   a channel the accepted write-class residual cannot rewrite AFTER the fact, by the
   following procedure — no other acquisition path is admissible under the standing
   residual:
   (a) **Export (rev-24: runner-side `export-wave` — proposal A2 ADOPTED by owner ruling
       2026-12-04; supersedes the rev-23 owner-manual procedure).** The broker runner
       implements `export-wave` (scripts/m0-broker-runner.py, rev-24; membership rule
       corrected rev-26 per owner ruling Q4): given the council-accepted checkpoint SHA
       and HEAD SHA of the §3.6(d') interval, it derives interval membership
       mechanically as the UNION of per-commit touched paths from
       `git show --no-color --name-status` over every commit in `git rev-list` of the
       interval (merge commits contribute NO name-status lines), cross-checked against
       the net diff `git diff --name-only <checkpoint>..<head>` — a net-diff path
       missing from the union is a merge hole and FAILS THE EXPORT CLOSED (see the
       merge-handling paragraph under step (c); the 5(d') wording is retained ONLY for
       the council's independent re-derivation of pins), verifies every
       mapped file exists byte-matching its record blob in the durable store, assembles a
       MANIFEST (rev-25 amendment per owner ruling (b), ledger
       `DP-W0-rev25-owner-rulings`: the schema IS the implemented schema, exact JSON
       keys of the sidecar written by the pinned runner: `checkpoint`, `head`,
       `exported_at`, `export_name`, `export_sha256`, `export_bytes`, `span`
       (object, rev-26 amendment per owner ruling Q1 option (a) — the
       TEXT follows the IMPLEMENTED schema, P0-45d pins the emitted keys:
       `commit_count`, `first_commit`, `last_commit`, `first_date`,
       `last_date`), and flat counts `record_count`,
       `refusal_count`, `file_count`, plus a `note` field pointing at 5(e). The rev-24 aspirational field list (wave id, state-root, code pin as
       manifest fields) is SUPERSEDED: wave identity, state root, and code pin are
       carried OUTSIDE the manifest — the wave dispatch plus the 5(e) owner
       announcement carry identity, the tar's member paths are exactly relative to
       the state root so the store is named by the path form itself, and the pinned
       export-commit + code-pin SHAs are dispatch fields the
       council verifies against the dispatch itself; a manifest inside a
       credential-writable channel is self-describing, never authoritative
       (owner override `DP-W0-rev24-owner-rulings`), so no manifest-internal field
       can bind anything. The per-member detail (member, sha, path, source) lives in
       the bundle's `export-index.json` member INSIDE the tar, and interval
       reconciliation remains 5(c)'s both-directions rule, unchanged. One disclosed
       implementation property (rev-25 per ruling (c), ChatGPT non-blocking): the
       interval walk resolves positions with a per-commit list scan — quadratic in
       interval length, harmless at realistic wave sizes, improvable to a SHA-keyed
       dict without semantic change in a future cycle), bundling the
       members into a single tar under a fixed
       deterministic order outside BOTH the durable store and the working tree, and prints
       digest/count/span on stdout. The command performs NO push, touches NO signing key
       and NO network, and refuses outright on a pre-existing tar, manifest, or torn partial for the interval
       (no-clobber) and publishes tar + manifest atomically by hard-link INSIDE the
       same failure-handled region — a manifest failure AFTER tar publication prints
       EXPORT-REFUSED, names the published tar and the missing manifest, and exits 2
       WITHOUT deleting the tar (append-only evidence trail); an orphaned tar is NOT
       admissible evidence on its own, even if quoted by the owner's announcement, and
       the wave's capture-completeness claim stays UNPROVEN until a complete export
       (tar + manifest) is delivered through 5(b); the sanctioned recovery from such a
       partial state is a fresh --export-out directory, never re-use of the orphaned
       one; it is available
       whether or not cutover has completed, so it can be exercised before Wave 0 binds.
       The owner performs the export at wave close by ONE runner invocation of this
       command (§8); any export bundle not produced byte-exactly by the pinned
       `export-wave` is inadmissible.
   (b) **Delivery (rev-24; owner ruling: GitHub IS the council channel — owner override on
       ChatGPT re-pin-23 P1-1, ledger `DP-W0-rev24-owner-rulings`).** The owner commits
       the export + manifest to the dedicated protected branch `evidence-m0-exports` of the
       private evidence repo and names the pinned raw URL in the wave dispatch. **Honest
       trust statement (replaces rev-23's contradictory claim):** this repository IS
       writable by credentials in the §3.6(g) inventory — the owner's standing ruling is
       that delivery through a credential-writable repository is PERMITTED, and this
       protocol states the consequence plainly instead of denying the writability: the
       branch-resident export file is NOT self-authenticating and any integrity claim that
       depends on the repository's non-writability is VOID for this channel. What binds an
       export instead: (i) the export's SHA-256, record count, and interval span are
       stated by the OWNER in the council channel (rev-25 clarification per ChatGPT
       re-pin-24: the binding announcement is an ACTUAL OWNER-AUTHORED MESSAGE posted
       in the council channel — a chat/interview message the owner authors and the
       council members receive as such — NOT a row committed to
       `workflows/m0-interview-transcript.md` or any other file in the PAT-writable
       repositories: a transcript row is repository-resident content and falls under
       the same no-self-authentication rule as the branch export file. Transcript
       read-back remains admissible only as the council's COPY of an announcement the
       owner independently made in-channel), and those
       owner-stated values — never values read only from a repository-resident file
       (Claude re-pin-23 required fix) — are what the council cross-checks its independent
       fetch against; (ii) the full pinned commit SHA of the export commit, the pinned code
       pin of `export-wave`, and the §3.5 external wave-close anchor recorded outside every
       §3.6(g) credential; (iii) the §3.6(d') whole-interval reconciliation over the
       broker-completeness interval, to which export commits are explicitly OUTSIDE the
       scope of every anomaly rule (they are owner commits on a branch the broker never
       writes, and the enumeration never traverses `evidence-m0-exports`). The branch
       carries the §3.5 protection contract applied to `evidence-m0-exports` itself
       (force-push and deletion disabled — rev-24 P2-1: this is the contract's location,
       NOT §3.6(f), which is the cutover durability leg). Delivery never routes through
       Hermes on the council's behalf. Chat paste remains the declared fallback (§3.5)
       valid only with the manifest digest embedded in the dispatch prompt body.
   (c) **Verification.** The council recomputes the export digest; every commit diff
       file touched in the interval must be present in the export BYTE-EXACT and every
       export record must map to a branch commit (both directions); the export span and
       record count must match steps 2–3. A digest, count, span, or byte mismatch is a
       FAILED gate. TWO DISCLOSED MECHANICS (rev-25, per ruling (c) — documented, not
       silently repaired): (i) the export digest is the SHA-256 of the `.tar.xz` AS
       PRODUCED by the pinned runner on the broker host — xz container bytes are NOT
       guaranteed reproducible across liblzma versions or thread settings, so the
       council verifies the digest by recomputing it over the branch-delivered artifact
       byte-for-byte against the owner's 5(e) announcement, NOT by re-tarring on its
       own machine (a re-tar digest mismatch is evidence of a different compressor, not
       of tampering, and must never be scored as a failed gate on its own); (ii)
       merge commits contribute NO name-status lines under `git show`, so the export's
       touched-file union NEVER contains a file touched only by a merge commit —
       precision per owner ruling Q4 (rev-26), replacing rev-25's 5(d')-mapping claim:
       the runner refuses ONLY when a NET-DIFF path is missing from the per-commit
       union (a merge hole); a merge-containing interval whose merge commits touch no
       such exclusive paths EXPORTS NORMALLY. Completeness is therefore guaranteed only
       for paths appearing in NON-MERGE commits plus the net-diff check, and a file
       touched ONLY inside a merge commit is NOT covered by 5(c). A wave interval known
       to contain merge commits is declared CONSISTENCY-CHECKED-ONLY for that property
       with this disclosure; revisit trigger: implement the merge-leg (merge-commit
       diff-to-both-parents enumeration + fixture) the first time a REAL wave interval
       contains a merge — Wave-3 revisit item, owner decision required.
   (d) **Failure disposition.** If the export cannot be obtained through the (b) channel,
       or fails (c), the wave's capture-completeness claim is UNPROVEN: the wave cannot
       be ACCEPTED on the journal, the gap is surfaced to the owner, and it is never
       waived by branch content alone.
   (e) **Trust properties.** The procedure trusts: owner-held storage, the owner's council
       accounts, transcript read-back, the pinned code pin of the pinned `export-wave`,
       the full pinned export-commit SHA, and the §3.5 external anchor recorded outside
       every §3.6(g) credential. It does NOT trust the evidence repository's
       non-writability — that property does not hold and rev-24 stops pretending it does
       (see (b) honest trust statement + owner override `DP-W0-rev24-owner-rulings`). It
       is binding from cutover, when the broker's host-side durable record store exists.
       **Pre-cutover status (rev-24; ChatGPT re-pin-23 P1-3):** the export channel is
       UNAVAILABLE BY CONSTRUCTION before cutover, and the wave class is then decided by
       the §3.5 four-way classification APPLIED EXPLICITLY — no external anchor and no
       export (the universal pre-cutover state) = consistency-checked-only with mandatory
       disclosure; external anchor present but export absent = UNPROVEN, cannot bind; any
       other partial state = UNPROVEN, cannot bind; both present and verified = anchored.
       The pre-cutover statement is a statement of the no-anchor-and-no-export case; it
       never overrides the mixed-state rule.
   The §3.5 wave-close anchor (§3.5 as amended rev-21/rev-22) remains the pinned anchor
   for the branch HEAD and retention-pack digest; this step-5 procedure is the journal
   acquisition leg. The council verifies the wave-close evidence HEAD against the anchor
   BEFORE trusting branch content, so a branch rewritten under the residual is caught by
   anchor mismatch even where every commit's author metadata was forged.

Until all seven are verified, capture
completeness is UNPROVEN and no evidence row binds. A failure here is never repaired by
weakening the test: it returns the project to pre-cutover state and a protocol rev.

**3.7 — Anchoring + independent reconciliation.** The anchor is the evidence repo's git
history — server-side chronology, append-only enforced by push rights (Hermes' evidence-repo access is owner-ACCEPTED read-AND-write-class under rev-20 owner ruling (d), round-07 ledger `DP-W0-owner-ruling-readwrite` — NOT push-rights-none; what the deploy key owns exclusively is the commit PROVENANCE path: §3.6 leg (d) reconciles every broker-authored evidence commit against the broker journal by independent council fetch, so content arriving through any other credential is a provenance anomaly regardless of the accepted capability, inventory-recorded under §3.6 leg (g); force-push disabled via branch protection; the broker's records are never rewritten). Broker commits are plain commits under the broker's identity; their
authentication comes from the deploy key's push rights plus the §3.3 plan signature and
the §3.6(e) council-side verify, not from embedded commit signatures. Public transparency
logging (Sigstore Rekor), where used, is an OWNER-PERFORMED publication under §3.5's anchor
independence rule — never a broker duty: the frozen runner performs no Rekor client call,
and attributing a checkpoint publication to the broker while the runner is frozen is a §3.5
attribution error (rev-23; Claude re-pin-22). Where Rekor is unreachable, the §3.5 public
retention pack plus the owner-recorded external anchor are the anchoring mechanism, and the
council checks the pack digest against that anchor at every wave close. The
council receives
the broker's complete wave record, fetches it directly from pinned raw URLs — never from
a Hermes summary — and reconciles it against the manifest, transcript, pass/fail/skip
rows, and declared operations. Missing records or unexplained gaps ⇒ council REJECT is
mandatory. Hermes is not a trust root for omission.

**3.8 — Limitation statement (required; do not overclaim).** The broker is a separate
account, key, and commit identity on the same physical host — not a second machine and
not a hardware root of trust. A colluding owner can alter the broker; the owner is the
single point of ultimate authority in this project by design (§9). Rev-4 claims exactly
what rev-3 claimed (Grok's accepted wording, unchanged):
completeness of capture against Hermes as adversarial executor (no host credentials
post-cutover, plan-gated execution, refusal records, council-fetched evidence). Rev-4
does not claim: cryptographic proof of honesty against the owner.

## 4. T0.5 cold-session row (challenge/response; limits stated)

Rev-1's claim that faking is "structurally impossible" is **withdrawn** (ChatGPT T0.5).
What is true and what is required:

- Hermes cannot open the owner's fresh session (a fresh session carries zero prior
  context by the platform's session semantics). That isolates session state; it does
  not by itself prove the exchange is what it claims to be.
- The owner-pasted line is the cold-session **trigger/input only** — Hermes prepares it
  in advance and it MUST NOT contain the words PASS, FAIL, or CLOSED.
- The fresh session must then produce a response to a follow-up **challenge** that was
  not contained in the prepared paste, and the owner **attests** that the session was
  newly opened with no carried conversation context.
- The cold-session exchange runs as a broker request under the open wave's signed plan,
  so the exchange log lives in the broker's §3.4 record — the same capture path as every
  other command. It is committed and pinned, and the council inspects the exchange at
  its pinned source.
- Pass/fail comes solely from committed command-output evidence under council review —
  never from the paste, the attestation alone, or Hermes.
- Limits stated accurately: this makes silent fabrication by Hermes detectable and
  requires a real human keystroke in a fresh session; it does not constitute
  cryptographic proof of the operator's cognitive state.

## 5. Destructive-op gating (interview approval + live re-confirm)

Hard rule: nothing irreversible runs until (i) this protocol is council-ACCEPTED
(PR #17), (ii) the specific op's blast radius was presented in the approval question,
and (iii) for the class below, a fresh live confirmation is given immediately before
execution.

**Live re-confirm class** (Grok amendment 4 + ChatGPT C2): irreversible destruction or
removal of an authoritative or recovery copy of real data — e.g. C3 original-volume
removal/purge, any restore onto a non-drill path, deletion of a source volume/backup/
archive that is part of the only remaining recovery path, host-destructive actions
outside the compose project. Immediately before execution Hermes prints the exact
command, the resolved target, the live probe (mount/label/free-space/running-state),
and the consequence if any verified copy is unusable; the owner confirms against THAT
line. **If the live probe disagrees with the state described in the interview question
that collected the approval, the prior approval is void** and a fresh live answer is
required.

Interview-collected approvals remain sufficient for reversible in-project lifecycle
(scoped compose up/down of class-C services, sidecar restart, synthetic-job kill) once
the protocol is accepted.

## 6. Wave structure

Five waves. Each wave ends with: evidence committed → council prompt issued → both
verdicts recorded in the ledger → next wave. Council validation is per-wave; multi-wave
evidence is never collapsed into one end-loaded review (both members, Q4).

| Wave | Hermes executes | Owner says (total sentences) |
|---|---|---|
| 0 | (after protocol ACCEPT) broker setup + §3.6 cutover test (owner runs the full §3.1 sequence: phase-1 script, GitHub deploy key, phase-2 inventory, revocation fingerprint list + confirm run); C1/C2 host prep via broker; readiness re-check | the full §3.1 cutover sequence (§8 rows 1–4, not "one script run" — see §8 for the itemized count) + rulings for execution-blocking open decisions (D-06/07/11/17/18, OQ-9 as needed) — shape (c). Wave-0 pack gets its own council validation (§2a). |
| 1 | C3/C4/C5 prep: archive + copy + drill (writes only, zero destructive) | 3 approvals (shape a) + 1 risk acceptance (F-1, shape b) + read-back (§6a) |
| 2 | Build chain: compose up, pin digests, sidecar smoke, archive fetch (§8), **then the cold-session row (§4)** | 1 fetch + 1 paste + 1 challenge answer (§4) + read-back |
| 3 | Verification chain: T-13, T-16, T-15, T-19, T-05, solve attempt, R-4/R-5/R-7 live walk with T-11 evidence (first live execution closes the three exceptions) | 0 unless a live re-confirm (§5) or an irreversible fork appears; + read-back |
| 4 | Evidence pack + prompts | 8 signatures via shape (c): DR §2b (2 rows) + QA §5 (3 rows) + ops §2d + D-18 + M0 CLOSED (one owner transcript; council 2/2 on evidence per §1a) + final read-back |

**Irreversible fork rule.** The moment live execution reaches something irreversible
that wasn't anticipated, Hermes stops, presents the fork as a shape (a)/(b) question,
and waits. No proceeding on inference.

### 6a. Wave read-back (ChatGPT C3.3)

After each wave, Hermes presents the exact transcript entries and their wave-level
hash; the owner confirms. The confirmation is recorded as a separate authority row.
Original entries are never silently rewritten — corrections are appended. A hash chain
proves tamper-evidence of committed entries, not speaker identity; the read-back rows
are what authenticate the record with the owner.

**Total expected owner labor: ~20 sentences + 1 fetch + 1 paste + 1 challenge answer +
the full §3.1 cutover sequence (per §8: phase-1 script run, GitHub deploy-key
registration, phase-2 inventory run, revocation fingerprint list + confirm run, ≈4–5
short interactions with verification checks) + 5 read-back confirmations + the recurring
wave-close export act (§8 row 4, rev-24: one runner export invocation + one commit/push
pair + digest statement in the council channel, per anchored wave close). No typing of
commands, no assembly, no transcription work inside the council/interview loop.**

## 7. Transcript

`workflows/m0-interview-transcript.md` — one row per question/answer, sha256-chained
(§6a), owner text verbatim, never edited; corrections appended as new rows, never
rewritten. Wave-level hashes for the read-back. This file is itself evidence in every
council pack, reconciled per §3.7 against the broker's record.

## 8. The human keyboard moments (complete list)

1. Wave 0: the broker cutover (§3.1), with own hands — the act that ends Hermes's host
   execution authority. Honestly counted, this is: read the setup + revoke scripts once;
   run phase 1 (provision + service start); register the broker deploy key on GitHub
   (web); run phase 2 `--confirm-cutover` once to read the fingerprint inventory, supply
   the revocation fingerprint list + declared recovery key, then re-run with
   `M0_CUTOVER_CONFIRMED=yes` to execute selective revocation and read
   `cutover-verification.txt`. That is 3 script invocations + 1 web interaction + 1
   fingerprint-list supply — one reading, ~4–5 short interactions total, not the "one
   run" rev-3 understated (ChatGPT re-pin-2 repair 4; re-pin-3 repair 3 §6 consistency). Rev-19 honest-labor addendum (round-07 Wave 0 observed): real Wave 0 additionally carried two owner web acts this row never assigned — creating the (private, empty) evidence repository on github.com, and the github.com credential disposition ruled at `DP-W0-pre-cutover-halt`; the "3 + 1 + 1" inventory above stands — disclosed EXTRAS, not renumbers.
2. Wave 2: fetch the archive once (`curl` the pinned-branch archive to `~/he-build/`
   — no git clone; build box has no repo access) + open the fresh session + paste the
   prepared trigger + answer the follow-up challenge (§4).
3. Authority sentences + per-wave read-back confirmations (spoken/typed as chat
   messages, executed by Hermes as transcript rows).
4. **Wave-close export act (rev-24; recurring — ChatGPT re-pin-23 P1-2 forces honest
   counting; A2 adopted so the mechanical work is the RUNNER's, the remaining owner acts
   are the delivery pair).** At each anchored-class wave close the owner performs exactly
   two mechanical acts on host access: (i) one broker-permitted runner invocation —
   **the canonical export command (rev-25 per owner ruling (a): this documents the
   flag interface the pinned runner actually parses — there is NO `export-wave`
   positional subcommand; rev-24's
   `export-wave --wave-id … --commit-from … --commit-head … --out …` never
   existed and following it literally produced an argparse failure)**:
   `sudo -u m0broker /usr/bin/python3 /opt/m0-broker/runner.py --repo /opt/m0-broker/evidence --branch m0-evidence --state-dir /opt/m0-broker/state --export-wave CHECKPOINT_SHA HEAD_SHA --export-out /opt/m0-exports/WAVE_ID`
   — one copyable command: CHECKPOINT/HEAD are the council-accepted interval SHAs;
   the three location flags are the broker's standing clone/branch/state paths (run
   `--verify` first to see the resolved configuration health report). **`--branch` is
   ADVISORY for export mode (rev-26 owner ruling Q6(b)): it does NOT affect
   `--export-wave` — the export anchors on the explicit checkpoint/HEAD SHAs, and a
   runner-side branch check would add a second canonicalization surface with no new
   protection, the council's 5(e) cross-check already covering the branch.**
   `--export-out`
   is REQUIRED and must
   sit OUTSIDE both stores (§3.6(d') 5(a) containment) and must not already contain
   a prior export (no-clobber, rev-25); the run prints the export's SHA-256/count/span
   and writes `wave-export-CHECKPOINT12-HEAD12.tar.xz` (members: `export-index.json`
   + record files) + sidecar `wave-manifest-CHECKPOINT12-HEAD12.json` (the runner never
   pushes, never touches a key), and (ii) one commit+push of the export bundle + manifest to the protected
   `evidence-m0-exports` branch (§3.6(d') step 5(b)) plus stating the digest/count/span
   in the council channel AS AN OWNER-AUTHORED MESSAGE, never as a transcript row in a
   PAT-writable repo (§3.6(d') step 5(e), rev-25 clarification —
   Claude/ChatGPT re-pin-23/24). Pre-cutover this act is unavailable-by-construction (§3.6(d') step
   5(e)); classification then follows the §3.5 four-way rule. This is a named, bounded
   recurring duty, not judgment-only labor, and the purpose paragraph's "~20 sentences,
   nothing typed into a shell" claim applies to the council/interview loop, NOT to this
   act or to the §3.1 cutover sequence — both have their own counted inventories here.

Everything else — every `make`, every drill, every hash — runs through the broker (§3).

## 9. What this protocol does NOT do

- Does not make R-4/R-5/R-7 papers executable; they close on first live execution with
  T-11-class evidence, produced under this protocol in Wave 3.
- Does not re-admit the round-05 council ops-walk as §9 ops sign-off (unregistered
  hybrid stays closed).
- Does not weaken §9, D-15/D-16, or any HARD STOP. The owner's authority sentences
  remain the only source of authorization.
- Does not establish runtime behavior until waves actually run; council ACCEPT of this
  protocol authorizes Wave 0 to begin, nothing more.
