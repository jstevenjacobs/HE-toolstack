Claude:
-------------------------------------------------------
The runner's argparse surface and identity loader look right. Before I give the NB1 verdict, I need the setup script to check the unit text for dev flags.

Council position: Claude (advisor, runner scope), rev-17, pin c93aa3f89369a046c8c13044b39eac820cc24392

Scope. I read scripts/m0-broker-runner.py and scripts/m0-broker-setup.sh at this pin in full. I did not fetch scripts/qa/test_broker_p0.py, the protocol, the run artifacts, or the claim table. So P0-22v, P0-22w, and the §3.3 NB2 wording are unverified by me.

P1-2 (public identity override removed): closed in the runner.

Argparse has no --identity-file. The only override is --dev-identity-file, with help=argparse.SUPPRESS.
mirror_identity_load reads IDENTITY_FILE_DEFAULT unless dev_allow_unprovisioned_identity is set. The dev flag is store_true and has no config-file default, so ~/.m0-broker.json cannot enable it. Neither can the environment: M0_RUNNER_DEV_IDENTITY_FILE is read only after the dev flag is already on.
A flagless --dev-identity-file is ignored, so it's inert. That's the property P0-22v is meant to prove.

NB1 (no dev flag in the unit): closed. The ExecStartPre --verify line and the ExecStart --daemon line in the setup heredoc carry only --state-dir and --halt-mirror-dir. I found no --dev- flag in the unit text.

P1-1 (unconditional permission normalization): closed in setup. chown root:$BROKER and chmod 0640 run after the create-or-preserve branch, so a rev-15 0600 file is repaired before ExecStartPre runs. I checked the sentinel path too: the token is written with umask 077. I did not check P0-22w's test form.

NB2 (§3.3 env-token clause): unverified. The clause describes behavior the runner has (an exported M0_MIRROR_IDENTITY is honored only when the file is absent). I didn't read §3.3, so I can't confirm the wording.

New non-blocking note (setup): printf ... > "$ENV_FILE" creates the file under the default umask, which is typically 0644. The token is briefly world-readable before the chmod 0640 on the next lines. The window is short and needs a local user who is watching during provisioning, but the fix is one line: set umask 027 before the write, or create the file with install -m 0640. The token also appears in the sudo -u … sh -c command line during sentinel provisioning, so it's briefly visible to ps. That's a smaller concern, and the same fix can address it.

VERDICT: ACCEPT for runner scope. The public identity override is gone, the dev path is gated and inert when flagless, and the unit carries no dev flag. The §3.3 wording and P0-22v remain unverified by me. I recommend fixing the umask in setup, but it is not a blocker.
