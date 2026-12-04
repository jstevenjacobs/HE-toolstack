#!/usr/bin/env bash
# m0-broker-setup.sh — M0 interview protocol §3.1: owner runs this ONCE, with own
# hands, on the host (JSJ-Office). Hermes prepares drafts; running it is an owned
# act. Phase 1 provisions; --confirm-cutover (phase 2) revokes Hermes's host
# execution paths ONLY after the health checks pass. Abort between phases leaves
# Hermes working and the broker idle — recoverable, non-destructive.
#
# Rev-4 repairs (ChatGPT re-pin-2 §3B/§5 P0):
#  - Docker group membership asserted (id -nG check) for a pre-existing account.
#  - The script starts + enables the service itself; cutover requires it active.
#  - Counted invocations stated honestly (see usage).
# Rev-5 repairs (ChatGPT re-pin-3 §2 repair 4):
#  - Revocation is SELECTIVE by explicit fingerprint list (M0_REVOKE_FPR), never a
#    blanket authorized_keys wipe; owner declares recovery (M0_RECOVERY) or the
#    script refuses. Timestamped backups of every modified file.
#  - Per-credential verification records written to cutover-verification.txt;
#    any unverified credential aborts the cutover (exit 1).
set -euo pipefail
REPO="${1:?usage: sudo ./m0-broker-setup.sh <repo-checkout-path> [--confirm-cutover]}"
PHASE="${2:-provision}"
BROKER=m0broker
EVID="${EVIDENCE_REMOTE:-git@github.com:jstevenjacobs/HE-toolstack-evidence.git}"

[[ $EUID -eq 0 ]] || { echo "run with sudo"; exit 1; }
[[ -d $REPO/.git ]] || { echo "not a git repo: $REPO"; exit 1; }

