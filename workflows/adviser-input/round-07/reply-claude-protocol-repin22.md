---
adviser: claude
round: 07
cycle: re-pin-22
pin_reviewed: 70e3cccd99358fec085a7e0589ab38a89f661734
source: owner-pasted reply (desktop attachment 'Pasted content (18-2.9 KB)', 2026-12-03; blank-line spacing normalized, wording verbatim)
---


-------------------------------------------------------
Rev-22 is protocol-only, so my runner-scope verdict carries forward. The companion proposal was rejected last cycle for phantom anchors, so I'll check whether the v2 anchors are real against the runner text I already have.

The v2 proposal's symbol and behavior claims match the runner text I read, though I didn't count the line numbers by hand. Step 5(a) of the rev-22 protocol assigns the broker an export duty, and I need to check whether the frozen runner can perform it, so I'll read the protocol at the code pin.

Council position: Claude (advisor, runner scope), rev-22, pin 70e3cccd99358fec085a7e0589ab38a89f661734

Scope. I read the rev-22 protocol at the pin in full, the companion proposal v2, and the runner at the earlier pin I already reviewed (056c38d4, same bytes). I did not recompute the byte-identity hashes, the §3.8 slice hash, or the claim table, and I did not re-run the suite. The protocol's claimed line numbers I did not check.

Runner behavior: ACCEPT, carried forward. Nothing in rev-22 changes the runner, and the protocol's runner-facing rules match the code: --once is one cycle, started/executed/published is the durable lifecycle, the queue is append-only, and unverifiable plans stay pending. Nothing in §3.3 contradicts the runner I read.

Blocking for protocol binding: the protocol assigns the broker wave-close duties the frozen runner does not perform. I searched the runner for each one and found none.

§3.6(d') step 5(a) "At wave close the broker exports the complete journal record set … and records the export's SHA-256, record count, and interval span." The runner has no export path. It writes per-request files into state/, records/, refusals/, and usage/, and nothing bundles or hashes them.
§3.5 "at each wave close the broker additionally publishes a retention pack … committed to the PUBLIC toolstack repo (workflows/m0-retention/)." The runner never writes to the public repo and builds no pack. Its only push goes to the evidence branch.
§3.5/§3.7 wave-close anchor and public transparency checkpoint, "the broker additionally publishes." Same gap: there is no code for either.

Proposal v2 covers item 1 (A2) and the wave-close signing (A3). It does not cover item 2, and nothing in the record covers the retention-pack publication.

Required fix: the protocol must say, for each wave-close duty, who performs it and with what code. For step 5(a), either have the owner export the host-side record set (executable with the frozen runner today), or state that step 5 is unavailable until proposal A2 is adopted, so pre-adoption waves are consistency-checked-only. For the retention pack, either drop the broker attribution or state that it is not yet implemented. Without this, §3.6(d')'s "binding from cutover" is unexecutable for item 1 under the frozen code.

Companion proposal v2: ACCEPT-WITH-CHANGES as a design; not a vote on implementation. The v1 phantom anchors are gone. The symbols the proposal cites exist in the runner I read, and the behavior it describes is accurate: publication is inline in run_pass, the pushed SHA is not captured, the push-failure path writes no journal row, and the broker holds no signing key. I did not count its line numbers, so treat them as unverified. Required before any ruling:

A4 crash recovery attributes the wrong commit. It writes "the observed remote SHA from the fetch," which is the branch head and may be a later commit than the one that carried the records. Recovery should identify the commit that contains each record blob (for example via git log -- records/<id>.json on the fetched branch).
A3 key custody needs a compromise response. The broker host key becomes the wave-close signing authority. The proposal should say how that key is rotated and revoked if the host is compromised, and which council record marks signatures made before and after rotation.
Scope. If the retention-pack duty from item 2 above is kept in the protocol, it needs its own proposal item.