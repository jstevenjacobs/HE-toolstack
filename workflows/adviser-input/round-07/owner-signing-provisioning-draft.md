# Owner signing provisioning — RULED artifact (owner review 2026-12-07)

Status: FULLY RULED — all three owner choices decided (see Owner choices). A+B are
scheduled as manual act 1b (post phase 1); C is per-plan. Nothing provisioned yet.
Derived 2026-12-07 from the pinned consumers only; every claim below
was re-run against `9edc2342` bytes. Closes the drafting half of
DP-W0-allowed-signers-gap and DP-W0-signing-gap. Nothing here is provisioned until
the owner executes it (owner-hand, post phase 1 — `m0broker` home must exist).

## Verified consumption contract (pinned facts)

- Runner (`scripts/m0-broker-runner.py` @ 9edc2342):
  - line 590-598: config = `~/.m0-broker.json` of the broker user (JSON; on bad JSON returns `{}` — so provisioning must be valid JSON).
  - lines 1653-1655: keys `allowed_signers` (default `~/.ssh/m0-allowed-signers`) and `owner_principal` (default `""`); `--verify` flags a missing signers file as a problem (line 1703).
  - lines 323/353-358: `ssh-keygen -Y verify -f <allowed_signers> -I <owner_principal> -n file -s <sig>`, stdin = plan bytes. Namespace is `file` (protocol line 188 concurs).
  - lines 342/359-366: missing OR failing signature ⇒ plan stays PENDING (never terminal). Provisioning may therefore safely lag phase 1.
  - lines 82-83 + 335: plan + sig are read at `<repo>/workflows/m0-plans/open.json{,.sig}` where `repo` defaults to the broker's **evidence** checkout (`/opt/m0-broker/evidence`, line 1643) — the signed pair must live in the EVIDENCE repo (evidence-m0-exports branch), not only the review repo.
- Setup script (sha256 `bd2854dd735c9f0425ef221bbcf71d43ccd99ebd28f3d493bdf1fc1353051390` —
  computed live; byte-identical at `36f5b47d` and `9edc2342`; the `07527836…` prefix that
  appeared in earlier drafts/ledger rows was a mis-recorded re-pin-23 frozen-blob set,
  NOT this script — see ledger erratum row): writes NEITHER `.m0-broker.json` keys NOR
  the signers file — owner-side provisioning, confirmed by grep of the pinned bytes.
  Invocation (usage line 19): `sudo ./m0-broker-setup.sh <repo-checkout-path>`;
  phase 2: same script + `--confirm-cutover`.
- Protocol lines 537-539: the council re-runs `ssh-keygen -Y verify` itself against the owner's pinned key — the signers file content must be publicly consistent (it is public-key material).

## Owner key (pinned by the R3 amendment, c175993)

Public key line (derived from the retained secret, fingerprint re-verified
`SHA256:GF/jEWEyF1j62YTc8rRJp3WoDdeKfQRY/rqOt8m5lVc`):

    ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIG9Z/YkQrHuND5CJ47XFEc7nkLX/QAMeN6n2diWO1Clt steven@JSJ-Office

Consequence stated plainly: under the amended R3 the plan-signing secret is the SAME
key the agent uses for host SSH (it lives in the container at /opt/data/.ssh/host_ed25519).
Plan signatures will therefore carry the owner-pinned fingerprint GF/jEWE… while being
produced in the container. Mechanically valid per the owner's ruling; the council sees
the pinned key, which is what protocol lines 537-539 require.

## Artifact A — `/home/m0broker/.ssh/m0-allowed-signers` (owner-hand, AFTER phase 1)

Grammar validated live 2026-12-07 (options field uses `namespaces="..."` with `=`,
placed AFTER the principal; the colon form fails `bad options: unknown key option`).
End-to-end round-trip performed with the retained secret and the runner's exact
verify flags (`-I steven@JSJ-Office -n file`, stdin=plan bytes), returning:
`Good "file" signature for steven@JSJ-Office with ED25519 key SHA256:GF/jEWEyF1j62YTc8rRJp3WoDdeKfQRY/rqOt8m5lVc`.

    echo 'steven@JSJ-Office namespaces="file" ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIG9Z/YkQrHuND5CJ47XFEc7nkLX/QAMeN6n2diWO1Clt' \
      | sudo tee /home/m0broker/.ssh/m0-allowed-signers >/dev/null
    sudo chown m0broker:m0broker /home/m0broker/.ssh/m0-allowed-signers
    sudo chmod 644 /home/m0broker/.ssh/m0-allowed-signers