if [[ $PHASE == --confirm-cutover ]]; then
  # ---- phase 2: verify, then revoke -------------------------------------------
  # HARD gate: broker service must be installed AND active AND runner healthy.
  systemctl is-active --quiet m0-broker || { echo "ABORT: m0-broker service not active (run phase 1 fully first)"; exit 1; }
  install -m 0750 -d -o "$BROKER" -g "$BROKER" /opt/m0-broker/plans /opt/m0-broker/requests \
    /opt/m0-broker/results /opt/m0-broker/inbox /opt/m0-broker/log /opt/m0-broker/tmp
  # rev-13 (ChatGPT re-pin-11 P1 repair 1): phase-2 verify MUST pass the same
  # mirror path phase 1 provisioned. Rev-12 called --verify with no mirror
  # config at all — setup aborted on its OWN provisioning (verify requires the
  # mirror since rev-12). The path is not persisted anywhere between phases
  # except the unit file, so read it back from there (the unit is the
  # provisioning record).
  UNIT_MIRROR=$(sed -n 's/^ExecStart=.*--halt-mirror-dir \([^ ]*\).*/\1/p' \
                /etc/systemd/system/m0-broker.service | head -1)
  UNIT_STATE=$(sed -n 's/^ExecStartPre=.*--state-dir \([^ ]*\).*/\1/p' \
               /etc/systemd/system/m0-broker.service | head -1)
  [[ -n $UNIT_MIRROR ]] || { echo "ABORT: provisioned unit has no --halt-mirror-dir — re-run phase 1 with the rev-13 setup script"; exit 1; }
  sudo -u "$BROKER" /usr/bin/python3 /opt/m0-broker/runner.py --verify \
    --state-dir "$UNIT_STATE" --halt-mirror-dir "$UNIT_MIRROR" || {
    echo "ABORT: broker self-verify failed — Hermes keeps access until it passes"; exit 1; }
  # HARD gate: Docker group membership proven for the account actually running.
  id -nG "$BROKER" | grep -qw docker || { echo "ABORT: $BROKER lacks docker group"; exit 1; }
  # Owner-visible revocation ledger: every credential in every authorized_keys.
  mkdir -p /opt/m0-broker/cutover
  : > /opt/m0-broker/cutover/hermes-credentials.txt
  for hk in /home/*/.ssh/authorized_keys /root/.ssh/authorized_keys; do
    [[ -f $hk ]] || continue
    ssh-keygen -lf "$hk" 2>/dev/null | sed "s#^#$hk  #" \
      >> /opt/m0-broker/cutover/hermes-credentials.txt || true
  done
  echo "=== ALL host SSH credentials (review, then re-run to confirm) ==="
  cat /opt/m0-broker/cutover/hermes-credentials.txt
  if [[ ${M0_CUTOVER_CONFIRMED:-} != yes ]]; then
    echo "Re-run as: sudo M0_CUTOVER_CONFIRMED=yes $0 $REPO --confirm-cutover"
    echo "(nothing revoked yet)"
    exit 2
  fi
  # rev-5: SELECTIVE revocation by explicit fingerprint list (ChatGPT re-pin-3 4A:
  # rev-4's blanket ':>' could destroy owner/admin recovery access). The owner must
  # enumerate exactly which fingerprints are Hermes's, and declare how owner access
  # survives: M0_RECOVERY=local-console or M0_RECOVERY=keep:<SHA256:fingerprint>.
  [[ -n ${M0_REVOKE_FPR:-} ]] || { echo "ABORT: set M0_REVOKE_FPR='SHA256:.. SHA256:..' (space-separated Hermes fingerprints from the inventory above)"; exit 1; }
  [[ -n ${M0_RECOVERY:-} ]] || { echo "ABORT: set M0_RECOVERY=local-console  (or keep:<SHA256:fpr> to retain one owner recovery key)"; exit 1; }
  install -m 0755 "$REPO/scripts/m0-broker-revoke-keys.sh" /opt/m0-broker/revoke-keys.sh
  # rev-6 (ChatGPT re-pin-4 repair 4): the pre-cutover inventory is an INPUT to
  # verification — every inventoried credential gets an expected state, any
  # unexpected state exits non-zero. An inventory-less verification is a FAIL.
  M0_REVOKE_FPR="$M0_REVOKE_FPR" M0_RECOVERY="$M0_RECOVERY" \
  M0_INVENTORY=/opt/m0-broker/cutover/hermes-credentials.txt \
  CUTOVER_DIR=/opt/m0-broker/cutover \
    /opt/m0-broker/revoke-keys.sh --revoke \
      /home/*/.ssh/authorized_keys /root/.ssh/authorized_keys \
    || { echo "ABORT: inventory-wide revocation verification FAILED — fix, do not proceed"; exit 1; }
  # Container-side probes: generate an exhaustive per-credential checklist so the
  # owner never infers completeness from a subset (rev-6, ChatGPT re-pin-4 repair 4).
  : > /opt/m0-broker/cutover/container-probes.txt
  for f in $M0_REVOKE_FPR; do
    echo "$f EXPECTED=REFUSED PROBE=ssh -k <key-with-$f> -p 2222 steven@host.docker.internal RESULT=PENDING" \
      >> /opt/m0-broker/cutover/container-probes.txt
  done
  echo "Cutover done (host side verified inventory-wide). BEFORE declaring Wave-0 ready:"
  echo "  1. run EVERY probe in /opt/m0-broker/cutover/container-probes.txt from the"
  echo "     container; each revoked fingerprint MUST be refused; set RESULT=REFUSED"
  echo "     per line and attach the file to the wave pack. Any PENDING line ="
  echo "     cutover failure (container-side copies are NOT covered by the host check)."
  echo "  2. run §3.6 tests (a)-(d). Until both are proven, revocation is UNPROVEN."
  exit 0
fi

# ---- phase 1: provision --------------------------------------------------------
install -m 0750 -d -o "$BROKER" -g "$BROKER" /opt/m0-broker/{plans,requests,results,inbox,log,tmp}
install -m 0755 "$REPO/scripts/m0-broker-runner.py" /opt/m0-broker/runner.py
# Broker's own git identity + evidence key.
if [[ ! -f /home/$BROKER/.ssh/id_ed25519 ]]; then
  install -d -m 0700 -o "$BROKER" -g "$BROKER" /home/$BROKER/.ssh
  sudo -u "$BROKER" ssh-keygen -q -t ed25519 -N '' -f /home/$BROKER/.ssh/id_ed25519 \
    -C 'm0-broker@JSJ-Office'
  sudo -u "$BROKER" git config --global user.name m0-broker
  sudo -u "$BROKER" git config --global user.email m0-broker@he-toolstack.local
  sudo -u "$BROKER" git config --global init.defaultBranch main
  echo "Broker public key (register as deploy key with WRITE on the EVIDENCE repo ONLY):"
  sudo -u "$BROKER" cat /home/$BROKER/.ssh/id_ed25519.pub
  echo "Then PROVE push works: sudo -u $BROKER git ls-remote $EVID"
