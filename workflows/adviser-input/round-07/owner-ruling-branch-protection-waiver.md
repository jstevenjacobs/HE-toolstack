# Owner ruling (2026-12-06) — GitHub branch protection WAIVED by owner authority

Verbatim owner utterance:

> "branch protection will not be availible.  remove the requirment"

## Scope
GitHub branch protection is not available for these repositories on the owner's
plan. Every pinned-protocol requirement for it is removed by owner authority:
- §3.5 anti-rewrite clause "force-push disabled via branch protection" (line 732);
- §3.5 protection contract applied to `evidence-m0-exports` (lines 494, 673);
- public retention repository SAME-protection clause (line 518, same grounds);
- `m0-broker-setup.sh` line 214 manual act 2 ("enable branch protection on the
  evidence repo") — an echo of an owner web act, not an API call in the script; the
  owner does not perform it; no script change (change allow-list respected);
- §3.5 verification item "branch protection enabled" -> N/A.

## NOT waived
`evidence-m0-exports` creation; broker deploy key as sole broker write credential +
key-removal-while-off; §3.6 leg (d) independent council reconciliation of every
broker evidence commit; rev-24 rule that binding digests are owner-stated and a
branch-resident file never self-authenticates.

## Residual risk — disclosed, accepted by owner
Without server-side protection a write-capable credential (broker deploy key; or the
owner-accepted PAT per rev-20 ruling (d)) could technically rewrite branch history,
and GitHub server timestamps follow rewrites. Provenance defense shifts to leg (d)
reconciliation (rewritten/foreign commits surface as journal-mismatch anomalies =
FAILED gate), append-only convention, owner-stated digests. Disclosed weakening of
the §3.5 anti-rewrite guarantee — recorded, not papered over.

## Integration plan
Review pin stays byte-untouched. Protocol text amended at integration (rev-27 if
this cycle produces changes, else the post-ACCEPT integration commit), citing this
artifact + ledger row DP-W0-branch-protection-waiver. Advisers should read §3.5's
protection clauses AS AMENDED by this ruling.

Mechanically re-verified 2026-12-06 before filing: the quoted protocol lines exist
in the pinned blob at 9edc2342; gen26 + claim table + rev-26 dispatch (36f5b47d,
d2dc3c42) contain no branch-protection claim (git grep clean); QA suite has no
GitHub protection-API check; evidence repo is branchless (gh api, read-only) — no
protection was ever configured, so nothing must be unwound.
