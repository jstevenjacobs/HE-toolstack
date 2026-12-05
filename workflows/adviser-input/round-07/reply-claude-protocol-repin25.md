# Claude — reply re-pin-25 (rev-25 CODE cycle) — ACCEPT-WITH-CHANGES (advisor, runner scope, NON-VOTING; 1 required-class extension + 2 contract breaks)

> Received verbatim via owner paste 2026-12-04. Archived bytes below are exactly as received.

Council position: Claude (advisor, runner scope), rev-25, pin 796e1beee81ccd389555df58367c477e6255639e

Scope. I read the pasted runner in full. I did not fetch the pinned file, the test suite, or the protocol, so the P0-45 legs and the protocol anchors are unverified by me.

Required fix 1 (no-clobber publication): satisfied. The up-front checks refuse a pre-existing final tar, a pre-existing manifest, or a torn .wave-export.part before any work. The publish step is os.link(tmp, final) inside the try. A FileExistsError is an OSError, so it lands in the handler, which unlinks the partial and returns 2 without touching the existing file. The .part is unlinked only after a successful link, so a crash between link and unlink leaves both names, and the next run refuses on the existing final.

Required fix 2 (UnboundLocalError): satisfied for the path it covers. tmp = None is set before the try, and the handler unlinks only if tmp is not None. A failure in mkdir therefore returns exit 2 with EXPORT-REFUSED.

Required, same class as fix 2: the pre-check is outside any guard. The (out_res / nm).exists() checks run before the try. Path.exists() re-raises errors other than "not found" (for example EACCES on the output directory), so a permission failure there exits 1 with a traceback. That is the exact failure class fix 2 was meant to close. Wrap the pre-checks and return the named refusal with exit 2.

Two more defects that break the stated contract (not in your list, but the same family):

Post-publication failures report "no artifact written." After os.link and tmp.unlink(), tmp is None. If the subsequent fsync or _sync_dir_chain raises, the handler returns 2 with "no artifact written," but the tar is already published under its final name. The message should say the tar was published, and the owner should be told the manifest is missing.

The manifest write is outside every try. durable_write for the manifest can raise OSError, which escapes as a traceback and exit 1. The same published-tar-without-manifest state results. Wrap it and report the partial state explicitly.

Vote: ACCEPT-WITH-CHANGES. Both required fixes are implemented correctly for the cases they name. Fix (c) is a required small change, and items 1 and 2 are required so the runner's refusal messages match what actually happens. I'd restate ACCEPT for runner scope once the pre-check guard and the post-publish reporting are in place and covered by a test.
