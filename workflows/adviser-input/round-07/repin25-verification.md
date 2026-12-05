# Re-pin-25 — mechanical verification of council replies (author, 2026-12-04)

Every claim in the three replies (archived verbatim: `reply-grok-protocol-repin25.md`,
`reply-chatgpt-protocol-repin25.md`, `reply-claude-protocol-repin25.md`) re-derived from the pinned bytes
(`git show 796e1beee81ccd389555df58367c477e6255639e:<path>`, raw-URL fetches, pinned-log recounts) plus one live-git
experiment for the pushurl claim and one pathlib-source reading for the EACCES claim. Nothing accepted or rejected on prose.

## Shared evidence claims (both voting advisers) — ALL CONFIRMED

| Claim | Verification | Result |
|---|---|---|
| Protocol changed at `796e1bee…`; setup/revoke/gates unchanged vs `132c92a6…` | blob compare at both pins | ✅ trio byte-identical (`bd2854dd…`, `cd3d625a…`, `217d8afa…`) |
| §3.8 architecture slice unchanged | gen25 fail-loud assert of slice digest at both pins | ✅ `c91a5b83e83c4235…` |
| Runner+tests changed under allow-list; generator `de45fd38…` at code pin; table `8e34ecff…` at `2398396` | `git ls-tree`/`git hash-object` | ✅ (dispatch-time audit, re-run at HEAD: `--check` PASS) |
| Test log 120 PASS / 0 FAIL / 0 SKIP; 13 P0-45 lines; gates 27/0 | recount of pinned `rev25_test_atpin.log` + `rev25_gates_atpin.log` | ✅ (my initial prose grep FAIL=5/SKIP=2 was the known label false-positive class: "FAIL-COUNT: 0"-style summary lines) |
| 14 raw URLs HTTP-200 byte-equal | dispatch-time audit vs `git show <pin>:<path>` | ✅ 14/14 |

## ChatGPT voting findings (ACCEPT-WITH-CHANGES)

