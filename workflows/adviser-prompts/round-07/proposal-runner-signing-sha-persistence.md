# PROPOSAL v3 — broker publication-SHA persistence, journal export, wave-close signing (v2 re-anchoring accepted by Claude re-pin-22; v3 = Claude's two content fixes A4-commit-attribution + A3-rotation, adopted verbatim)

Status: **PARTIALLY ADOPTED (rev-24), PARTIALLY PROPOSAL ONLY.** Per owner ruling of
2026-12-04 (ledger `DP-W0-rev24-owner-rulings`, closing ChatGPT re-pin-23 P1-2), **A2
(journal export) IS ADOPTED and IMPLEMENTED at rev-24**: the runner gains the read-mostly
`export-wave` subcommand (durable-state export, manifest + SHA-256/count/span, NO push,
NO key access) and the test suite gains P0-45; `scripts/m0-broker-runner.py` and
`scripts/qa/test_broker_p0.py` are consequently CHANGED BY RULING and are NO LONGER
byte-identical to `132c92a6` at the rev-24 pin (§3.5 change allow-list). The remaining
items — A1 (publication-SHA persistence), A3 (wave-close signing + key-registry
rotation/revocation), A4 (publication-SHA attribution) — remain **PROPOSAL ONLY, not
applied**: `scripts/m0-broker-setup.sh`, `scripts/m0-broker-revoke-keys.sh` and
`scripts/qa/gates_v13.py` stay byte-identical to `132c92a6`, the runner performs NO
signing and NO export-side publication, and any future adoption of A1/A3/A4 requires its
own council ruling, a NEW code pin, and a fresh 2/2 vote before any cutover act.

## What happened to v1
v1 was **REJECTED as drafted by Claude (advisor) at re-pin-21, and the rejection was
correct in full.** v1's anchors were drafted from memory, not from the pinned file: its
cited constants (`LEDGER_FILE` L36, `STATE_FILE` L44), its cited functions (`_record()`
L549–557, `_pub_stage` L1138–1157, `_publish_wave` L1284–1316), and its claims about
existing behavior (per-record SHA-256 digest rows; a `publication-failed` journal row on
push failure) do not exist in `scripts/m0-broker-runner.py`. There is no
`journal.jsonl` anywhere in the runner. v1's footer claimed the anchors were verified at
`132c92a6`; the claim did not hold. v1 is withdrawn without argument. v2's anchors below
are mechanically extracted from the runner AT this pin (`grep -n` on
`git show <pin>:scripts/m0-broker-runner.py`), and the runner is byte-identical to
`132c92a6` and to the rev-21 pin, so they hold at all three.

## Premise Claude agreed with
The runner never persists the pushed evidence commit SHA, and the runner signs nothing.
Both remain true and are what this proposal addresses.

## Anchors (mechanical, `scripts/m0-broker-runner.py` at this pin)
- L85–86: `RECORD_DIR = "workflows/m0-evidence/records"` / `REFUSAL_DIR =
  "workflows/m0-evidence/refusals"`. Durable state is per-request JSON files under the
  M0 root (`state/`, `records/`, `refusals/`, `usage/` — L196 comment). **No
  `journal.jsonl` exists and none is proposed.** "Journal" below = this per-request
  durable store, exported on demand.
- L237 `class Ledger`; L281 `def pending(self)` — ledger keys whose disposition is
  recorded locally but NOT yet confirmed pushed.
- L220 `def durable_write(path, obj)` — the durability primitive all record writes use.
- L602 `def run_pass(a, allowed_signers, L) -> int` — publication is **inline in
  run_pass**, not a separate function (v1 named functions that do not exist).
- L1259 publish-section comment; L1270 `pend = L.pending()`; L1307 commit
  `-m f"broker({a.branch}): {len(pend)} records {now()}"`; L1308
  `git_checked(a.repo, "push", "origin", a.branch)`. The pushed commit's SHA is
  **never captured** — not at L1308, not at L1325.
- L1309–1311: push-failure path logs `evidence publication FAILED (state kept, will
  retry)` and returns 3. **No journal row is written** (v1 claimed the opposite).
- L1312–1316: on push success each pending rid's state file gains
  `"status": "published"` — per-request status only, still no SHA; L1324 logs
  `published <n> dispositions (durable, confirmed push)`.
- L308 `verify_plan` + L341: plan signatures verify via `ssh-keygen -Y verify -f
  allowed_signers -I <principal>`. The broker holds **no signing key today**; the
  owner's key in `allowed_signers` is the only signature root (v1's "HOST-held key
  already used for plan signatures" misdescribed who holds what).

## The gap this closes
1. §3.6(d′) step 3 must reconcile every interval commit against broker journal
   content; today the mapping can only be reconstructed from commit diffs, because the
   store cannot tie a record set to a branch commit.
2. §3.6(d′) step 5 (rev-22 executable spec) requires a broker-side export with
   digest/count/span — the runner has no export path.
3. The §3.5 anchor is an owner manual act; a machine-checkable broker-side statement
   about the same wave close would let the council cross-check the two.

