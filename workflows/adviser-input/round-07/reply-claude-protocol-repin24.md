# Claude (advisor, runner scope) — reply re-pin-24 (rev-24 CODE cycle) — ACCEPT-WITH-CHANGES (2 required changes + 3 non-blocking)

> Received verbatim via owner paste 2026-12-04. Archived bytes below are exactly as received.

Claude:
-------------------------------------------------------
Council position: Claude (advisor, runner scope), rev-24, code pin 5a404cb7b590ba59c66420caf505dd4870e8b673

Scope. I read the pasted runner in full, including export_wave and the CLI wiring. I reviewed it as text and did not fetch the pinned file. The rest of the runner matches the version I reviewed earlier, and the only addition is export_wave and its flags. I did not check the removed-line diff against 132c92a6 myself, the test suite, or the claim table.

What export_wave gets right

Read-only. It uses rev-parse, merge-base, rev-list, show, and diff. It never calls push, ssh-keygen, or any signing function, and it makes no network calls of its own.
Fail-closed on the enumerated conditions. Each of these halts with exit 2 and writes nothing: checkpoint not an ancestor of head, empty interval, a missing durable record, durable-store bytes differing from the branch, a deleted evidence path, a net-diff path absent from the per-commit union, and an output path inside either store.
Deterministic members. The tar uses fixed member order (index first, then evidence paths sorted, then interval files in commit order). TarInfo defaults give fixed mtime, owner, and mode. So the same inputs produce the same bundle bytes on the same tooling.

Required changes

The "refuses to overwrite" claim is false. The docstring and the rev-24 claim say export_wave refuses to overwrite an existing output path. The code does not check. os.replace(tmp, final) silently replaces an existing bundle, and durable_write silently replaces the manifest. An owner who reruns the export over an earlier one can change the digest the dispatch already cites. Fix: check for final and the manifest path before writing, and create them exclusively (for example os.open with O_CREAT|O_EXCL, or os.link from the temp file). Add a P0-45 leg that pre-creates the output and asserts refusal with no bytes changed.
A mkdir failure produces an uncaught error, not exit 2. out_res.mkdir(...) runs inside the try. If it raises OSError, the handler reaches tmp.unlink(), but tmp was never assigned, so Python raises UnboundLocalError. That escapes the except OSError, and the process exits 1 with a traceback instead of the promised EXPORT-REFUSED and exit 2. Assign tmp before the try, or guard the unlink with tmp is not None.

Non-blocking

Digest reproducibility depends on the local xz library. Two hosts with different liblzma versions can produce different compressed bytes from identical inputs. The council should recompute the digest from the delivered file, not by re-running the export on another host. The protocol should say that.
commits.index(sha) is quadratic over the interval. It's harmless for realistic wave sizes, but a dict keyed by SHA would be cleaner.
Merge commits contribute no name-status lines under git show. The net-diff check catches any path that a merge introduces, so this fails closed. The protocol should state that merge commits are covered only through the net-diff check.

Vote. Runner scope: ACCEPT-WITH-CHANGES. The core design is sound and read-only, and the fail-closed conditions are implemented. The overwrite gap in item 1 contradicts a stated claim and can change a cited digest after the fact, so it must be fixed before any wave relies on the export. The UnboundLocalError in item 2 must also be fixed, since the stated refusal behavior is wrong. With those two changes and the P0-45 legs for them, I'd move to ACCEPT for runner scope.