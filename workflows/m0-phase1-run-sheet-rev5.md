# RUN SHEET — M0 PHASE 1 (rev-5, marker-only degraded mode per owner ruling rev-27)
Derived from: setup.sh @ tip 867d9a7 (sha256 473cb726…), runner.py @ same tip (sha256 29e213b9…),
revoke-keys.sh (sha256 cd3d625a…, unchanged), protocol REV-27 (§3.3 mirror OPTIONAL),
signing draft (sha256 cd3c5222…), wave-0 finals (R1–R7), R3-as-amended, protection waiver,
ledger rows through DP-R07-mirror-requirement-removed, council replies 2026-12-30/31 + halt-mirror
council review archive (round-07), and OWNER RULING 2026-12-31 (verbatim below).
Every host-mutating step is OWNER-PASTED. Agent = probes + verification + record only.
rev-2: ACT 3 voided (sdd = Docker's live docker_data.vhdx), ACT 3R inserted. rev-3: council merge.
rev-4: owner VHDX rulings applied. REV-5 (this file): rev-27 owner ruling — ACT 3R AND ALL ITS
AUTOMATION ARE SUPERSEDED (no mirror to provision); deprovision-remnants act added; expectations
rewritten for marker-only mode. rev-4 kept in-tree as archive of the council era.

## OWNER RULING superseding the VHDX chapter (2026-12-31, verbatim)
"The JSJ-OFFICE host is not equipt with multiple independant storage devices. All storage on this
host is located on a mirrored pair of NVMe drives. The independant mirror is not supportable given
the current host configuration. Remove the requirement for the indedendent mirror."
→ protocol rev-27: an UNCONFIGURED --halt-mirror-dir is a LEGAL degraded mode (marker-only
durability; every pass logs MIRROR-OPTIONAL-UNCONFIGURED). DOCUMENTED RESIDUAL RISK (accepted):
a state-filesystem failure can erase ledger AND halt marker together. A CONFIGURED mirror would
still owe every rev-12..17 invariant (st_dev, sentinel, identity, per-pass gate) — optional mirror,
never a fake one. Rulings rev-4 §1–4 (VHDX path/size/format/A-lite) are SUPERSEDED by this ruling;
their text stands in the rev-4 archive.

## Prerequisites
| Check | Status |
|---|---|
| Host checkout ~/HE-toolstack-m0 exists (was tip 52a7a395) | ✓ ACT 1 (re-ff under ACT 1R) |
| Scripts at rev-27 hashes 473cb726… / 29e213b9… / cd3d625a… | ⚠ gated on ACT 1R |
| Signing draft sha256 = cd3c5222… | ✓ |
| m0broker user, groups m0broker docker | ✓ ACT 2 |
| GitHub SSH fingerprints recorded (incl. RSA uNiVztks…) | ✓ |
| Broker infra absent (systemctl: no unit; /opt/m0-broker, /etc/m0-broker.env absent) | ✓ agent ssh probe |
| Docker data disk untouched since 3R-a (historical) | ✓ |

## ACT 1 — fast-forward to tip — DONE ✓ (at 52a7a395; superseded by 1R)
## ACT 2 — m0broker service user — DONE ✓
## ACT 3 — VOIDED (rev-2) · ACT 3R (rev-4, VHDX + halt-attach task) — SUPERSEDED (rev-27 ruling)

## ACT 1R — re-fast-forward host checkout to 867d9a7 — owner-pastes
```
cd ~/HE-toolstack-m0 && git fetch origin && git merge --ff-only origin/dp/round-07-m0-interview
git rev-parse --short HEAD
sha256sum scripts/m0-broker-setup.sh scripts/m0-broker-runner.py scripts/m0-broker-revoke-keys.sh
```
Expected: 867d9a7; hashes 473cb726… / 29e213b9… / cd3d625a… — agent cross-checks over ssh.
Any divergence → STOP, paste to agent.

## ACT 3X — deprovision 3R-era remnants (owner-pastes; EVERY delete is gated behind its probe;
skip any row whose probe reports "absent" — remnants depend on how far rev-4 debugging went)
X1 Windows ELEVATED cmd — logon task:
`schtasks /Query /TN "m0-halt-attach" /V /FO LIST` → if found: `schtasks /Delete /TN "m0-halt-attach" /F`
X2 Windows — attach script: `if exist "C:\Users\steven\HE-toolstack\m0-halt-attach.cmd" del "C:\Users\steven\HE-toolstack\m0-halt-attach.cmd"`
   (folder C:\Users\steven\HE-toolstack: keep or remove at owner's discretion — nothing downstream needs it)
X3 Windows — VHDX (reclaims 8 GiB fixed if it was ever created):
   `if exist "C:\Users\steven\HE-toolstack\m0-halt.vhdx" echo FOUND` → if FOUND, elevated cmd
   `wsl.exe --unmount` (harmless error if nothing attached), then
   `del "C:\Users\steven\HE-toolstack\m0-halt.vhdx"`
X4 WSL — halt dir (rev-4 era left at most an empty dir on /):
   `findmnt /var/lib/m0-broker-halt` → expect SILENT (nothing mounted).
   `test -d /var/lib/m0-broker-halt && sudo lsattr -d /var/lib/m0-broker-halt` → if exists:
   `sudo chattr -i /var/lib/m0-broker-halt 2>/dev/null; mountpoint -q /var/lib/m0-broker-halt || sudo rmdir /var/lib/m0-broker-halt`
   NEVER rm -rf; rmdir succeeds only while empty and unmounted.
X5 agent ssh probe: `lsblk -o NAME,SIZE,FSTYPE,UUID,MOUNTPOINTS` shows NO ~8G vdisk;
   `findmnt /var/lib/m0-broker-halt` silent. Recorded into the phase-1 pack.

## ACT 4 — run phase 1 (marker-only degraded mode) — owner-pastes
```
cd ~/HE-toolstack-m0/scripts && sudo ./m0-broker-setup.sh ~/HE-toolstack-m0
```
M0_HALT_MIRROR stays UNSET (do not export it). Expected, in order:
  * `MIRROR-OPTIONAL-UNCONFIGURED: M0_HALT_MIRROR unset — marker-only degraded durability …` (rev-27 note)
  * identity: new mirror identity token recorded in /etc/m0-broker.env (0640 root:m0broker) —
    token is provisioned UNCONDITIONALLY; harmless and forward-compatible (arms a future optional
    mirror), unused while no mirror is configured.
  * `sentinel: none — no independent mirror configured (legal degraded mode, rev-27 owner ruling)`
  * unit generated with mirror wiring STRIPPED (heredoc itself is byte-identical to pinned rev-13;
    setup removes the empty mirror lines from the GENERATED file):
    `systemctl cat m0-broker | grep -cE -- '--halt-mirror-dir|RequiresMountsFor'` → expect 0
  * daemon-reload, enable --now.
D3 caveat (setup tail echo, L249-251 @ 867d9a7): the unit's ExecStartPre --verify REQUIRES the
evidence clone — until `sudo -u m0broker git clone <evidence-repo> /opt/m0-broker/evidence` exists
(plus deploy-key registration + ACT 1b owner key) the unit stays FAILED: first-start "Job failed" is
EXPECTED, not an abort.

## ACT 1b — allowed-signers install + evidence-repo wiring (manual, immediately after phase 1)
Before the signers file: register the deploy key setup SELF-GENERATED and printed (setup tail step 1 —
NOT the container's ~/m0-broker-deploy-key.pub, wave-0 P0-d erratum) on the evidence repo, PROVE write;
then `sudo -u m0broker git clone <evidence-repo> /opt/m0-broker/evidence` (clears the D3 caveat → unit
goes active). Then draft cd3c5222…: allowed_signers line (namespaces="file" grammar AFTER principal —
colon form fails),
ssh -G github.com fingerprint check vs recorded values, completion evidence (signers sha256 +
.m0-broker.json cat) into phase-1 pack. Post-phase-1 per choice-3 ruling. R3-as-amended: keep
existing key, no recovery key.

## ACT 5 — post-phase-1 checks (agent, read-only ssh unless marked)
1) Service active; restart count sane; `systemctl cat m0-broker` carries NO mirror flags (repeat of
   ACT 4 check, now on the running unit).
2) Journal: EVERY pass line under degraded mode carries MIRROR-OPTIONAL-UNCONFIGURED
   (`journalctl -u m0-broker | grep -c MIRROR-OPTIONAL-UNCONFIGURED` > 0 and equals pass count).