## Proposed change — complete list (v1's "exactly two additions" understated the
## change; this is the true list)
**A1. Publication-SHA capture.** After the L1308 push succeeds:
`git -C <repo> rev-parse HEAD`, then `durable_write` a publication record
`publications/<ts>-<sha12>.json` = {pushed_sha, parent_sha, branch, record_ids, ts}
BEFORE pending is cleared (ordering rationale: A4 crash window). Log line extended to
include the SHA.
**A2. Wave export.** `--export-wave <checkpoint> <head>`: walks the durable store, emits
the export file §3.6(d′) step 5(a) requires (every record/refusal JSON touched in the
interval + wave manifest) outside both repos, plus {sha256, record_count, span}.
**A3. Wave-close signing (new trust anchor, custody specified; rotation/revocation per
Claude re-pin-22).** If adopted, the broker host key IS a signature root, so adoption text
must define its lifecycle: rotation = owner-generated replacement key, old+new pubkeys
recorded in a council-visible key-registry row (path + both pubkeys + effective date +
reason) committed to the evidence branch BEFORE any wave signs with the new key, the
superseded pubkey recorded REVOKED with its epoch end; signatures verify against the pubkey
PINNED for the signing wave's era — a council member re-verifying any historical wave can
always resolve which key was valid then. Compromise response: owner revokes via the registry
row, post-revocation-era sigs are untrusted, waves before the compromise epoch stand on
their §3.5 external anchors, and the wave-close where revocation lands is dispositioned
under §3.6(d') like any anomaly. Revocation stays cheap because the council pins the
registry, not a bare key.
`--sign-wave-close` builds `wavelock.json` = {wave, evidence_HEAD, retention_pack_digest,
export_digest, ts} and signs it `ssh-keygen -Y sign` with a **new broker-side key**.
Custody (v1 omitted all of this): private key generated on the broker host at cutover
(§3.1 phase-2 gains one keygen), never leaves the host, Hermes holds nothing; the PUBLIC
key is pinned by the owner into `~/.ssh/m0-allowed-signers` (same file/pattern the
runner already verifies plans against) AND published in the retention pack so the
council verifies without asking the agent for anything. Scope honesty: this signature
proves what the **broker** asserted at wave close — not what the owner did. The owner's
§3.5 external anchor stays required; rev-22's *anchored wave* needs BOTH.
**A4. Crash-window recovery (ChatGPT re-pin-21 P2-1).** If the host dies after the L1308
push but before the A1 write: the evidence is on the branch, the local publication
record is absent, and because pending is cleared only after A1 (A1's ordering), a naive
retry would re-push and create an orphan commit. Defined recovery, executed at the start
of the next pass: for each pending rid, compare local record bytes against the remote
branch (`git fetch` + blob compare); every rid already on the branch byte-equal ⇒ write
the publication record with `"recovered": true` + the SHA of the commit that CONTAINS the
record blob — located mechanically (`git log -1 --format=%H origin/<branch> --
records/<id>.json` on the fetched branch), NOT the branch-head SHA observed by the fetch,
which may be a later, unrelated commit (Claude re-pin-22: the fetch head is the wrong
publication SHA for any record shipped in an earlier commit) ⇒ clear pending. Never
re-dispatch, never re-push. Loud log line. A rid whose blob is present remotely with
BYTE-DIFFERENT content is an INTEGRITY CONFLICT: halt the pass rc 1, record the conflict,
never treat it as unpublishable-and-just-republish (overwriting or double-shipping
conflicting records is the worst recovery outcome — ChatGPT + Claude re-pin-22). Only rids
whose blob is ABSENT from the remote fall through to the normal publish path.
**A5. Regression tests (additions to `scripts/qa/test_broker_p0.py`).** (i) push success
⇒ publication record exists with correct SHA; (ii) simulated crash between L1308 and A1
⇒ next pass recovers, no orphan commit, remote bytes matched; (iii) export
digest/count/span exact on a synthetic wave; (iv) wave-close signature verifies against
the pinned public key, fails on tamper; (v) partial-remote visibility recovery (some
rids on branch, some not); (vi) push-failure path still writes no publication record.
**A6. Setup touch.** §3.1 phase-2 keygen for the A3 key + pubkey pinning instructions
(one-time owner web act added to §8's count if adopted). Protocol text itself needs no
change beyond what rev-22 already contains (A1–A5 are the implementation of
already-written protocol obligations).

## Cost & risk (honest)
- Adoption reopens byte-identity for runner + tests (+ setup script under A3/A6): every
  carry-forward that names `132c92a6` for those files must be re-earned at a new pin
  with fresh suite + gates + 2/2.
- A3 introduces a second signature root; councils must pin two keys (owner + broker).
  Subsetting (below) is available if a member wants A3 decided separately.
- New code paths (export, recovery, signing) are themselves attack surface; A5 exists
  for that reason and each path is test-first.

## What this does NOT fix
- It cannot make the PAT unable to forge commits. Provenance detection stays with
  §3.6(d′) + the §3.5 owner anchor. A1 upgrades the journal from "record content" to
  "record content + the SHA under which it shipped"; A2/A3 make the council's
  verification steps mechanical instead of reconstructive. None of it removes the
  owner-accepted residual — rev-21/rev-22 disclose it honestly and this proposal only
  sharpens detection of its exploitation.

## Decision asked (separate ruling AFTER the rev-22 protocol vote)
Accept A1–A6 as specified → implementation rev + new code pin + fresh 2/2 before it
binds; or reject; or accept a subset (A1+A2+A4+A5+A6 without A3 defers the broker-key
trust question to its own ruling). R-4/R-5/R-7 exception records and the DESIGN-REVIEW
§10 HARD STOP are untouched by this proposal.

Anchors: every line above was extracted by `grep -n` against
`git show <this-pin>:scripts/m0-broker-runner.py` at creation of this document, then
re-verified against the pin recorded in the dispatch prompt. No anchor in this document
is quoted from memory.
