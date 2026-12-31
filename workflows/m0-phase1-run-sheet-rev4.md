# RUN SHEET — M0 PHASE 1 (rev-4, FINAL after owner rulings)
Derived from: setup.sh @ pin 9edc2342… (sha256 bd2854dd…, bytes identical at tip 52a7a395…),
protocol §3/§3.1 + mirrored spec §8, signing draft (sha256 cd3c5222…), wave-0 finals (R1–R7),
R3-as-amended, protection waiver, ledger rows through 52a7a395, council replies 2026-12-30/31
(GROK / ChatGPT / Claude), and OWNER RULINGS 2026-12-31.
Every host-mutating step is OWNER-PASTED. Agent = probes + verification + record only.
rev-2: ACT 3 voided (sdd = Docker's live docker_data.vhdx), ACT 3R inserted.
rev-3: council merge. rev-4: owner rulings applied — no open decisions remain.

## OWNER RULINGS on the council splits (2026-12-31, verbatim)
1. "There is only one physical disk on the local system. Use C:\Users\steven\HE-toolstack"
   → VHDX parent = C:\Users\steven\HE-toolstack; §3 "REAL separate volume" READ AS filesystem-level
   separation (council: satisfies the pinned setup.sh st_dev/sentinel invariant); DOCUMENTED RESIDUAL
   RISK (accepted by ruling): single physical failure domain — NTFS corruption or disk failure can
   take root VHDX and halt VHDX together; mitigation available = independent offline backup
   (never auto-substituted for the live mirror).
2. "fixed" → type=fixed, 8 GiB (full up-front allocation; no growth dependency at halt-write time).
3. "whole-disk ext4" → no partition table (GROK+Claude 2v1; scripted gate supersedes GPT's identity rationale).
4. "A-lite" → attach/mount automation BUILT before phase 1; phase 1 GATED on the tested reboot drill
   (3R-g), not the full acceptance table. ChatGPT's REJECTION of manual-only is recorded; its
   automation requirement is met by build-now + drill.
Scope note adopted (Claude [J]): mirror protects vs corruption/accidents, NOT a hostile root inside
the VM. Mid-run detach is loud by pinned design (runner rev-13 mirror_write_failed annotation +
rev-14 every-start --verify gate) — accepted.

## Prerequisites (all verified, 2026-12-30/31)
| Check | Status |
|---|---|
| Host checkout ~/HE-toolstack-m0 at tip 52a7a395… | ✓ ACT 1 |
| Scripts sha256 = bd2854dd… / 48ef45e7… / cd3d625a… | ✓ |
| Signing draft sha256 = cd3c5222… | ✓ |
| m0broker user, groups m0broker docker | ✓ ACT 2 |
| GitHub SSH fingerprints recorded (incl. RSA uNiVztks…) | ✓ |
| Docker data disk NOT mounted (umount clean, findmnt silent, zombie sb cleared) | ✓ 3R-a |
| Broker infra absent (fresh phase 1) | ✓ |

## ACT 1 — fast-forward to tip — DONE ✓
## ACT 2 — m0broker service user — DONE ✓
## ACT 3 — VOIDED (rev-2): /dev/sdd = Docker Desktop's live docker_data.vhdx. Council 3/3: never use.

## ACT 3R (rev-4) — dedicated halt-mirror volume

### 3R-a — safety release — DONE ✓

### 3R-a2 — post-incident checks on sdd (owner-pastes, read-only)
1) `sudo dmesg | grep -i "ext4.*sdd"` → expect no new errors post-umount; any error → STOP, paste to agent.
2) Disappear test (~1 min Docker outage; skippable — 3R never touches sdd): quit Docker Desktop →
   `lsblk -b -o NAME,SIZE,FSTYPE,UUID /dev/sd*` (UUID 9083f52b… should be GONE) → restart Docker →
   same command (UUID returns). Agent cross-checks over ssh. "Stays attached" = inconclusive, note, proceed.
Optional Windows extras (GROK/ChatGPT): PowerShell
`Get-Item "$env:LOCALAPPDATA\Docker\wsl\disk\docker_data.vhdx" | Select FullName,Length,LastWriteTime`
+ Settings → Resources → Advanced → "Disk image location" read-back.