3) /etc/m0-broker.env 0640 root:m0broker; NO M0_HALT_MIRROR anywhere in it; state dir owned by m0broker.
4) Fail-close evidence for marker-only mode = CI proof at 867d9a7 (P0-22k restart-persistence +
   P0-22y marker-only stop, suite 124/0/0). OPTIONAL on-host: owner may run
   `python3 scripts/qa/test_broker_p0.py` (~18 min) on the host for a native evidence pack — not
   gating (A-lite pattern carried from rev-4).
5) env/log hygiene: cleanup orphaned ~/m0-broker-setup.log (owner).

## ACT 6 — reboot acceptance (degraded; replaces 3R-g drill) — owner
1) Restart Windows. 2) From Windows: `wsl.exe -d <DISTRO> -u root -e systemctl is-active m0-broker`
   → active (if the distro is not running yet, ANY wsl.exe invocation starts it; systemd-enabled
   unit then comes up — no attach/mount automation exists anymore or is needed).
3) `journalctl -u m0-broker -b` shows post-boot passes, each with MIRROR-OPTIONAL-UNCONFIGURED.
4) Outputs → phase-1 evidence pack.

## Rollback note (not expected to be needed)
`sudo systemctl disable --now m0-broker` stops everything; state under /opt/m0-broker/state is kept
(ledger + halt markers). Re-running setup is idempotent. No VHDX/task remnants to unwind beyond ACT 3X.

## Pre-flight record — unchanged
GitHub SSH: ED25519 SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU · ECDSA
SHA256:p2QAMXNIC1TJYWeIOttrVc98/R1BUFWu3/LiyKgUfQM · RSA SHA256:uNiVztksCsDhcc0u9e8BujQXVUpKZIDTMczCvj3tD2s.
Owner signing identity SHA256:GF/jEWEyF1j62YTc8rRJp3WoDdeKfQRY/rqOt8m5lVc = sole authorized_keys entry.
m0-deploy-key NOT registered (wave-0 P0-d erratum stands).

## Appendix — acceptance table (rev-5, mirror-free deployment)
Unit active after ACT 4+1b · journal every pass tagged MIRROR-OPTIONAL-UNCONFIGURED ·
unit file free of --halt-mirror-dir/RequiresMountsFor · env 0640 root:m0broker without
M0_HALT_MIRROR · no m0-halt scheduled task / VHDX / halt dir remains (ACT 3X probes all silent) ·
Docker Desktop lifetime unaffected · Windows restart → distro start → broker active with zero
Windows-side automation · halt-marker stop semantics proven by pinned suite (P0-22k/P0-22y @ 867d9a7),
optionally re-proven on-host · `systemctl reset-failed m0-broker` available if a future real halt
leaves the unit failed (RestartPreventExitStatus=4).