**P1-1 manifest nested span schema ≠ protocol — REAL.**
Protocol §3.6(d') 5(a) at pin: `span` **"(object: commits/first/last)"** (`workflows/m0-interview-protocol.md`, manifest
key list, rev-25 amendment clause). Runner `export_wave` writes `"span": index["span"]` (runner L1567); the span object is
built from keys `commit_count`, `first_commit`, `last_commit`, `first_date`, `last_date` (runner index construction ~L1508–1516).
Top-level 11-key list matches; the nested descriptor is stale rev-24 prose. Test `P0-45d` (test_broker_p0.py L467–486)
asserts top-level subset + `span["commit_count"]==1` — pins the *implementation*, so it cannot catch the protocol
mismatch (ChatGPT's characterization exact). Cited lines accurate: protocol ~590–595 window holds the 5(a) manifest
clause; runner export block 1540–1572.

**P1-2 manifest publication not atomic no-clobber + post-tar failure escapes — REAL.**
`durable_write` (runner L220–235) ends `os.replace(tmp, path)` (L234) — the rev-24 replace semantics ChatGPT flagged
survive for the manifest only. Pre-check (runner L1398–1402) catches only pre-existing manifests. Manifest write at
L1572 sits **outside** the try/except (handler closes at L1562), so a post-publication manifest failure escapes:
tar final-name already linked (L1545), manifest missing, exit 1 traceback. Next run refuses on the existing tar
(L1398–1402) → the pair cannot be completed in that directory through the sanctioned path.
Both sub-claims mechanically confirmed.

**P1-3 §3.1 gate checks fetch URL, push honors `pushurl` — REAL (live-git experiment).**
Protocol §3.1 (pin L157) mandates `git -C /opt/m0-broker/evidence remote get-url origin`; runner publishes
`git push origin <branch>` (L1308). Experiment (scratch `gitpushurl-test/`): repo with `origin` fetch=A.git,
`remote.origin.pushurl`=B.git → `git push origin` landed the commit in **B** while `get-url origin` still reported A.
`git remote get-url --push --all origin` exits 0 and enumerated **both** URLs when two pushurls exist
(`--push` alone shows only the first — the `--all` flag is load-bearing; the proposed repair works as written).

**P1-4 merge-handling overstates the exporter — REAL.**
Protocol body (pin L664–668): an interval containing merge commits "gets its touched-file set from the mapping, not from
`git show` diff enumeration." The runner's `export_wave` (def L1328) builds the touched-path union exclusively from
`git show --name-status` per commit (L1414); **no** `git log -1 --format=%H <pin> -- <path>` call exists anywhere in
`export_wave` (grep of the whole function region: zero hits). The net-diff check then halts on any path outside the union
(L1436, "not in the per-commit union") — fail-closed as ChatGPT said, a merge-hole path makes a valid interval
unexportable ⇒ UNPROVEN, but the protocol claims a mapping the code never runs.

**P2-1 `--branch` unused by export — REAL.** `--branch` defined at CLI (L255 region); the only other "branch" tokens in
`export_wave` are prose comments — `export_wave` never reads `a.branch` nor checks HEAD membership.

**P2-2 provenance of the at-pin run — claim accurate; now independently closed.** The header's mechanical method
(`git log -1 --format=%H -- …rev25_test_atpin.header`) resolves to the artifact commit `796e1bee`, not the intermediate
run pin `701733e3`. I verified what the header asserts: `git diff --stat 701733e3 796e1bee -- runner tests` is **empty** —
runner/test blobs are byte-equal at both commits, so the run exercised exactly the pin's bytes. Rev-25 provenance is
sound; the header *convention* is the defect (fix forward: record the suite-code-pin as literal 40-hex in future headers).

**P2-3 ledger ruling (b) key list ≠ actual schema — REAL.** Ledger row `DP-W0-rev25-owner-rulings` describes (b) with
keys `suffix/commits/captures/closed_at` (plus checkpoint/export_sha256/note); the runner emits
`checkpoint, head, exported_at, export_name, export_sha256, export_bytes, span{…}, record_count, refusal_count, file_count, note`
— no `suffix`, no top-level `commits`/`captures`/`closed_at`. Ledger rows are append-only (hard rule), so reconciliation
must be a new row, not an edit.

## Grok voting ACCEPT (paper) — cited evidence all confirmed

os.link publication "refuse-on-exists (L1545)" ✅ (L1545 exact). Exit-2 contract "tmp=None… guarded unlink (L1520, L1557)"
✅ (L1520 `tmp = None` before `try:` L1521; L1557 `if tmp is not None:` in handler). §3.8 carry, suite counts, trio
identity, additive scope: ✅ rows above. Note: "real manifest keys" claim is accurate at top level but Grok did not
exercise the nested-span descriptor that became ChatGPT P1-1 — recorded, vote stands as given.

## Claude advisor (runner scope, non-voting) — all four items confirmed

1. **Pre-check unguarded (their fix-(c) extension): REAL.** The `(out_res / nm).exists()` loop (L1398–1402) and the
   `.part` check (L1403) run **before** any try (the write try starts at L1521). Python 3.13 `pathlib` verified from
   source: `Path.exists` re-raises any OSError whose errno ∉ `_IGNORED_ERRNOS = (ENOENT, ENOTDIR, EBADF, ELOOP)` —
   EACCES re-raises → exit 1 traceback, the exact class owner ruling fixed for tmp=None. (Live EACCES repro not
   possible as root; mechanism proven from source.)
2. **Post-publish failure misreports "no artifact written": REAL.** After `os.link` L1545 + `tmp = None` L1547, a
   fsync/`_sync_dir_chain` OSError (L1548–1550) hits the handler → `halt("export write failed: …")` prints
   "…— no artifact written" (halt() L1357) while the final tar **is** on disk.
3. **Manifest write outside every try: REAL** — same bytes as ChatGPT P1-2 second half (L1572, outside try).
4. Fixes 1 & 2 (rev-24 required) "satisfied for the cases they name": agreed per L1541–1547 / L1520–1521, L1551–1561.

## TALLY

Voting: **Grok ACCEPT · ChatGPT ACCEPT-WITH-CHANGES ⇒ 1/2. Gate NOT met. rev-25 NOT operative; Wave 0 cutover remains blocked.**
Claude: ACCEPT-WITH-CHANGES, recorded non-voting. Owner ruling (b) executed only partially last cycle: top-level keys
were amended to the real schema but the nested `span` descriptor kept stale rev-24 prose — which is exactly what
ChatGPT P1-1 caught. Ruling questions for rev-26: `workflows/owner-ruling-questions-rev26.md`. Ledger: `DP-W0-repin25-result`.