## Artifact B — `/home/m0broker/.m0-broker.json` merge (owner-hand, AFTER phase 1)

    sudo python3 -c '
    import json,pathlib
    p=pathlib.Path("/home/m0broker/.m0-broker.json")
    c=json.loads(p.read_text()) if p.exists() else {}
    c.update({"owner_principal":"steven@JSJ-Office",
              "allowed_signers":"/home/m0broker/.ssh/m0-allowed-signers"})
    p.write_text(json.dumps(c,indent=2)+"\n")'
    sudo chown m0broker:m0broker /home/m0broker/.m0-broker.json

Keys pinned; merge-preserves any other provisioned keys; invalid JSON is silently
treated as {} by the runner, hence python (not echo) as the writer.

## Artifact C — plan signing procedure (owner-hand; where the secret lives = container)

    ssh-keygen -Y sign -f /opt/data/.ssh/host_ed25519 -n file <path>/workflows/m0-plans/open.json
    # writes <path>/workflows/m0-plans/open.json.sig

Self-check before push (same grammar the broker and council will run):

    ssh-keygen -Y verify -f <copy-of-m0-allowed-signers> -I steven@JSJ-Office \
      -n file -s open.json.sig < open.json

Publication: the pair must land on the EVIDENCE repo exports branch (broker reads
`<repo>/workflows/m0-plans/…` from its evidence checkout), e.g. owner-hand
`gh api repos/jstevenjacobs/HE-toolstack-evidence/contents/... -X PUT` twice, mirroring
the proven P0-b pattern. The signing gap closes as follows: no script signs plans BY
DESIGN (owner authoring = one per approval/ruling/signature per protocol §3.1); the
gap was purely the missing documented procedure, now recorded here.

## Owner choices (ruled 2026-12-07)

1. RESOLVED — principal string `steven@JSJ-Office` approved by owner ("Principal string
   'steven@JSJ-Office' is good"); identical in Artifacts A and B, exact match, no wildcard.
2. RESOLVED — mirroring YES ("Yes, mirror into the review repo"). open.json{,.sig} is
   published to BOTH repos: the EVIDENCE repo exports branch is the canonical copy the
   broker reads; the review repo carries a byte-identical mirror for council raw-fetch
   and durability. Byte-identical copies verify against the same signature — the
   signature covers the plan bytes, not the path. Per plan, after Artifact C produces
   the pair (owner-hand):

       # canonical (evidence repo, branch the broker checks out):
       gh api repos/jstevenjacobs/HE-toolstack-evidence/contents/workflows/m0-plans/open.json -X PUT \
         -f branch=evidence-m0-exports -f message="plan: <id>" \
         -f content="$(base64 -w0 workflows/m0-plans/open.json)"
       gh api repos/jstevenjacobs/HE-toolstack-evidence/contents/workflows/m0-plans/open.json.sig -X PUT \
         -f branch=evidence-m0-exports -f message="plan-sig: <id>" \
         -f content="$(base64 -w0 workflows/m0-plans/open.json.sig)"

       # mirror (review repo working branch; merge-onward stays merge-only):
       gh api repos/jstevenjacobs/HE-toolstack/contents/workflows/m0-plans/open.json -X PUT \
         -f branch=dp/round-07-m0-interview -f message="plan (mirror): <id>" \
         -f content="$(base64 -w0 workflows/m0-plans/open.json)"
       gh api repos/jstevenjacobs/HE-toolstack/contents/workflows/m0-plans/open.json.sig -X PUT \
         -f branch=dp/round-07-m0-interview -f message="plan-sig (mirror): <id>" \
         -f content="$(base64 -w0 workflows/m0-plans/open.json.sig)"

3. RESOLVED — timing ruled by owner 2026-12-07: "I accept your recommendation, after
   phase 1". Artifacts A+B execute as MANUAL ACT 1b — immediately after phase 1
   completes, before any `--verify` pre-flight and before the first plan issuance.
   Completion evidence into the phase-1 pack: sha256 of the signers file + `cat` of the
   resulting `.m0-broker.json`. Mechanical background (unchanged): A+B require the
   `m0broker` home, which phase 1 creates (setup.sh line ~100 already writes into it);
   Artifact C remains per-plan, not setup.
