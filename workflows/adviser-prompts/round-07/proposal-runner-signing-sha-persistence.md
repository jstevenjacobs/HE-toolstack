# M0 runner script-change proposal — evidence-commit anchoring + signed records (rev-21 companion, separately ruled)

Status: **PROPOSAL ONLY. Not applied. Not reviewed. No code in the current tree
reflects any of this.** Owner ruling (e) (2026-12-03): protocol-only rev-21 now;
this change is submitted to the council as a SEPARATE, explicitly-ruled proposal.
Until the council returns 2/2 ACCEPT on a branch containing it, the frozen scripts
at `132c92a63ebd45236debc603941f849bf48790d2` remain the implementation of record.

## Why (council findings this would close)
- ChatGPT re-pin-20 P1-1: the runner's publication path never persists the pushed
  evidence commit SHA anywhere the council can reconcile against — the §3.6(d')
  protocol procedure (rev-21) must currently derive commit→record mapping from the
  commits' own diffs because the journal carries no SHA.
- Claude re-pin-20: commit author metadata is plain text any write-capable
  credential can set; the runner signs nothing, so §3.7's rejection of embedded
  signatures (sound when the container held no write path) no longer holds under
  owner ruling (d).

## Cited current behavior (verified in the pinned tree, `scripts/m0-broker-runner.py`)
- L36 `LEDGER_FILE = .../journal.jsonl`; L44 `STATE_FILE = .../state.json`.
- `_record()` (L549-557): each decision record = `json.dumps(...)+"\n"` appended to
  journal.jsonl — SHA-256 digest computed per record, but no commit SHA field.
- `_pub_stage` (L1138-1157): stages `records/<id>.json` + `refusals/<id>.json`.
- `_publish_wave` (L1284-1316): stages all unpublished records; commits
  `broker(<branch>): <n> records <ts>`; `git push origin <branch>`; on push success
  marks records `published` in state.json. **The pushed SHA is never journaled.**
  On push failure a `publication-failed` journal row is appended.

## Proposed change (exactly two additions; no other behavior touched)
1. **SHA persistence.** After a successful `git push`, run
   `git -C <evidence-repo> rev-parse HEAD` and append a journal row
   `{"type":"publication","wave":…,"commit_sha":…,"records":[ids],"ts":…}`
   to `journal.jsonl` (same `_append`-with-fsync path as `publication-failed`,
   L1311 pattern). The journal is host-side (§3.3), outside both repos.
2. **Owner-side key verification, not container signing.** The container holds NO
   signing key (§3.3 threat bound). Verification therefore uses the council-side
   `ssh-keygen -Y verify` pattern already in §3.6(e): at wave close the broker
   emits a wave-close digest over (journal-tail row for that wave's publication +
   record-set digest + evidence HEAD SHA), signed by the HOST-held key already used
   for plan signatures; the council verifies against the owner-pinned key. This is
   the same trust path as signed plans — no new credential class in the container.

## Cost & risk (honest)
- Script change reopens byte-identity: every carrier of the "runner byte-identical
  to 132c92a6" carry-forward (Grok's §3.8 architecture carry, ChatGPT's blob-SHA
  table, Claude's runner-scope ACCEPT) must be re-earned against the new blob.
- Test suite must gain regression coverage (publication row written on success,
  absent on push failure, fsync durability parity with P0-6/7/8/12 expectations);
  gates updated to pin the new blob.
- Scope discipline: if approved, the diff is confined to `_publish_wave` + one
  journal-row schema + tests/gates; the decision engine, gates logic, and revoke
  scripts are untouched.

## What this does NOT fix
- It cannot make the PAT unable to forge commits — provenance detection stays with
  §3.6(d') + §3.5 external anchor (rev-21 protocol text). It upgrades the journal
  from "record content" to "record content + the SHA under which it shipped", which
  is what the (d') per-commit reconciliation needs to be checkable without
  diff-reconstruction.

Anchors: all line numbers cited are at 132c92a6 (== current HEAD for this file,
byte-identical through rev-21).
