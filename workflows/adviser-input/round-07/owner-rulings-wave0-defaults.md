<!-- Owner ruling record: verbatim owner utterance 2026-12-06: "all defaults". R1-R7 adopted as the recommended defaults in the Wave-0 preparation report of the same date. Council loop re-engaged by owner the same day. -->

# Wave-0 owner rulings — FINAL (owner: "all defaults", 2026-12-06; council loop paused per owner)

Basis: protocol rev-26 @ `9edc2342`, ledger @ `a3506bf5`, scripts re-read from pinned
blobs (`m0-broker-setup.sh 07527836`, `m0-broker-revoke-keys.sh 23bc8314`,
`m0-broker-runner.py 2455b8bc` — byte-identical `a3506bf5` ↔ `9edc2342`).
Owner adopted every recommended default verbatim on 2026-12-06 ("all defaults").
This file is the ruling record; it becomes the committed `owner-rulings-wave0` artifact
at wave start (commit only when the owner releases — nothing committed yet).

| # | Decision | RULED (default) | Grounding (mechanically verified) |
|---|---|---|---|
| R1 | D-07 WAL location | WAL inside the evidence checkout, `/opt/m0-broker/evidence/wal`, broker-local; deleted + re-initialized at every cutover per §2b P1-2; retention never counts it | ADR-D-07; protocol §2b; `evidence` = local clone of EVIDENCE_REMOTE (setup final-instructions step 3) |
| R2 | D-11 host identity | Keep current WSL sshd host key `SHA256:GF/jEWEyF1j62YTc8rRJp3WoDdeKfQRY/rqOt8m5lVc` | Verified live on host; no client pins it |
| R3 | D-17 recovery | Resolution (a): owner generates a FRESH recovery keypair on the host (passphrase, offline copy), adds its fingerprint to `authorized_keys` BEFORE phase 1, then `M0_RECOVERY=keep:<new-fpr>` | Owner key == the ONLY authorized_keys line == the container agent identity file — revoking it would strand owner recovery (verified this session) |
| R4 | D-18 backups | Per-journey pre-change backups to `/opt/m0-broker/backups/` + evidence-repo mirror + revoke script's native `/var/backups/m0-sshd/`; off-host copy = the evidence push | §3.1 rev-4 rule; revoke script verified to write `/var/backups/m0-sshd/` |
| R5 | OQ-9 export path | Option B: exports + evidence commits → evidence repo only; `main` changes only via Hermes-curated wave packs | §3.7 Option B; §3.5/§3.6(d')5(b) `evidence-m0-exports` branch carries wave exports |
| R6 | Evidence remote | `git@github.com:jstevenjacobs/HE-toolstack-evidence.git` — **this is the repository the Wave-0 dispatch names**; stored remote must equal the dispatch name (§3.1 rev-24 P1-4 gate, protocol-level, mechanical) | Repo exists, PRIVATE, EMPTY (`size=0`, no branches yet) — needs one seed commit on `main` before broker clone; live-checked via gh api this session |
| R7 | D-06 retention | 180 days; ≥180 daily entries in `retention/summaries.jsonl`; `summary.json` per §3.2; signed per D-26 | ADR-D-06 ACCEPTED 2026-11-25; rev-11 C2 gates |

## Corrections to the DRAFT, applied at finalization (disclosed)

1. **Withdrawn — "visibility check unsatisfiable" conflict.** The rev-26 dispatch text
   says the §3.1 browser act RECORDS the observed fact: "200 or 403 are both acceptable
   facts." A private evidence repo passes; no waiver needed. The DRAFT's conflict #2 is
   void.
2. **R6 tension recorded, not hidden.** rev-24's narrative cites Q12 as declaring
   `HE-toolstack` canonical while the setup default is `HE-toolstack-evidence`. The
   operative §3.1 gate is dispatch-relative: stored remote == repo named in the wave
   dispatch. Owner ruling R6 names `HE-toolstack-evidence`; the Wave-0 dispatch must
   state the identical canonical string so the mechanical gate passes. (Setup script
   stays byte-identical; nothing needs an `EVIDENCE_REMOTE` override once the dispatch
   names the script's default repo.)
3. **Provisioning gap found (owner-acknowledged, no ruling needed):** setup provisions
   neither `m0-allowed-signers` nor an `owner_principal` config value; the runner keeps
   plans PENDING without them (`verify_plan` → UNVERIFIABLE; `--verify` reports
   "owner_principal not configured"). The runbook adds an explicit step: owner writes
   `~m0broker/.ssh/m0-allowed-signers` (owner key line) and records `owner_principal`
   (and `allowed_signers` path) in the runner config before any plan can authorize.
   No committed script signs plans (`open.json.sig`) — I prepare plan+signature with the
   owner key at wave start; protocol should pin the exact `-Y sign` command in rev-27.

## What the ruling does NOT unlock
Wave 0 EXECUTION still waits on the council 2/2 gate at pin `36f5b47d…` — owner
re-engages the council when they choose. All execution-blocking environment questions
are now closed.
