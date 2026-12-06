# ChatGPT — reply re-pin-25 (rev-25 CODE cycle) — ACCEPT-WITH-CHANGES (voting; Wave 0 blocked; 4 P1 + 3 P2)

> Received verbatim via owner paste 2026-12-04. Archived bytes below are exactly as received.

I'll treat this as the rev-25 independent voting review, not as an endorsement of the dispatch's own claim table. The central questions are whether the pinned runner actually fixes the rev-24 defects, whether the protocol now accurately specifies the implementation, and whether the evidence supports a second voting ACCEPT. I'll distinguish source inspection from test execution; I won't treat the committed PASS logs as a fresh test run.

The rev-25 source does appear to address the two specific rev-24 runner defects at the code level:
- The tar is published with os.link(tmp, final), rather than replacement, so an existing tar name causes publication to fail.
- tmp is initialized to None, and cleanup checks it before unlinking, addressing the pre-assignment UnboundLocalError path.

However, I've found an important qualification to the no-clobber claim: the sidecar manifest is still written through durable_write(), which uses os.replace(). The initial existence check catches an already-present manifest, but that check does not itself prevent a manifest created after the check from being replaced. I'm checking the surrounding publication and recovery behavior before deciding whether this is a new blocker or a narrower implementation caveat.

Two additional discrepancies are now confirmed:

1. The manifest's nested span schema is not what the protocol says. The protocol specifies span as commits/first/last; the runner actually emits commit_count, first_commit, last_commit, first_date, and last_date. The new schema test checks commit_count, so it confirms the implementation's shape—not the protocol's stated shape. This means the rev-24 manifest-schema blocker is not fully closed.

2. The no-clobber fix is incomplete for the manifest. The tar's os.link publication is no-clobber, but durable_write() still replaces the manifest destination with os.replace(). The new test only checks a manifest that exists before the run; it does not test a manifest appearing between the pre-check and publication.

### Voting verdict

ACCEPT-WITH-CHANGES

Wave 0 remains blocked. I cannot provide the second voting ACCEPT at rev-25. The two defects already identified remain blocking, and the remote-equality gate has a further gap. The merge-handling claim also does not match the runner implementation.

### Pin and evidence verification

I independently fetched the pinned artifacts and checked the following:

| Claim | Result |
| --- | --- |
| Protocol is changed at code pin 796e1be… | Verified |
| Setup script unchanged from 132c92a… | Verified |
| Revoke script unchanged | Verified |
| Gates script unchanged | Verified |
| §3.8 architecture slice unchanged | Verified |
| Runner and test suite changed under the revised allow-list | Verified |
| Generator blob de45fd… at code pin | Verified |
| Claim-table blob 8e34ec… at the specified claim-table commit | Verified |
| Test log | 120 PASS, 0 FAIL, 0 SKIP; 13 P0-45 PASS lines |
| Gates log | TOTAL 27, FAILS 0 |

The exact artifacts are available at the rev-25 code pin, claim table, test log, and gates log.

These are source and committed-artifact checks. I did not execute the generator, test suite, or gates locally. The PASS counts above are my recount of the committed log, not a fresh run.

### Remaining blocking findings

**P1 — Manifest schema is still inconsistent**

As noted above, the protocol describes span as an object containing commits, first, and last. The runner actually emits:
- commit_count
- first_commit
- last_commit
- first_date
- last_date

The test at test_broker_p0.py, lines 467–483 checks that the required top-level keys are a subset of the manifest keys. It does not enforce an exact key set, and its nested-span assertion checks commit_count, not the protocol's stated commits/first/last structure.

The generator anchors the protocol wording; it does not independently establish that the nested manifest schema matches the runner.

Required repair: make the protocol describe the actual nested schema, or change the runner to emit the documented schema. Change the test to assert exact top-level and nested key sets, and validate the values of all span fields.

