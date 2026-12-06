Rev-20 is protocol text only, so the runner carries forward. I raised a forgery concern about evidence commits last cycle, and this amendment rewrites §3.2, §3.6(g), and §3.7, so I'll read the protocol at the new pin to see whether the concern is addressed.

Council position: Claude (advisor, runner scope), rev-20, pin 7efe346d5d9c268c060324e410bbd4cb1a859da0

Scope. Rev-20 changes protocol text only, and the runner is byte-identical to the rev-17 pin I reviewed. My runner-scope verdict carries forward. I read the rev-20 protocol at the pin, including §3.2, §3.6(d) and (g), and §3.7. I did not recompute the byte-identity hashes or re-run the suite.

Runner scope: ACCEPT, carried forward. The runner behavior the protocol describes is unchanged.

The forgery concern I raised last cycle is only partly answered. The rev-20 text says a PAT-authored evidence commit "lacks a journal match and surfaces as an anomaly" under §3.6(d). That depends on three things the protocol doesn't establish.

Where the journal lives. §3.3 puts the broker's durable ledger outside the evidence repo, on the host. The protocol never says how the council gets that content. Without it, the council can't reconcile anything.
Whether the reference channel is independent of the PAT. The PAT has write on the evidence repo and on the main repo. §3.5's public retention pack is committed to the main repo, so a pack written through the PAT is writable by the same credential. Any digest the council reads from the retention pack or the evidence branch could be forged along with the commit.
Whether records are authenticated. The runner signs nothing. It pushes records as commits under the broker identity, and commit authors are plain text the PAT can set. §3.7 rejects embedded commit signatures, which was reasonable when the container had no write path. Under ruling (d) it no longer holds.

So §3.6(d) as written detects forgery only if the council has an independent journal reference. The protocol doesn't provide one.

What fixing this would take.

The protocol should name the independent channel for each wave close. Options include a broker-signed record set verified against a key the container can't read, or an owner-held hash of each wave record recorded outside GitHub. Either would let the council check content against something the PAT can't write.
Closing the gap in the code would mean having the runner sign each record with a host-held key. That is a script change, and ruling (d) excluded script changes. The council would need to rule on it explicitly.

Vote. Runner-scope ACCEPT for rev-20, on the condition that the council treats §3.6(d) as unproven until a non-PAT-writable reference channel is specified. I don't consider the protocol sound on evidence forgery until that is done, but the defect is in the protocol's detection design, not in the runner's execution path.
