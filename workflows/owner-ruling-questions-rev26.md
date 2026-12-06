# Owner ruling questions — re-pin-25 result → rev-26 (2026-12-04)

Re-pin-25 closed **1/2** (Grok ACCEPT; ChatGPT ACCEPT-WITH-CHANGES; Claude advisor AWC non-voting). All findings
mechanically re-verified against pin `796e1beee81ccd389555df58367c477e6255639e` — see
`workflows/adviser-input/round-07/repin25-verification.md`. Same procedure as rev-23→24 / rev-24→25: the owner rules
on each item below, then rev-26 executes the rulings.

## Q1 — ChatGPT P1-1 + ledger row (b): span descriptor (protocol-text repair; owner ruling (b) was executed only partially)

5(a) at the pin says `span` is `(object: commits/first/last)` but the runner emits
`{commit_count, first_commit, last_commit, first_date, last_date}` (top-level 11 keys match ruling (b)'s §3.6(d')
amendment; only the nested descriptor kept stale rev-24 prose).
**Ruling options:** (a) amend the descriptor to the emitted key set (minimal text fix; consistent with ruling (b)
"schema IS the implemented schema"); or (b) change the runner to emit `commits/first/last` and amend P0-45d.
Related: the `DP-W0-rev25-owner-rulings` ledger row's own key list (`suffix/commits/captures/closed_at`) never
matched the emitted schema either — rows are append-only, so the ruling should authorize a **reconciliation row**
stating the final schema once and for all.

## Q2 — ChatGPT P1-2 + Claude items 2–3: manifest publication atomicity + partial-state contract

Manifest lands via `durable_write`/`os.replace` (runner L234) — not no-clobber — and the call sits outside the
try (L1572): a post-tar failure ⇒ exit 1 traceback with the tar published and no manifest, and the next run refuses
on the existing tar (pair unrecoverable in-directory).
**Proposed repair (needs your ruling):** publish the manifest via the same `os.link` no-clobber arm inside the try;
on post-tar failure, EXIT 2 naming the published tar + missing manifest ("partial state" contract). Then: does the
sanctioned recovery path become "re-export into a fresh --export-out directory" (protocol should say so in 5(c)/5(d)),
and do we want a P0-45 leg that simulates manifest-write failure (e.g. chmod the dir after tar publication)?

## Q3 — ChatGPT P1-3: §3.1 remote gate must verify the PUSH destination

Verified live: with `remote.origin.pushurl` set, `get-url origin` shows the fetch URL while `git push origin`
goes elsewhere. §3.1's executable gate (owner ruling of rev-25) is necessary but not sufficient.
**Proposed repair:** gate becomes two executable checks — fetch: `git remote get-url origin` AND push:
`git remote get-url --push --all origin` (live-tested: exits 0, enumerates ALL push URLs when several are
configured; `--push` alone shows only the first — `--all` is load-bearing) — both compared to the canonical repo.
Same canonical string must equal the `--state-dir`-repo push target? (Propose yes: one canonical string, both checks.)

## Q4 — ChatGPT P1-4: merge-handling claim vs implementation

Protocol body (L664–668) says merge-containing intervals get touched-file sets from the 5(d') per-file
`git log -1 --format=%H <pin> -- <path>` mapping; the exporter never calls `git log` per-file — union is
`git show --name-status` only, and a merge-hole path fail-closes the whole export (UNPROVEN). ChatGPT's two-way
ruling: implement the mapping + merge fixture, OR state plainly that merge-containing intervals are
**unexportable ⇒ UNPROVEN** (honest, zero code, consistent with fail-closed philosophy).
**My recommendation:** the honest-text option — wave intervals are linear checkpoint→head chains in practice,
mapping-implementing code + fixture buys nothing until a real merge-containing wave exists; recorded as a
capability caveat with a Wave-3 revisit trigger. Your call.

## Q5 — Claude fix-(c) + contract-message items (runner scope; Claude commits to restate ACCEPT when in)

(a) Wrap the pre-check `exists()` loop (runner L1398–1403) in try/OSError → named refusal exit 2: proven real —
Python 3.13 `Path.exists` re-raises EACCES (ignore-set is ENOENT/ENOTDIR/EBADF/ELOOP only).
(b) Post-publish failure currently prints "no artifact written" while the tar IS published (halt() L1357 wording;
L1548–1550 inside try). Repair: distinguish published-tar/missing-manifest in the refusal message.
Both small; one P0-45 leg covers the EACCES-style pre-check guard if you want it (chmod-based leg can't run as
root — same disclosure class as the old chmod-000 SKIP; propose: leg asserts the guarded code path via a
non-existent-parent path EPERM-free variant, or we disclose non-coverage like the chmod case). Your call on the leg.

## Q6 — ChatGPT P2-1: `--branch` unused by export

Options: (a) enforce (export refuses if HEAD not on `--branch`; needs a `merge-base --is-ancestor HEAD branch` style check),
(b) document the flag as advisory for export mode in §8. **Recommend (b)+note**: council's 5(e) independent
reconciliation already checks the branch; a runner-side check adds a second canonicalization surface for no new
protection (the export anchors on explicit checkpoint/head SHAs you supply).

## Q7 — ChatGPT P2-2: run-artifact header provenance convention

Verified: runner+test blobs at run pin `701733e3` ARE byte-equal to the code pin, so rev-25's run provenance is
sound — but the header's `git log -1 -- header-file` method resolves to the ARTIFACT commit, not the SUITE CODE
PIN, which is what the header text claims to expose. **Proposed convention change (skill precedent §"Artifact
header discipline"):** headers record `SUITE-CODE-PIN: <full 40-hex>` literally at run time (I know it before
committing; nothing self-referential) while keeping the mechanical method line. Future headers only — rev-25
artifacts stay untouched (immutable digests), reconciliation note lands in the rev-26 dispatch.

## Non-items (no ruling needed)

- Grok ACCEPT at §3.8 recorded; A1/A3/A4 proposal stays unbound per §2a (unchanged).
- §3.8 carry met at this pin; frozen trio byte-identical; suite/gates counts re-derived exact.
- R-4/R-5/R-7 exceptions and DESIGN-REVIEW §10 hard stop untouched, per all three replies.

## Sequence after your rulings (rev-26, per skill)

Q1/Q4/Q6/Q7 = protocol text (+ledger reconciliation row). Q2/Q3/Q5 = runner + tests (P0-45 legs per skill rule
"every repair maps to a named test"; P0-45e-h new legs). Suite + gates LAST over the finished tree; gen26 derived
from committed gen25 (`git show HEAD:scripts/qa/gen_claim_table_repin25.py`), needles re-anchored against
`git show <new-pin>:`, fail-loud; artifacts + table + prompt as child commits of the new code pin; URL audit before
dispatch; 2/2 voting ACCEPT at the same new pin re-opens the Wave 0 gate.
