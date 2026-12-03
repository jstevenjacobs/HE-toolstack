Rev-21 is protocol-only, so the runner carries forward. The companion proposal is about the runner, and the owner asked it be reviewed, so I'll read it and check its cited lines against the runner at this pin.

The proposal cites specific runner line numbers, so I'll verify them against the pinned runner before judging the design.

Council position: Claude (advisor, runner scope), rev-21, pin 056c38d4c633f994db6080f7323223afd2fdb12b

Scope. I read the rev-21 protocol text only through the rev-20 pin I already reviewed. Rev-21 is protocol-only and the runner is byte-identical to the pinned tree, so my runner-scope ACCEPT carries forward. The protocol's (d') procedure still depends on a reference channel the council can read, and the protocol only names an owner-transcribed record as the fallback. That is a process requirement, not something the runner can satisfy.

I also read the companion proposal and checked its anchors against the runner at this pin. The proposal fails that check.

Companion proposal: REJECT as drafted. Its premise is right: the runner never persists the pushed evidence SHA, and the runner signs nothing. But the anchors don't match the pinned file.

Cited constants don't exist. The proposal cites LEDGER_FILE (L36) and STATE_FILE (L44) pointing to journal.jsonl and state.json. The runner defines neither. Its durable state is per-request files under state/, records/, refusals/, and usage/. There is no journal.jsonl anywhere in the file.
Cited functions don't exist. _record() (L549–557), _pub_stage (L1138–1157), and _publish_wave (L1284–1316) are not in the runner. Publication happens inline in run_pass. Its commit message is broker(<branch>): <n> records <ts>, which matches the proposal's description of the commit step but not its line numbers or function names.
Claims about existing behavior are false. The proposal says each decision record carries a SHA-256 digest and that a push failure appends a publication-failed journal row. Neither is true. A push failure logs evidence publication FAILED and returns 3, and no journal row is written.
The signing key is misdescribed. The proposal says the wave-close digest is signed "by the HOST-held key already used for plan signatures." Plan signatures are made by the owner's key and verified against allowed_signers. The broker holds no signing key today. This is a new trust anchor, and the proposal doesn't say who holds the private key, who pins the verification key, or where the signed digest is published for the council to fetch.
"Exactly two additions" understates the change. Adding a journal file, a row schema, a wave-close signer, and new tests is more than two additions. It also reopens byte-identity for every carrier.

The footer says the anchors were verified at 132c92a6. The file I checked at 056c38d4 does not contain them, so the claim doesn't hold.

What's needed before a vote. Redraft the proposal against the actual pinned runner. Each cited line should come from a mechanical extraction at the pin, not from memory. Specify the signing key's holder, its pinning, and the publication path for the signed wave-close digest. Then list the true additions. A redraft can be reviewed in the normal way.

Vote on rev-21: runner-scope ACCEPT carried. The companion proposal is not reviewable as written.