Relevant source: protocol §3.6(d'), lines 590–595 and runner, lines 1509–1572.

**P1 — Manifest publication is not atomic no-clobber**

The tar publication is correctly protected by os.link(). The manifest is not: it is passed to durable_write(), which uses os.replace().

That leaves two problems:
1. A manifest created after the initial existence check can still be replaced.
2. If manifest writing fails after the tar has been published, the function does not catch that failure. It can exit with an unhandled exception and leave a final tar without its required sidecar manifest. A subsequent run refuses the existing tar, so the normal retry path cannot complete the pair in that directory.

The current P0-45 manifest test checks a manifest that exists before execution. It does not exercise the check-to-publication race or failure after tar publication.

Required repair: publish the manifest with an atomic no-clobber operation as well, and define/test recovery when tar publication succeeds but manifest publication fails. The documented command contract should not promise only exit 0/2 if a manifest-write failure can escape as exit 1.

Relevant source: runner durable_write(), lines 220–235, tar and manifest publication, lines 1540–1572.

**P1 — The evidence-remote equality check does not necessarily verify the push destination**

The new check is executable, which is an improvement over rev-24:

    git -C /opt/m0-broker/evidence remote get-url origin

But the runner publishes with:

    git push origin <branch>

Git supports a separate remote.origin.pushurl. In that configuration, git remote get-url origin reports the fetch URL, while git push origin can send to a distinct push URL. The check can therefore pass against the expected repository while the broker pushes somewhere else.

The protocol's statement that origin is the sole record of where the broker would push is not universally true.

Required repair: verify the effective push destination, not just the fetch URL. For example, inspect all results from:

    git -C /opt/m0-broker/evidence remote get-url --push --all origin

Compare every returned push URL with the canonical repository in the dispatch. Also check the fetch URL if the protocol requires fetch and push to use the same repository.

Relevant source: protocol §3.1 and runner publication code.

**P1 — Merge-commit handling described in the protocol is not implemented by the exporter**

The protocol says that merge-containing intervals obtain their touched-file set from the per-file `git log -1 --format=%H <pin> -- <path>` mapping, rather than git show enumeration.

The runner's actual implementation does not perform that per-file mapping. It builds its touched-path union by iterating commits and calling git show --name-status; it then compares that union against the interval's net diff. For paths introduced through a merge but absent from the per-commit union, the net-diff check refuses the export.

That is fail-closed, which is preferable to silently omitting evidence. But it is not the merge-handling behavior the protocol describes. It can make an otherwise valid wave interval unexportable and therefore UNPROVEN.

Required repair: either implement the stated per-file mapping in the exporter and test it with a merge fixture, or explicitly state that merge-containing intervals are not exportable and must be treated as UNPROVEN. The protocol should not claim that the runner handles them through a mapping it does not execute.

Relevant source: protocol merge caveat and runner path enumeration and net-diff check.

### Non-blocking findings and evidence qualifications

- **P2** — --branch is parsed but unused by export_wave(). The documented command supplies --branch m0-evidence, but the export function does not use a.branch or verify that the supplied HEAD belongs to that branch. The council's independent branch reconciliation may catch a mismatch, but the runner should either enforce the branch relationship or the protocol should explain that the flag has no effect on export selection. Runner CLI and dispatch.
- **P2** — Test execution provenance is an attestation, not a mechanically demonstrated pin. The committed test log has no git log -1 line identifying the intermediate 701733e3… run pin. The header's Git command identifies the commit that added the header file; it does not identify the runner/test blobs used at execution. The header states that the working-tree bytes were committed unchanged, but I cannot independently verify the claimed intermediate-pin equality from the supplied truncated SHA and artifacts.
- **P2** — The owner-rulings ledger entry and the final schema description disagree. The DP-W0-rev25-owner-rulings row describes a different schema (suffix, commits, captures, closed_at, etc.) from the schema actually emitted by the runner and now described in the protocol. The current protocol may be the intended final interpretation, but the audit trail should explicitly reconcile that difference rather than leave the owner-ruling record contradictory. Ledger.

### What I consider closed

The following rev-24 findings are resolved at the source level:
- P1-1, CLI documentation: §8 now documents the actual --export-wave CHECKPOINT HEAD --export-out DIR interface, and correctly acknowledges that the earlier positional subcommand never existed.
- UnboundLocalError: tmp = None before the try and the guarded cleanup address the pre-assignment failure. The new test exercises the regular-file-as-output-directory failure and checks for exit 2 without a traceback.
- P1-3, mixed-state classification: the protocol retains the distinction between no-anchor/no-export and partial evidence states.
- Owner announcement channel: the binding digest/count/span is now explicitly an owner-authored council-channel message, not a transcript row in a credential-writable repository.
- PAT-writable evidence repository residual: the owner override is disclosed honestly; it is not misrepresented as a technical non-writability guarantee.
- §3.8 carry: direct comparison confirms the architecture slice is unchanged from the Round-07 baseline.

### Bottom line

Rev-25 is a meaningful improvement. The CLI documentation is corrected, the tmp failure path is fixed, the tar publication is safer, and the evidence-channel language is more honest.

But the manifest contract is still inaccurate, manifest publication is not fully no-clobber, and the new remote equality check does not necessarily verify the destination used by git push. The merge-handling description also overstates what the exporter implements.

My vote remains ACCEPT-WITH-CHANGES. Wave 0 must not begin cutover acts, destructive operations, or execution under this protocol until these blocking items are repaired and both voting ACCEPTs are recorded at the same pin.