### 3R-b — create the VHDX (owner, ELEVATED Windows cmd)
Pre-checks: C: free ≥ 9 GB (fixed allocates fully now); folder not compressed/encrypted —
`compact /q "C:\Users\steven\HE-toolstack"` and `cipher /c:"C:\Users\steven\HE-toolstack"`
(WSL rejects compressed/encrypted/sparse VHDX — Claude-sourced); folder NOT under Docker/WSL dirs.
Create the folder first (explorer or `mkdir C:\Users\steven\HE-toolstack`), then:
```
diskpart
create vdisk file="C:\Users\steven\HE-toolstack\m0-halt.vhdx" maximum=8192 type=fixed
attach vdisk file="C:\Users\steven\HE-toolstack\m0-halt.vhdx"
detach vdisk
exit
```
(attach/detach here only forces full initial allocation on some stacks; harmless if redundant;
leave it DETACHED on the Windows side.)

### 3R-c — snapshot + attach
WSL, BEFORE attaching: `lsblk -dn -o NAME | sort > /tmp/m0-before.txt`
Windows (admin): `wsl.exe --mount --vhd "C:\Users\steven\HE-toolstack\m0-halt.vhdx" --bare`
--bare = attach only, no mount (MS Learn wsl2-mount-disk.md; superuser 1905838).
/dev/sdX letters are NEVER persistent — nothing downstream may assume a letter.

### 3R-d — scripted STOP-gate + format (owner-pastes in WSL; replaces visual gate)
Rationale (Claude): this host PROVED a visual lsblk check can pass the wrong disk — Docker's disk
showed no mountpoint while holding a live superblock.
```
( set -eu
  NEW=$(lsblk -dn -o NAME | sort | comm -13 /tmp/m0-before.txt -)
  [ "$(printf '%s\n' "$NEW" | grep -c .)" = 1 ] || { echo "STOP: not exactly one new disk"; exit 1; }
  D=/dev/$NEW
  SIZE=$(sudo blockdev --getsize64 "$D")
  NODES=$(lsblk -n -o NAME "$D" | wc -l)
  SIG=$(sudo wipefs -n "$D")
  [ "$SIZE" = 8589934592 ] || { echo "STOP: size $SIZE"; exit 1; }
  [ "$NODES" = 1 ] || { echo "STOP: has partitions"; exit 1; }
  [ -z "$SIG" ] || { echo "STOP: not blank"; exit 1; }
  [ ! -e "/sys/fs/ext4/$NEW" ] || { echo "STOP: live superblock"; exit 1; }
  sudo mkfs.ext4 -L m0-halt "$D"
  sudo blkid "$D"
)
```
No -F anywhere (twice -F overrides in-use checks — man7). Whole-disk ext4 per ruling 3.
RECORD: device, NEW UUID, `lsblk -o NAME,PATH,SIZE,TYPE,MODEL,WWN,FSTYPE,UUID,MOUNTPOINTS` line.

### 3R-e — mount + separation + immutable guard (owner-pastes)
```
sudo mkdir -p /var/lib/m0-broker-halt
mountpoint -q /var/lib/m0-broker-halt || sudo chattr +i /var/lib/m0-broker-halt
sudo mount UUID=<NEW-UUID> /var/lib/m0-broker-halt
findmnt /var/lib/m0-broker-halt
stat -c '%d %n' / /var/lib/m0-broker-halt
```
+i applied ONLY while unmounted; hides while mounted; RE-ARMS on detach (verified: taiar.com.br,
vluz.eu, christianflatt.com). Unmounted halt writes then fail EPERM → runner rev-13 annotates the
PRIMARY marker (mirror_write_failed) → rev-14 --verify refuses every later start until remounted.

