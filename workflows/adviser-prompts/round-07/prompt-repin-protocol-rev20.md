# Prompt: re-pin-20 — rev-20 credential-truth amendment (owner ruling (d)), Round 07 / M0

> Re-pin-20 (rev-20). You are reviewing the pinned artifact set below. **Do not trust this prompt's counts or line numbers — every anchor in the embedded claim table was generated mechanically from the pinned tree; spot-check any anchor you care about against the raw URLs.**
>
> **Code pin (rev-20): `7efe346d5d9c268c060324e410bbd4cb1a859da0`** — the single commit carrying the rev-20 protocol text AND the at-pin suite/gates artifacts. **Generator pin: `686e2310daa9c2a52366c504134648f604327b4f`; table pin: `ae194083c9662c2828715e7daac9fe562e73b404`** (plumbing that reads the code pin and therefore lands after it — re-pin-10 precedent, disclosed).
>
> **Voting-ACCEPT gate (unchanged):** Wave 0 cutover acts may not start until TWO voting ACCEPTs (ChatGPT + Grok) exist at this code pin.

## Why this cycle exists — rev-19 vote, disproven claim, owner ruling (d)

Rev-19 received 1/2: Grok ACCEPT at `82e13de52b0e`; ChatGPT ACCEPT-WITH-CHANGES with two blocking P1s (both archived verbatim at the pins below). **P1-1:** the container's GitHub credential could plausibly WRITE the evidence repo, so "the deploy key is the broker's only write path" could not support §3.6(d) anti-bypass before leg (g) runs. **P1-2:** §3.6(g) conflated read refusal with write refusal — the accepted read residual would fail a gate expecting 401/403.

