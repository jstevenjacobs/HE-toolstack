# Council Review Request — M0 PHASE-1 halt-mirror backing (ACT-3R), Round-07
Artifact class: council review prompt. Owner-authorized dispatch 2026-12-30.
Reviewer constraints: review of MECHANICS only (halt-mirror backing on WSL2 host JSJ-Office). Do NOT re-open ruled items (wave-0 defaults R1–R7, R3-as-amended recovery-key ruling, branch-protection waiver, evidence-repo topology, signing draft cd3c5222…). All decisions belong to the owner; council returns validation or specific, sourced corrections. Verdict format at bottom.

## 1. System under review
An M0 "broker" provisioning run book (pinned scripts in repo `jstevenjacobs/HE-toolstack`, branch `dp/round-07-m0-interview`, tip 52a7a395…, scripts pinned at 9edc2342; setup.sh sha256 bd2854dd…) installs a systemd service `m0-broker` that:
- keeps a **halt-mirror**: a locally-written, independently-truthful record of halt state, required by the protocol (§3/§3.1, mirrored spec §8) to live on a **REAL separate volume** from the state root `/opt/m0-broker`, so halt evidence survives corruption of the root filesystem and is re-verified by the runner (`--verify`, ExecStartPre) on every start;
- fail-closes (service refuses to run) when the mirror's identity sentinel is absent/unreadable.
Execution model: every host mutation is owner-pasted from a derived run sheet; the agent only probes read-only and verifies. That model is not under review.