### 3R-f — automation BUILD (A-lite per ruling 4; after 3R-d records the UUID)
Distro name first: `wsl.exe -l -n` → substitute <DISTRO> below.
Script `C:\Users\steven\HE-toolstack\m0-halt-attach.cmd`:
```
@echo off
wsl.exe --mount --vhd "C:\Users\steven\HE-toolstack\m0-halt.vhdx" --bare 2>nul
wsl.exe -d <DISTRO> -u root -e sh -c "mountpoint -q /var/lib/m0-broker-halt || mount UUID=<NEW-UUID> /var/lib/m0-broker-halt"
```
Idempotent by design (already-attached error swallowed; mount guarded). The task NEVER touches the
m0-broker service — accounting-halt recovery is an OWNER act by protocol (pinned runner comment).
Recommended hardening: restrict edit to owner/admins:
`icacls "C:\Users\steven\HE-toolstack\m0-halt-attach.cmd" /inheritance:r /grant:r "*S-1-5-32-544:F" "%USERNAME%:F"`
Task (elevated cmd):
```
schtasks /Create /TN "m0-halt-attach" /TR "C:\Users\steven\HE-toolstack\m0-halt-attach.cmd" /SC ONLOGON /RL HIGHEST /F
```
Persistence facts (VERIFIED MS wsl-config.md): fstab key = [automount] mountFsTab=true, DEFAULT true
— rev-2's "[fstab] fstab=true" was WRONG; fstab processes at DISTRO START, possibly before the
Windows-side attach, so attach→mount must be ordered inside the ONE task (no fstab dependency).
Community reports (UNVERIFIED here): idle-VM teardown may re-attach persisted VHDs; wsl --shutdown
detaches — the idempotent script covers both.

### 3R-g — REBOOT DRILL = phase-1 gate (owner; A-lite)
1) Restart Windows. 2) Fail-closed proof: if the logon task already restored the mirror, prove it by
   `sudo umount /var/lib/m0-broker-halt` (note: chattr +i re-arms — that IS the guard working) then a
   broker start attempt MUST refuse; re-run the task (or the .cmd elevated) to restore.
3) Verify mount + `stat -c '%d %n'` separation.
4) `sudo systemctl reset-failed m0-broker` then start via owner act; --verify passes.
5) Paste all outputs to agent → joins the phase-1 evidence pack.
Full 10-row acceptance table below recommended AFTER phase 1 (not gating under A-lite).

## ACT 4 — run phase 1 (owner-pasted) — unchanged
```
cd ~/HE-toolstack-m0/scripts && sudo ./m0-broker-setup.sh ~/HE-toolstack-m0
```
Expected: [1] re-verify, [2] m0broker exists, [3] /opt/m0-broker + /etc/m0-broker.env (0640
root:m0broker; holds mirror-identity token per runner rev-16), [4] sentinel provisioned inside the
halt mirror, [5] systemd unit, [6] enable --now.
D3 caveat (script L215-217): --verify ExecStartPre FAILS until evidence clone + ACT 1b owner key
registration exist — first-start "Job failed" is EXPECTED, not an abort.

## ACT 1b — allowed-signers install (manual, immediately after phase 1) — unchanged
Draft cd3c5222…: allowed_signers line (namespaces="file" grammar AFTER principal — colon form fails),
ssh -G github.com fingerprint check vs recorded values, completion evidence (signers sha256 +
.m0-broker.json cat) into phase-1 pack. Post-phase-1 per choice-3 ruling. R3-as-amended: keep
existing key, no recovery key.

## ACT 5 — post-phase-1 checks (agent, read-only ssh) — unchanged
Service status; fail-close probe (sentinel removal → refusal → restore); env 0640; sentinel on
mirror FS (st_dev); cleanup orphaned ~/m0-broker-setup.log.

## Pre-flight record — unchanged
GitHub SSH: ED25519 SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU · ECDSA
SHA256:p2QAMXNIC1TJYWeIOttrVc98/R1BUFWu3/LiyKgUfQM · RSA SHA256:uNiVztksCsDhcc0u9e8BujQXVUpKZIDTMczCvj3tD2s.
Owner signing identity SHA256:GF/jEWEyF1j62YTc8rRJp3WoDdeKfQRY/rqOt8m5lVc = sole authorized_keys entry.
m0-deploy-key NOT registered (wave-0 P0-d erratum stands).

## Appendix — acceptance table (ChatGPT; post-phase-1 recommended)
Initial attach = exactly one new device · UUID mount at /var/lib/m0-broker-halt · st_dev differs from
/ and /opt/m0-broker/state · --verify succeeds · Windows restart → task re-attaches+mounts ·
mirror unavailable ⇒ broker refuses startup AND dispatch · mirror identity changed ⇒ refuses (rev-16) ·
existing halt marker accessible after restart, nothing recreated · Docker Desktop running ⇒ mirror
independent. Restart rows need `systemctl reset-failed m0-broker` (RestartPreventExitStatus=4 — unit
detail per ChatGPT+Claude).
