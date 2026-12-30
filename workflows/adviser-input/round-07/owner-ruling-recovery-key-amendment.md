# Owner ruling amendment (2026-12-07) — recovery key: PROCEED WITH THE EXISTING KEY (supersedes R3)

Verbatim owner utterance:

> "I am changing my ruling on the ssh key. Proceed witht e ssh key you already have."

Meaning as executed: no fresh recovery keypair is generated; R3's resolution (a)
is WITHDRAWN. The phase-2 recovery declaration uses the key already present:

    M0_RECOVERY=keep:SHA256:GF/jEWEyF1j62YTc8rRJp3WoDdeKfQRY/rqOt8m5lVc

## Mechanically re-verified immediately before this row was written
- Host `~/.ssh/authorized_keys` = exactly ONE line:
  `SHA256:GF/jEWEyF1j62YTc8rRJp3WoDdeKfQRY/rqOt8m5lVc steven@JSJ-Office (ED25519)`.
- The container-side secret key derives exactly that fingerprint
  (`ssh-keygen -yf` -> `ssh-keygen -lf` match). Owner interactive identity and
  container agent identity are the SAME principal — as recorded in the original
  R3 row's rationale.

## Protocol fit (nothing bypassed)
`keep:<SHA256:fpr>` is one of the two strict forms §3.1 mandates (protocol lines
134-138 at the review pin); `m0-broker-revoke-keys.sh` accepts exactly this
grammar and its inventory-wide verification re-probes the retained key and
REQUIRES `EXPECTED=PRESENT OBSERVED=PRESENT OK`. The ruling exercises the declared
grammar, not an exception to it.

## Disclosed consequences — accepted by owner, recorded
1. The agent's host-SSH path deliberately SURVIVES the cutover: the interview will
   not sever the container's shell access to the host. The sole safeguard for that
   door is the container's own file custody (secret key mode 600 in-container).
2. The authorized_keys revocation set becomes EMPTY (the one line is the retained
   key). The host-SSH leg of the interview therefore proves RETENTION VERIFICATION
   (PRESENT-check), not a revocation count; revocation proofs for the other
   inventoried Hermes credentials (GitHub-side keys/tokens) are unaffected.
3. §3.6 credential re-attempt from the container: the retained fingerprint must
   SUCCEED; every other inventoried credential must FAIL. cutover-verification.txt
   records both classes mechanically.

## Supersession bookkeeping (append-only)
Original R3 stands as history in `owner-rulings-wave0-defaults.md`; this artifact
+ ledger row DP-W0-r3-amended-recovery-key are the superseding authority.
P0 list after amendment: **P0-a WITHDRAWN** (no key generation); P0-b evidence-repo
seed commit; P0-c create `evidence-m0-exports` ref (branch protection already
waived — see DP-W0-branch-protection-waiver); P0-d generate the broker deploy key
on the host (`~/m0-deploy-key`, passphrase-less, registered as repo deploy key
with write access).