## 2. Host facts (all measured on the live host, 2026-12-30, read-only probes)
- Host: Windows 11 Pro, WSL 2.6.3.1, kernel 6.6.87.2-microsoft-standard-WSL2, distro Ubuntu (systemd yes). Hermes stack and the provisioning target run inside this single WSL VM.
- State root `/opt/m0-broker` and `/var/lib` are on `/dev/sdf` = the WSL **root disk itself, which is a VHDX file on C:** — i.e. the "root filesystem" being protected against is a VHD file.
- The candidate volume `/dev/sdd`: whole-disk ext4 (no partition table), UUID 9083f52b-9caf-4fba-ba99-d717663ffd99, 1 TB virtual, reported by sysfs as "Msft Virtual Disk" (VM-attached, no Windows drive letter).
- `/dev/sdd` was identified as **Docker Desktop's live WSL2 data disk**: Windows file `%LOCALAPPDATA%\Docker\wsl\disk\docker_data.vhdx`, actual size 192.26 GiB ≈ the 191 GB `df` reports used on sdd; file's last-write timestamp fell inside the test mount window. Volume contents = `data/{docker,containerd,desktop-containerd,cni,nfs,wasm,mutagen}`, `isocache/`, `machine-id` — the documented Docker-Desktop unified-data-disk layout (Docker docs "Disk image location" setting: https://docs.docker.com/desktop/settings-and-maintenance/settings/).
- Mount anomaly observed: `mount -o ro` on sdd failed with EBUSY; dmesg: `sdd: Can't mount, would change RO state`. Kernel source explains: `get_tree_bdev()` refuses when requested SB_RDONLY differs from an EXISTING live superblock for the same bdev (https://elixir.bootlin.com/linux/v6.6/source/fs/super.c). A live ext4 superblock kobject (`/sys/fs/ext4/sdd`) existed with ZERO holders in any `/proc/*/mountinfo` — attributed to Docker Desktop's boot-time mount in an unreachable mount namespace. A plain (rw) mount reused that superblock successfully. The rw mount was subsequently cleanly unmounted; the volume is idle-attached again.

## 3. The plan under review (ACT-3R)
- **3R-a (safety, DONE):** unmount the accidental rw mount of Docker's data disk; verified unmounted.
- **3R-b (create):** owner, elevated Windows: `diskpart` → `create vdisk file="<PARENT>\m0-halt.vhdx" maximum=8192 type=expandable` — dedicated 8 GiB dynamically-expanding VHDX, parent folder recommended on a physically-different Windows volume if one exists (owner's knowledge), else C:.
  Sources: diskpart command reference (https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/diskpart); "Create vdisk" (https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/gg252579(v=ws.11)).
- **3R-c (attach):** `wsl --mount --vhd <path> --bare` (no auto-mount; lands as a new /dev/sdX in the VM).
  Sources: Microsoft Learn "Mount a Linux disk in WSL 2" (https://learn.microsoft.com/en-us/windows/wsl/wsl-mount-disk; raw: https://github.com/MicrosoftDocs/WSL/blob/main/WSL/wsl2-mount-disk.md); `--vhd`+`--bare` usage in the wild (https://superuser.com/questions/1905838).
- **3R-d (format/mount):** STOP-gate on `lsblk` (human verifies which disk is the new 8G empty one) → `mkfs.ext4 -L m0-halt /dev/sdX` (whole-disk, no partition table) → `mkdir -p /var/lib/m0-broker-halt` → mount by new UUID → verify `st_dev` of mountpoint ≠ `st_dev` of `/`.
- **Durability:** documented that the ATTACHMENT does not survive host reboot or `wsl --shutdown` (contents do); after restart, owner re-runs `wsl --mount --vhd …` + `sudo mount …`; until boot-automation is scripted, the broker fail-closes between restart and remount (by design). Boot automation later: Windows scheduled task + `/etc/wsl.conf [fstab] fstab=true` + fstab line, or systemd unit.

## 4. Questions for the council
Q1. **Evidence chain:** Is the attribution "`/dev/sdd` = Docker Desktop's live data disk, therefore must NOT back the halt mirror" sound from the stated evidence (size match, write-timestamp correlation, layout match, sysfs vendor)? What cheap, non-destructive test would make it conclusive?
Q2. **Mechanics:** On WSL 2.6.3.1, is diskpart `create vdisk type=expandable` + `wsl --mount --vhd --bare` + whole-disk (partitionless) ext4 + mount-by-UUID a sound provisioning path? Known pitfalls: `/dev/sdX` letter drift across boots, `--bare` vs `--name` behavior, dynamically-expanding VHDX on ext4-under-ext4 performance/corruption risk, alignment, TRIM/discard semantics — cite sources for each concern you raise.
Q3. **Threat model fit:** The halt mirror exists to survive corruption/compromise of the root VHDX and to fail-closed when absent. Given the backup VHDX file lives on a Windows volume (C: or D:) as an ordinary NTFS file: (a) does a same-physical-disk placement violate the protocol's "REAL separate volume" intent? (b) what residual risks remain (Windows-side deletion/corruption, Docker Desktop lifecycle, WSL servicing updates) and which are material enough to change placement or add controls?
Q4. **Durability gap:** Attach is not persistent across reboot. The run book accepts fail-closed-until-manual-remount as the interim posture, with boot automation as a post-phase-1 owner option. Is that acceptable, or does the halt semantics (evidence must be findable after an unplanned restart during a live run) require automation BEFORE phase 1? Recommend the most robust automation shape for a single-user box (scheduled task + wsl.exe --mount ordering vs .wslconfig auto-mount vs systemd on-connect), with sources.
Q5. **Missed risks:** anything materially wrong or missing in ACT-3R as specified — including the STOP-gate design (lsblk identity check before mkfs), and whether the mkfs target should instead be a GPT+single-partition disk to reduce wrong-disk risk.

Rules of evidence for your answer: cite an external source (URL + what it states) for every claim about WSL/mount/disk/VHDX behavior; label anything from experience as unlabeled judgment. Do not propose in-place "fixes" to the Docker Desktop installation. Do not redesign the broker; the halt-mirror requirement itself is protocol-ruled.

## 5. Verdict format (required)
- `VALIDATED` | `VALIDATED-WITH-CONDITIONS` | `REJECTED`, per question Q1–Q5.
- For every non-validation: the specific defect, the source supporting your objection, and a concrete replacement instruction in owner-pasteable form.
- Conditions list (if any) phrased as: "Before ACT 3R-<step>, owner must …".