fi
[[ -f /home/$BROKER/.m0-evidence-remote ]] || echo "$EVID" > /home/$BROKER/.m0-evidence-remote
# rev-12 (ChatGPT re-pin-10 P0): the independent durable halt mirror MUST be
# provisioned, not left optional. Separate top-level path on a DIFFERENT
# filesystem (runner --verify enforces st_dev difference + writability; if this
# directory shares a filesystem with the state root, verify FAILS and the owner
# must mount a separate volume — fail-closed provisioning, no silent default).
# rev-13 (ChatGPT re-pin-11 P1 / Claude NB): owner runbook must name a REAL
# separate volume for M0_HALT_MIRROR (e.g. its own partition/LVM volume/
# mounted disk, device distinct from the state root's device). /dev/shm and
# tmpfs-on-same-device are NOT acceptable production mirrors — same host,
# same RAM-backed fate, and tmpfs is wiped on reboot.
HALT_MIRROR="${M0_HALT_MIRROR:-/var/lib/m0-broker-halt}"
install -m 0750 -d -o "$BROKER" -g "$BROKER" "$HALT_MIRROR"
# rev-13 (ChatGPT re-pin-11 P1 repair 2): mkdir at a mountpoint ≠ independent
# storage. If the owner pointed M0_HALT_MIRROR at a directory under a mount
# point that is NOT actually mounted, the mirror silently shares the state
# root's device. FAIL CLOSED before touching systemd or starting the service
# when st_dev says the two paths are on the same filesystem.
STATE_DIR=/opt/m0-broker/state
install -m 0750 -d -o "$BROKER" -g "$BROKER" "$STATE_DIR"
if [[ $(stat -c %d "$HALT_MIRROR") -eq $(stat -c %d "$STATE_DIR") ]]; then
  echo "ABORT: M0_HALT_MIRROR ($HALT_MIRROR) and state dir ($STATE_DIR) are on the SAME filesystem (st_dev $(stat -c %d "$HALT_MIRROR")). A correlated storage failure would kill both durable copies."
  echo "Mount a REAL separate volume at $HALT_MIRROR (own partition/LVM volume/disk — NOT /dev/shm or tmpfs on the same host memory) and re-run phase 1."
  exit 1
fi
# rev-15 (ChatGPT re-pin-13 P1 + Claude blocking): the EXPECTED mirror
# identity is a random token, recorded at provisioning OUTSIDE the mirror
# (broker env file) and carried ON the mirror (sentinel content). inequality
# with the state-root st_dev is not enough — a substituted filesystem that is
# merely *different* must fail the token comparison. The runtime NEVER
# re-provisions the identity; only this script does, explicitly, and only when
# the env file does not already record a token.
ENV_FILE=/etc/m0-broker.env
if [[ ! -s "$ENV_FILE" ]]; then
  TOK=$(openssl rand -hex 32)
  printf 'M0_MIRROR_IDENTITY=%s\n' "$TOK" > "$ENV_FILE"
  # rev-16 (ChatGPT re-pin-14): the RUNNER loads this file directly (fixed
  # on-disk identity source) so a direct --once/--verify cannot skip the
  # expected-identity check by running with a clean env. That requires the
  # broker account to be able to read it: root-owned, broker-GROUP readable,
  # world-unreadable, matching the EnvironmentFile= the unit loads.
  chown root:"$BROKER" "$ENV_FILE"
  chmod 0640 "$ENV_FILE"
  echo "identity: new mirror identity token recorded in $ENV_FILE (rev-15)"
else
  echo "identity: existing token kept in $ENV_FILE (re-provisioning a token requires deleting the file — an owner act)"
