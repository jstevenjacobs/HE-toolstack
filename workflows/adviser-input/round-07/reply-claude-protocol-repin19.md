Rev-19 changes protocol text only, and the runner is byte-identical to the one I reviewed. Since the amendments could still contradict runner behavior, I'll read the protocol at the pin to check that.

Council position: Claude (advisor, runner scope), rev-19, pin 82e13de52b0ebe9053d493764c73f11ee34b8255

Scope. Rev-19 is protocol text only, and the owner ruling keeps every script byte-identical to 132c92a6. I read the protocol at the pin in full. The byte-identity of the scripts and the §3.8 slice hash are the generator's assertions, which I did not recompute. I did not re-run the suite.

Runner scope: ACCEPT, carried forward. I found no contradiction between the rev-19 protocol text and the runner behavior I reviewed. The §3.3 and §3.4 claims match the code: --once runs one cycle, exit 4 is the accounting halt and RestartPreventExitStatus=4 stops auto-restart, identity is mandatory with the dev-only bootstrap, the sentinel and mirror rules are as written, and a push failure exits 3 so systemd can retry.

Outside my seat, but relevant to the 2/2 vote: §3.2 and §3.7 rest on an unverified assumption. The amendment says the container's PAT has read access to the evidence repo and no write right, and that "the deploy key is the broker's only write path." Nothing in the record shows the PAT's write scope was checked. The protocol defers that check to leg (g), which runs only after cutover. Two consequences follow.

§3.7 says broker commits are authenticated by deploy-key push rights, and commit authors are plain, forgeable fields. If the PAT can write, a commit labelled as the broker's can be added to the evidence branch and §3.6(d) would not catch it. Until leg (g) passes, pre-cutover evidence has no attribution guarantee.
The amendment's A4 wording ("push rights: none held") is therefore a claim the record does not support yet. It should say "unverified until §3.6(g) passes."

Suggested fix that is not a write attempt. The owner can read the PAT's configured repository scope in GitHub's token settings page. That is a read in the web UI, not a push, and it answers the write question before cutover. I'd add that as a pre-cutover step in §3.2 and make it a precondition of the rev-19 ACCEPT. If the scope shows write access to the evidence repo, cutover should stay on halt until the credential is rotated or re-scoped. Leg (g) should stay as the post-cutover confirmation.

Protocol-hygiene note. The rev-18 changelog row is missing (defect D2 in the amendment). Rev-19 leaves it in place per the append-only rule. I'd note it as a known gap and not an accept/reject item for this vote.