Post-vote read-only API probes (ledger `DP-W0-post-pin-token-probe`, `DP-W0-perms-block-reprobe-stable`) **disproved rev-19's claim-table row "evidence-repo READ; no write"**: the token's owner-view permissions block reports push=true/admin=true on BOTH repos, and main-repo write is empirically demonstrated (this session's own plumbing pushes). ChatGPT's P1-1 was correct on the facts.

The owner then ruled (ledger `DP-W0-owner-ruling-readwrite`, verbatim): **"my directive is to proceed with the PAT you have with the current read-write scope.  The risk is very minimal"** — an owner-accepted residual. Rev-20 makes the protocol state the observed truth honestly; it does NOT weaken any gate: the anti-bypass property MOVES to §3.6(d) (independent council fetch + broker-journal reconciliation makes any non-broker provenance an anomaly regardless of capability). Append-only correction ledger row `DP-W0-rev20-correction` records the false rev-19 claim; the rev-19 text survives in the changelog as history (§6a).

## What rev-20 changed (protocol text only — 5 amendment sites + changelog/title; zero script changes)

- **B1 §3.2** — residual paragraph restated to the observed credential truth (read+write-class, owner-accepted; boundary is provenance, not confidentiality).
- **B2 §3.1** — revocation-scope re-point: fingerprint inventory enumerates SSH credentials only; the PAT is kept live by owner choice, outside the inventory.
- **B3 §3.6(g)** — rewritten into a probe-and-record table separating read probes (expected-allowed is recorded, never a failure) from write probes (none attempted in Wave 0; an OBSERVED non-broker write is a provenance anomaly reconciled via leg (d)); anonymous-401 proves nothing and never counts as denial.
- **B4 §3.7** — "push rights: none held" WITHDRAWN (disproven); replaced by the provenance-path statement above.
- **B5** — changelog `**rev-20.**` row + title rev-20; rev-19 row kept verbatim as history.

Pre-existing disclosed defects stand (stray whole-line `/usr/bin/bash` in the ledger — exactly one by exact-line scan; missing rev-18 changelog row). The rev-19-era working note claiming a SECOND stray line was a substring-grep artifact: the defect-disclosure row's prose legitimately names the string; the table's MECHANICAL FACT row records the exact-line counts at three SHAs.

## Grok — carry criterion

§3.8 is byte-identical to the slice that produced your standing ACCEPTs: slice hash `c91a5b83e83c4235` (sha256[:16], `**3.8 ` paragraph through the next `## ` heading), re-asserted in-generator at round-07 pin `132c92a63ebd` AND at the rev-20 code pin.

## Pinned URLs

| artifact | commit | URL |
|---|---|---|
| **rev-20 code pin (review these first)** | `7efe346d5d9c` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/7efe346d5d9c268c060324e410bbd4cb1a859da0/workflows/m0-interview-protocol.md` |
| protocol (rev-20) | `7efe346d5d9c` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/7efe346d5d9c268c060324e410bbd4cb1a859da0/workflows/m0-interview-protocol.md` |
| broker setup (byte-identical to 132c92a63ebd) | `7efe346d5d9c` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/7efe346d5d9c268c060324e410bbd4cb1a859da0/scripts/m0-broker-setup.sh` |
| broker runner (byte-identical to 132c92a63ebd) | `7efe346d5d9c` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/7efe346d5d9c268c060324e410bbd4cb1a859da0/scripts/m0-broker-runner.py` |
| revoke script (byte-identical to 132c92a63ebd) | `7efe346d5d9c` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/7efe346d5d9c268c060324e410bbd4cb1a859da0/scripts/m0-broker-revoke-keys.sh` |
| test suite (byte-identical to 132c92a63ebd) | `7efe346d5d9c` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/7efe346d5d9c268c060324e410bbd4cb1a859da0/scripts/qa/test_broker_p0.py` |
| gates file (byte-identical to 132c92a63ebd) | `7efe346d5d9c` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/7efe346d5d9c268c060324e410bbd4cb1a859da0/scripts/qa/gates_v13.py` |
| run log (107/0/0 exit 0; counts re-countable) | `7efe346d5d9c` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/7efe346d5d9c268c060324e410bbd4cb1a859da0/scripts/qa/run-artifacts/rev20_test_atpin.log` |
| run header (CODE-PIN + RUN-ENV + disclosures) | `7efe346d5d9c` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/7efe346d5d9c268c060324e410bbd4cb1a859da0/scripts/qa/run-artifacts/rev20_test_atpin.header` |
| gates run log (27/0) | `7efe346d5d9c` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/7efe346d5d9c268c060324e410bbd4cb1a859da0/scripts/qa/run-artifacts/rev20_gates_atpin.log` |
| ledger (halt/ruling/probe/correction rows; defect L69 visible) | `ae194083c966` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/ae194083c9662c2828715e7daac9fe562e73b404/workflows/ledger.md` |
| claim-table generator (rev-20) | `686e2310daa9` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/686e2310daa9c2a52366c504134648f604327b4f/scripts/qa/gen_claim_table_repin20.py` |
| **claim table (embedded verbatim below)** | `ae194083c966` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/ae194083c9662c2828715e7daac9fe562e73b404/workflows/adviser-prompts/round-07/claim-table-repin20.md` |
| **rev-19 council replies — Grok ACCEPT + ChatGPT ACCEPT-WITH-CHANGES (P1-1/P1-2 verbatim)** | `0946f2ceb00d` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/0946f2ceb00dbab04a40faded8f647166e4bee6d/workflows/adviser-input/round-07/reply-grok-protocol-repin19.md` |
| rev-19 ChatGPT reply | `0946f2ceb00d` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/0946f2ceb00dbab04a40faded8f647166e4bee6d/workflows/adviser-input/round-07/reply-chatgpt-protocol-repin19.md` |
| re-pin-19 dispatched prompt (continuity) | `e48b82ad4de0` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/e48b82ad4de02aba45267bce249a062df53a39cc/workflows/adviser-prompts/round-07/prompt-repin-protocol-rev19.md` |
| **Grok re-pin-18 ACCEPT (standing; §3.8 carry basis)** | `8b9d26f44583` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/8b9d26f4458339eb301da6057fca5ce2c94355f1/workflows/adviser-input/round-07/reply-grok-protocol-repin18.md` |
| **ChatGPT re-pin-18 ACCEPT (standing)** | `8b9d26f44583` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/8b9d26f4458339eb301da6057fca5ce2c94355f1/workflows/adviser-input/round-07/reply-chatgpt-protocol-repin18.md` |
| re-pin-18 dispatched prompt (continuity) | `8dcba2e79f80` | `https://raw.githubusercontent.com/jstevenjacobs/HE-toolstack/8dcba2e79f80620fb2a7a03f42c32ea10356be95/workflows/adviser-prompts/round-07/prompt-repin-protocol-rev18.md` |

Every raw URL above was curl-verified HTTP 200 AND byte-equal to `git show <sha>:<path>` from this repo before dispatch.

## Author-process disclosures (this cycle)

1. **No amend chain.** Code pin `7efe346d5d9c268c060324e410bbd4cb1a859da0` is a single commit; nothing amended. Generator lands in `686e231`, table in `ae19408` — plumbing only; the generator's own diff-filter aborts on any non-allowlisted change between round-07 pin and code pin.
2. **Ruling (d) = no script changes.** The generator asserts per-file byte-identity (sha256[:16]) of runner, setup, revoke, tests, gates between round-07 pin `132c92a63ebd` and the code pin; a violation aborts the table before output.
3. **Suite provenance.** Suite + gates ran in the working tree whose committed bytes ARE the code pin (immediately committed after the run, `git status` clean); counts re-derived in-generator from the committed logs, never typed from memory.
4. **Generator is mechanical and fail-loud.** Every path:line anchor extracted via `git show <pin>:file` against substring/exact-line needles; absent or non-unique needle aborts with NO output. Byte-reproducible: two consecutive runs at the same pin diff empty.
5. **The disproven rev-19 claim is CORRECTED append-only (§6a).** Ledger row `DP-W0-rev20-correction`; rev-19 changelog text untouched as history.
6. **Q12 (standing):** branch pushed with PAT `PD-toolstack-1…`; repo currently private. Rev-20 exists precisely because that fact was established, not assumed.

## What acceptance of THIS pin binds

A 2/2 council ACCEPT (ChatGPT + Grok, separate verdicts per §2a) at code pin `7efe346d5d9c268c060324e410bbd4cb1a859da0` makes rev-20 the operative protocol for Wave 0 cutover. Owner obligations otherwise UNCHANGED in substance: script-read statement (§3.1), phase-1 walk, §3.6 seven-leg gate post-cutover with leg (g) = the read/write probe table. **Nothing in this cycle is destructive; no cutover act has occurred.**

## Verdict shape

Reply: ACCEPT or ACCEPT-WITH-CHANGES/REJECT with numbered findings mapped to pinned URLs. Owner signature shape for binding unchanged.

## Claim table (verbatim output of the pinned generator at `7efe346d5d9c`; 16 content rows; embedded byte-for-byte)

| claim | anchor (mechanically extracted) |
|---|---|
| (header/meta) | This table is the verbatim output of `python3 scripts/qa/gen_claim_table_repin20.py 7efe346d5d9c268c060324e410bbd4cb1a859da0` (committed in the LEDGER commit AFTER the code pin — a pin-reading generator cannot predate its own pin; disclosed per re-pin-10 precedent). Code pin = 7efe346d5d9c268c060324e410bbd4cb1a859da0 (full 40): the commit carrying the rev-20 protocol text AND the at-pin run artifacts in ONE commit; review pin = this generator/table commit (plumbing only, filtered above). Suite and gates rows are re-counted from the committed artifacts AT the code pin; run environment is recorded in scripts/qa/run-artifacts/rev20_test_atpin.header (CODE-PIN field per ChatGPT re-pin-10 P1). No summarised paraphrase: every row below is mechanically extracted or in-generator asserted. |
| rev-20 scope = OWNER RULING (d) (recorded ledger row DP-W0-owner-ruling-readwrite): protocol TEXT ONLY; every script byte-identical to the round-07 accepted pin 132c92a63ebd | sha256[:16] at 7efe346d5d9c == at 132c92a63ebd (equality asserted in-generator) for runner 36371af4fdf65062, setup bd2854dd735c9f04, revoke cd3d625a5bfdc186, tests ee22393de507ee21, gates 217d8afaf6d946ed; `git diff --name-only 132c92a63ebd 7efe346d5d9c` filtered to protocol + rev20 artifacts + plumbing — anything else aborts in-generator; ruling row L78 |
| §3.8 byte-identical to the accepted slice c91a5b83e83c4235 (Grok carry-forward for the standing ACCEPT) | slice-delimited byte diff (`**3.8 ` paragraph -> next `## ` heading, sha256[:16]; same method as gen_claim_table_repin10) at round-07 pin 132c92a63ebd == at rev-20 code pin 7efe346d5d9c == c91a5b83e83c4235 (equality asserted inside the generator; a mismatch aborts before any output) |
| CORRECTION (append-only, §6a) — the rev-19 claim table asserted the container PAT held evidence-repo READ with 'no write'; the post-vote API probe DISPROVED that: permissions `push=true admin=true` on BOTH the evidence repo and the main repo, and main-repo WRITE is empirically demonstrated (every session push). Rev-20 protocol text was rewritten to match the observed fact; the rev-19 wording was affirmatively FALSE, not merely unverified | workflows/ledger.md: probe rows L76, L77; a matching append-only CORRECTION ledger row is committed in THIS table's generator commit (post-pin by necessity — a pin-reading generator cannot anchor to a row that does not yet exist at its own pin; re-pin-10 precedent, disclosed in the header row); the FALSE rev-19 wording remains visible in the changelog row (history preserved): L23 |
| amendment B1 — §3.2 residual-risk paragraph restated to the OBSERVED credential truth: the container's GitHub PAT holds read+write+admin at the repo-API permission block on the evidence repo (and main repo); owner ruling (d) accepts this residual ('proceed with the PAT you have with the current read-write scope. The risk is very minimal'); the honest boundary is PROVENANCE (broker-commit attribution via §3.6 gate + §5 zero-destructive discipline), NOT confidentiality of the evidence repo | workflows/m0-interview-protocol.md:L156; ruling quoted in-ledger verbatim L78 |
| amendment B2 — §3.1 revocation-scope clause re-pointed: the phase-2 fingerprint inventory enumerates SSH credentials ONLY; the GitHub PAT is NOT in the revocation inventory (ruling (d) keeps it live by owner choice); revocation remains an owner act outside the inventory | workflows/m0-interview-protocol.md:L148 |
| amendment B3 — §3.6(g) rewritten per ChatGPT re-pin-19 P1-1/P1-2 into a PROBE-AND-RECORD table that separates READ probes (expected-outcome only, no 401 required — retained read is the accepted residual per ruling (d)) from WRITE probes (expected OUTCOME = refused; ANY SUCCESSFUL WRITE = gate leg (g) FAILED and is disclosed as a material post-cutover change); anonymous-401 is explicitly NOT claimed | workflows/m0-interview-protocol.md: read-probe class L450; write-probe class L452; record format (P2-2) L446; all-seven gate sentence L426 |
| amendment B4 — §3.7 push-rights wording replaced: rev-19's 'push rights: none held' is WITHDRAWN (disproven); the new wording states the broker contract as CONVENTION + §3.6(g) WRITE-PROBE verification + §5 zero-destructive posture + owner ruling (d) acceptance of the residual — not a capability the container does not hold | workflows/m0-interview-protocol.md:L461; withdrawn rev-19 phrase survives ONLY in the changelog row (`none held` count at the code pin: 1, the changelog/history rows) |
| amendment B5 — changelog rev-20 row + title rev-20; rev-19 row kept verbatim as history (§6a: transcripts never silently rewritten); rev-18 row NEVER existed (disclosed defect 2) | workflows/m0-interview-protocol.md: title `# M0 Interview Protocol (Round-07) — rev-20`; changelog row L24; `**rev-18.` changelog-row count at the code pin: 0 (never nonzero at any commit touching the protocol) |
| DISCLOSED DEFECT 1 (pre-existing, NOT fixed): stray bare line `/usr/bin/bash` inside the ledger table (present since 8b9d26f) | workflows/ledger.md:L69 at the code pin (exact whole-line match; disclosure rows merely MENTION the string); count of exact lines `^/usr/bin/bash$` = 1 at 8b9d26f, 1 at 9af9325, 1 at the code pin; left in place — append-only transcript discipline, §6a |
| MECHANICAL FACT (in-generator, exact-line scans): the ledger holds exactly ONE whole-line stray `/usr/bin/bash` at the code pin; a substring grep additionally matches the defect-disclosure row's prose that legitimately NAMES the string — the whole-line count is authoritative and stable across the cited SHAs | workflows/ledger.md: exact whole-line count `^/usr/bin/bash$` = 1 at the code pin, 1 at 9af9325, 1 at 8b9d26f (three in-generator exact-line scans) |
| DISCLOSED DEFECT 2 (pre-existing, NOT fixed): the rev-18 cycle recorded its LEDGER row but never its PROTOCOL changelog row | workflows/m0-interview-protocol.md: `**rev-18.` count = 0 at round-07 pin 132c92a63ebd AND at every commit touching the protocol (in-generator probe); rev-15/16/17/19/20 rows present; disclosure row L73 |
| suite result (counts re-counted from the committed artifact AT the pin; run in the working tree whose committed bytes ARE the pin; NOT hard-coded here) | `scripts/qa/run-artifacts/rev20_test_atpin.log` at 7efe346d5d9c -> 107 PASS / 0 FAIL / 0 SKIP, exit 0; summary `FAILS: none | SKIPS: none`; header scripts/qa/run-artifacts/rev20_test_atpin.header (RUN-ENV python 3.13.5, uid 10000 non-root; RUN-MODE states the working-tree-run provenance honestly; CARRY row names every script byte-identical to 132c92a63ebd; outcome-line re-count asserted in-generator) |
| gates result (re-counted from the committed artifact AT the pin) | `scripts/qa/run-artifacts/rev20_gates_atpin.log` at 7efe346d5d9c -> `TOTAL: 27 FAILS: 0` (exit 0); gate file byte-unchanged since 132c92a63ebd (row above) |
| environment disclosure (PAT on record, credential redacted): the session ALREADY pushes the main repo with this PAT — the write capability is not hypothetical | scripts/qa/run-artifacts/rev20_test_atpin.header:L66; main-repo probe row L77 |
| what acceptance of THIS pin binds | a 2/2 council ACCEPT (ChatGPT + Grok, separate verdicts per §2a) of code pin 7efe346d5d9c268c060324e410bbd4cb1a859da0 makes rev-20 the operative protocol for Wave 0 cutover; the pending owner obligations (script-read statement; phase-1 walk; §3.6 seven-leg gate post-cutover, leg (g) = the read/write probe table) are otherwise UNCHANGED in substance; NOTHING in this cycle is destructive and no cutover act has occurred |