fi
# rev-17 (ChatGPT re-pin-15 P1-1): ownership/mode are enforced UNCONDITIONALLY
# after the create-or-preserve branch, not only in the create branch. A
# rev-15-era install has $ENV_FILE at root 0600 — group-unreadable — and the
# runner (and the unit's ExecStartPre --verify) must read it: preserving the
# old mode would fail the upgrade. Idempotent on a rev-16+ file. Still never
# world-readable.
chown root:"$BROKER" "$ENV_FILE"
chmod 0640 "$ENV_FILE"
TOK=$(sed -n 's/^M0_MIRROR_IDENTITY=//p' "$ENV_FILE" | head -1)
[[ -n "$TOK" ]] || { echo "ABORT: $ENV_FILE exists but records no M0_MIRROR_IDENTITY token."; exit 1; }
# rev-14 (ChatGPT re-pin-12 new P1), rev-15 hardened: the sentinel now CARRIES
# the identity token. A lost mount re-exposes an empty dir; the sentinel
# vanishes with the volume and the gate halts (expected token recorded, no
# sentinel) — never silently re-provisioning into whatever fs answers at the
# path.
if ! sudo -u "$BROKER" sh -c "umask 077; printf 'HE-toolstack M0 halt-mirror independence sentinel (rev-15). Identity token: %s\n' '$TOK' > '$HALT_MIRROR/.m0-mirror-independent' && sync '$HALT_MIRROR/.m0-mirror-independent'"; then
  echo "ABORT: cannot provision the independence sentinel in $HALT_MIRROR — mirror not usable by the broker account."
  exit 1
fi
echo "sentinel: $HALT_MIRROR/.m0-mirror-independent provisioned with the expected identity (rev-15 per-pass gate anchor)"
# systemd unit (the thing that makes 'not a daemon' false).
cat > /etc/systemd/system/m0-broker.service <<EOF
[Unit]
Description=M0 interview evidence broker (§3.3)
After=network-online.target docker.service
Wants=network-online.target
# rev-14 (ChatGPT re-pin-12 P1, advisory addition per their own note): start
# only after the mirror volume's mount unit is up — startup aid, NOT a
# substitute for the runner's per-pass fail-closed gate.
RequiresMountsFor=$HALT_MIRROR

[Service]
User=$BROKER
Group=$BROKER
# rev-15: the expected mirror identity token (recorded OUTSIDE the mirror)
# reaches both ExecStartPre (--verify) and the daemon via this env file.
EnvironmentFile=$ENV_FILE
# rev-13 (ChatGPT re-pin-11 P1 repair 2 / Claude blocking): systemd cannot even
# START the daemon with a missing/invalid mirror — --verify runs as
# ExecStartPre with the SAME state+mirror paths the daemon uses. The runner
# additionally refuses dispatch inside run_pass with an unprovisioned mirror
# (startup check), so BOTH enforcement points are closed.
ExecStartPre=/usr/bin/python3 /opt/m0-broker/runner.py --verify --state-dir $STATE_DIR --halt-mirror-dir $HALT_MIRROR
ExecStart=/usr/bin/python3 /opt/m0-broker/runner.py --daemon --halt-mirror-dir $HALT_MIRROR
Restart=on-failure
RestartPreventExitStatus=4
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=read-only
ReadWritePaths=/opt/m0-broker $HALT_MIRROR
EOF
systemctl daemon-reload
systemctl enable --now m0-broker   # script starts it; active is a cutover gate
echo
echo "Phase 1 complete. Owner's remaining manual acts (honest count):"
echo "  1. register broker deploy key on evidence repo (above); PROVE write"
echo "  2. enable branch protection on the evidence repo (append-only path rule)"
echo "  3. clone the evidence repo for the broker (rev-13: the unit's ExecStartPre"
echo "     --verify REQUIRES the clone — until it exists the unit stays failed:"
echo "       sudo -u $BROKER git clone $EVID /opt/m0-broker/evidence)"
echo "  4. verify service: systemctl status m0-broker && sudo -u $BROKER /opt/m0-broker/runner.py --verify --state-dir $STATE_DIR --halt-mirror-dir $HALT_MIRROR"
echo "  5. run phase 2: sudo $0 $REPO --confirm-cutover"
echo "     (lists all credentials; re-run with M0_CUTOVER_CONFIRMED=yes to execute)"
echo "  6. prove revocation from the container + run §3.6 tests (a)-(d)"
echo "Total: 3 script invocations (phase 1; phase 2 inventory; phase 2 confirm) + the"
echo "manual acts listed in the protocol §8."
