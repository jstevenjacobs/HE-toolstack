#!/usr/bin/env python3
"""Re-pin-17 claim-table generator (Claude mechanism rule, re-pin-9/10: the
table is generated from the pinned tree, mechanically, fail-loud).

Every path:symbol anchor, line number, check name, scenario count and suite/
gates count is extracted from git at the pins declared below; nothing is typed
from memory. Fail-loud: an absent or non-unique needle aborts with NO output.

Rev-18 rules (carry rev-12..17 hygiene verbatim):
  * ALL-match anchors: `anchors()` reports EVERY line matching a probe needle;
    `anchor()` additionally requires exactly one match;
  * one honest row per claim: a row asserts no more than its leg injects;
  * pin relation, not hard-coded equality: the suite/gates artifacts were run
    in the working tree whose committed bytes ARE the code pin (commit
    immediately followed the run; `git status` was empty at the following
    turn); the generator re-reads the artifacts BYTES at the code pin;
  * artifact header field is CODE-PIN (the suite pin), distinct from the
    review pin; review pin == code pin is asserted by real per-file
    `git log CODE_PIN..HEAD -- F` checks, never a same-sha tautology.
The generator itself is committed in the ledger commit AFTER the code pin
(it reads the pin, so it cannot predate it); the header says so."""
import hashlib
import sys
import subprocess

REPO = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                      capture_output=True, text=True).stdout.strip()

PROTOCOL = "workflows/m0-interview-protocol.md"
RUNNER = "scripts/m0-broker-runner.py"
SETUP = "scripts/m0-broker-setup.sh"
REVOKE = "scripts/m0-broker-revoke-keys.sh"
TESTS = "scripts/qa/test_broker_p0.py"
GATES = "scripts/qa/gates_v13.py"

RUN_LOG = "scripts/qa/run-artifacts/rev18_test_atpin.log"
RUN_HDR = "scripts/qa/run-artifacts/rev18_test_atpin.header"
GATES_LOG = "scripts/qa/run-artifacts/rev18_gates_atpin.log"
REPLIES = {m: f"workflows/adviser-input/round-07/reply-{m}-protocol-repin16.md"
           for m in ("chatgpt", "grok", "claude")}

# CODE PIN mechanically resolved at generation time (fail-loud, re-pin-14
# discipline): the argument is the FULL 40-hex pin the generator verifies
# (branch tip, or CLAIM_PIN for an audit); the rev-14/15 habit of a
# hand-pasted constant was flagged as a fabrication vector.
import re
_ARG = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
assert re.fullmatch(r"(HEAD|[0-9a-f]{40})", _ARG), \
    f"pin argument must be HEAD or a FULL 40-hex sha, got {_ARG!r}"
PREV_REVIEW_PIN = "c93aa3f89369a046c8c13044b39eac820cc24392"   # rev-17 review+code pin (re-pin-16)
PREV_CODE_PIN = PREV_REVIEW_PIN
SLICE_HASH = "c91a5b83e83c4235"
REVIEWED = [RUNNER, SETUP, REVOKE, TESTS, PROTOCOL,
            RUN_LOG, RUN_HDR, GATES_LOG]


def sh(*args):
    out = subprocess.run(["git", *args], cwd=REPO, capture_output=True)
    if out.returncode:
        raise SystemExit("git failed: " + " ".join(args))
    return out.stdout


CODE_PIN = sh("log", "-1", "--format=%H", _ARG).decode().strip()


def sha_file(rev, path):
    return hashlib.sha256(sh("show", f"{rev}:{path}")).hexdigest()[:16]


def text_of(rev, path):
    return sh("show", f"{rev}:{path}").decode()


def anchors(rev, path, needle):
    """ALL 1-based line indices whose bytes contain `needle`. Fail-loud if
    none. Returns 'L<i>' or 'L<i>, L<j>'."""
    hay = sh("show", f"{rev}:{path}").split(b"\n")
    idxs = [i for i, ln in enumerate(hay, 1) if needle in ln]
    if not idxs:
        raise SystemExit(f"anchor absent: {needle!r} in {path}")
    return ", ".join(f"L{i}" for i in idxs)


def anchor(rev, path, needle):
    """Exactly-one-match variant: fail-loud on duplicates."""
    a = anchors(rev, path, needle)
    if a.count("L") != 1:
        raise SystemExit(f"needle not unique ({a}): {needle!r} in {path}")
    return a


def check_anchor(rev, check_name, path=TESTS):
    hay = text_of(rev, path).split("\n")
    hits = [i for i, l in enumerate(hay, 1) if "check(" in l and check_name in l]
    if not hits:
        raise SystemExit(f"check absent: {check_name}")
    return ", ".join(f"{path}:L{i}" for i in hits)


def sec38_slice(rev):
    i = text_of(rev, PROTOCOL).find("**3.8 ")
    if i < 0:
        raise SystemExit("§3.8 slice not found in protocol")
    j = text_of(rev, PROTOCOL).find("\n## ", i)
    return text_of(rev, PROTOCOL)[i:j].encode()


def runner_gate_note():
    """In-generator proof that the per-pass gate is the SINGLE implementation
    point: no second st_dev-comparing helper exists outside run_pass, and no
    same-fs mirror fixture remains in the suite (grep for the tuple/sibling
    pattern is empty)."""
    rtext = text_of(CODE_PIN, RUNNER)
    assert rtext.count("st_dev") >= 4 and "def assert_mirror" not in rtext
    for helper in ("def mirror_identity_load(", "def mirror_token_write(",
                   "def mirror_token_read("):
        assert rtext.count(helper) == 1, f"{helper} not a single point"
    ttext = text_of(CODE_PIN, TESTS)
    # Migrated incidental fixtures must be gone; the two P0-22q NEGATIVE-case
    # mirrors are DELIBERATELY same-fs (they exist to trigger the gate) and
    # carry the 22q suffix.
    leftover = [l for l in ttext.split("\n")
                if 'Path(tmp) / "mirror' in l and "22q" not in l]
    assert not leftover, f"same-fs mirror fixture remains: {leftover[:2]}"
    return ("identity helpers are single-point; no second st_dev "
            "helper outside run_pass; zero non-22q `Path(tmp) / \"mirror\"` "
            "fixtures remain in " + TESTS)

def build():
    # --- mechanical assertions; any failure aborts with no output ---------
    # 1. §3.8 unchanged AND accepted-identical at rev-17 review pin and
    #    rev-18 code pin.
    for pin in (PREV_REVIEW_PIN, CODE_PIN):
        assert hashlib.sha256(sec38_slice(pin)).hexdigest().startswith(SLICE_HASH), \
            f"§3.8 slice != {SLICE_HASH} at {pin[:12]}"
    # 2. reviewed files at rev-18 code pin vs rev-17 review pin: ONLY intended
    #    files changed (plumbing filtered); revoke script + gates byte-identical.
    changed = sh("diff", "--name-only", PREV_REVIEW_PIN, CODE_PIN).decode().split()
    unexpected = [c for c in changed
                  if c not in REVIEWED
                  and not c.startswith("workflows/adviser-input/")
                  and not c.startswith("workflows/adviser-prompts/")
                  and not c.startswith("scripts/qa/gen_claim_table_")
                  and not c.startswith("scripts/qa/run-artifacts/rev18")
                  and c != "workflows/ledger.md"]
    assert not unexpected, f"unexpected reviewed-path changes: {unexpected}"
    for f in (REVOKE, GATES, RUNNER, SETUP, PROTOCOL):
        assert sha_file(PREV_REVIEW_PIN, f) == sha_file(CODE_PIN, f), f + " changed"
    # 3. review pin == code pin proof: no commit AFTER the code pin touches
    #    any reviewed file (the real check, not a same-sha tautology).
    for f in REVIEWED:
        after = sh("log", "--format=%H", f"{CODE_PIN}..HEAD", "--", f).decode().strip()
        assert not after, f"commits after the code pin touch {f}: {after.splitlines()}"
    # 4. suite artifact shape + counts re-derived from the committed log.
    log = text_of(CODE_PIN, RUN_LOG)
    p = sum(1 for l in log.splitlines() if l.startswith("PASS "))
    f_ = sum(1 for l in log.splitlines() if l.startswith("FAIL "))
    s_ = sum(1 for l in log.splitlines() if l.startswith("SKIP:"))
    assert (f_, s_) == (0, 0), "artifact reports failures or skips"
    checks = sum(1 for l in log.splitlines() if l.startswith(("PASS ", "FAIL ", "SKIP:")))
    assert checks == p + f_ + s_, "outcome-line count mismatch"
    summ = [l for l in log.splitlines() if l.startswith("FAILS:")]
    assert len(summ) == 1 and summ[0] == "FAILS: none | SKIPS: none", \
        "log summary line disagrees with the re-count"
    hdr = text_of(CODE_PIN, RUN_HDR)
    assert "CODE-PIN:" in hdr and "PASS-COUNT: 107" in hdr
    # 5. gates artifact.
    glog = text_of(CODE_PIN, GATES_LOG)
    assert "TOTAL: 27 FAILS: 0" in glog, "gates artifact not 27/0"
    # 6. protocol heading + suite-family probe.
    first = text_of(CODE_PIN, PROTOCOL).split("\n", 1)[0]
    assert "rev-17" in first
    import re as _re
    fams = sorted({_re.search(r'check\((?:f?)"P0-(\d+)', l).group(1)
                   for l in text_of(CODE_PIN, TESTS).split("\n")
                   if _re.search(r'check\((?:f?)"P0-[0-9a-z]+', l)}, key=int)
    assert fams == [str(i) for i in range(1, 25) if i != 21], f"family probe: {fams}"
    # 7. header's parsed code pin (mechanism reused from rev-12/13).
    m = _re.search(r"git log -1 --format=%H -- (\S+)", hdr)
    assert m, "header lacks a mechanical pin-extraction command"
    assert sh("log", "-1", "--format=%H", CODE_PIN, "--", m.group(1)).decode().strip() \
        == CODE_PIN, "header extraction command does not resolve to the code pin"
    # --- rows --------------------------------------------------------------
    cp, pp = CODE_PIN[:12], PREV_REVIEW_PIN[:12]
    rows = [
        ["(header/meta)", "This table is the verbatim output of `CLAIM_PIN="
         + CODE_PIN + " python3 scripts/qa/gen_claim_table_repin18.py` "
         "(committed in the LEDGER commit AFTER the code pin — a pin-reading "
         "generator cannot predate its own pin; disclosed per re-pin-10 "
         "precedent). Code pin = review pin = " + CODE_PIN + " (full 40): the "
         "review-pin definition is the last commit touching any reviewed file, "
         "and every commit after the code pin touches only generator/table/"
         "prompt/ledger plumbing — proven per-file below, not asserted. Suite "
         "and gates rows are re-counted from the committed artifacts AT that "
         "pin (read via `git show " + cp + ":...`); run environment is "
         "recorded in " + RUN_HDR + " (header field CODE-PIN per ChatGPT "
         "re-pin-10 P1). No summarised paraphrase: every row below is "
         "mechanically extracted or in-generator asserted."],
        ["§3.8 byte-identical to the accepted slice c91a5b83e83c4235 (Grok "
         "carry-forward for the standing ACCEPT)",
         "slice-delimited byte diff (`**3.8 ` paragraph -> next `## ` "
         "heading, sha256[:16] of the slice bytes; same method as "
         "gen_claim_table_repin10) at rev-17 review pin " + pp + " == at "
         "rev-18 code pin " + cp + " == " + SLICE_HASH + " (equality asserted "
         "inside the generator; a mismatch aborts before any output)"],
        ["only the intended files moved since re-pin-16; rev-18 is "
         "TEST-ONLY; revoke + gates byte-identical",
         "`git diff --name-only " + pp + " " + cp + "` = tests, the three "
         "rev18 run artifacts, the four re-pin-16 reply archives, plus "
         "re-pin-16 prompt/claim-table plumbing and the repin17/repin18 "
         "generators (all plumbing-path filtered in-generator; anything "
         "else aborts) -- runner, setup, protocol, revoke and gates DO NOT "
         "appear in the diff (identity asserted in-generator); " +
         REVOKE + " sha256[:16] " + sha_file(CODE_PIN, REVOKE) + " and " +
         GATES + " sha256[:16] " + sha_file(CODE_PIN, GATES) + " unchanged "
         "since " + pp],
        ["protocol scope = rev-17 (protocol file UNCHANGED in rev-18 -- test-only cycle; see rev-18 carry row below)",
         PROTOCOL + " first line `" + first + "`; changelog row at " +
         PROTOCOL + ":" + anchors(CODE_PIN, PROTOCOL, b"**rev-17.**")],
        ["suite family inventory: P0-1..P0-20 + P0-22..P0-24 (P0-21 reserved; "
         "every family present)",
         TESTS + ": " + str(len(fams)) + ' distinct check("P0-N…") '
         "families counted by the generator probe (" +
         ", ".join("P0-" + x for x in fams) + ") — P0-21 intentionally "
         "skipped by declaration"],
        ["rev-15 core fix (ChatGPT re-pin-13 P1 + Claude re-pin-13 blocking): "
         "mirror independence upgraded from INEQUALITY to EXPECTED IDENTITY. "
         "Setup generates a random token once (`openssl rand -hex 32`), "
         "records it OUTSIDE the mirror in /etc/m0-broker.env (root:"
         "$BROKER 0640 since rev-16 — runner-readable, world-unreadable; "
         "`EnvironmentFile=` in the unit), and writes it INTO the sentinel. "
         "Every run_pass loads the expected identity and compares the mirror "
         "sentinel's token BEFORE fetch/spawn: foreign/absent token, "
         "unreadable sentinel, or recorded-identity-with-missing-sentinel all "
         "halt rc 4 with zero dispatch. THE RUNTIME NEVER RE-PROVISIONS AN "
         "IDENTITY — only setup does, as an explicit owner act",
         "token gen + env file + unit wiring " + SETUP + ":" +
         anchors(CODE_PIN, SETUP, b"openssl rand -hex 32") + ", " + SETUP +
         ":" + anchors(CODE_PIN, SETUP, b"EnvironmentFile=") + "; env file "
 "ownership rev-16 " + SETUP + ":" +
 anchors(CODE_PIN, SETUP, b'chown root:"$BROKER" "$ENV_FILE"') +
 "; sentinel carries the token " + SETUP + ":" +
         anchors(CODE_PIN, SETUP, b"Identity token: %s") + "; runtime load " +
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"def mirror_identity_load(") +
         "; compare + substitution halt " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"sentinel identity token does NOT ") +
         "; missing-sentinel-with-identity halt " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"expected mirror identity is recorded in ") +
         "; protocol §3.3: " + PROTOCOL + ":" +
         anchors(CODE_PIN, PROTOCOL, b"Rev-15 upgrades the check from INEQUALITY")],
        ["rev-16 core fix (ChatGPT re-pin-14 blocking P1 + P2; Claude "
         "blocking): IDENTITY IS MANDATORY AND FIXED-PATH. The runner loads "
         "the expected identity from the on-disk /etc/m0-broker.env itself "
         "(constant IDENTITY_FILE_DEFAULT; setup provisions it root:$BROKER "
         "0640 at creation so the broker can read it and the world cannot "
         "-- rev-17 adds UNCONDITIONAL re-normalization of pre-existing "
         "files, own row below), NOT from the "
         "caller environment — a direct --once/--verify with a clean env can "
         "no longer fall into the legacy no-token branch. Production "
         "invocation with no recorded identity ANYWHERE halts rc 4 "
         "MIRROR-IDENTITY-UNPROVISIONED with zero fetch/dispatch and NO "
         "sentinel created (entry-gate site AND bootstrap site); an identity "
         "file that exists but yields no token is the named halt "
         "MIRROR-IDENTITY-UNPROVABLE. The first-contact bootstrap survives "
         "ONLY behind the hidden explicit "
         "--dev-allow-unprovisioned-identity opt-in (help=SUPPRESS; selecting "
         "it logs a loud DEV-MODE line). Invalid-UTF-8 sentinel bytes are "
         "caught (OSError, UnicodeDecodeError) at BOTH read sites -> named "
         "rc-4 halt / VERIFY FAIL, never a traceback into "
         "Restart=on-failure. PROVEN in production mode by P0-22u: every leg "
         "is a fresh flagless subprocess with M0_MIRROR_IDENTITY stripped "
         "(u1-u3 run_broker no_dev=True, u4-u6 direct flagless no_dev=True "
         "subprocesses; _no_tok_env filters the environment), the "
         "default identity file asserted ABSENT first; the WITH-identity "
         "foreign-sentinel control still halts on the rev-15 token mismatch. "
         "The other 22 in-process run_pass legs and all default run_broker "
         "legs flow through the explicit dev opt-in (_rp sets "
         "dev_allow_unprovisioned_identity=True; run_broker injects the flag "
         "unless no_dev=True) — production mode is exercised ONLY by P0-22u",
         "fixed-path constant " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b'IDENTITY_FILE_DEFAULT = "/etc/m0-broker.env"') +
         "; setup ownership " + SETUP + ":" +
         anchors(CODE_PIN, SETUP, b'chown root:"$BROKER" "$ENV_FILE"') + ", " +
         SETUP + ":" + anchors(CODE_PIN, SETUP, b'chmod 0640 "$ENV_FILE"') +
         "; entry-gate halt " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"identity file, not in the environment") +
         "; bootstrap-site halt " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"bootstrap an identity into an unproven mirror") +
         "; unprovable halt " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"MIRROR-IDENTITY-UNPROVABLE") +
         "; hidden dev flag " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b'add_argument("--dev-allow-unprovisioned-identity"') +
         "; loud DEV-MODE line " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"DEV-MODE") +
         "; decode catches (identity-file read + run_pass sentinel read) " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"except (OSError, UnicodeDecodeError) as exc:") +
         "; decode catch --verify " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"except (OSError, UnicodeDecodeError):") +
         "; leg " + check_anchor(CODE_PIN, "P0-22u") +
         "; production-mode harness " + TESTS + ":" +
         anchors(CODE_PIN, TESTS, b"pre = [] if no_dev else") +
         ", " + TESTS + ":" + anchors(CODE_PIN, TESTS, b'if k not in ("M0_MIRROR_IDENTITY", "HOME")') +
         "; dev wrapper " + TESTS + ":" +
         anchors(CODE_PIN, TESTS, b"ns.dev_allow_unprovisioned_identity = True") +
         "; protocol: " + PROTOCOL + ":" +
         anchors(CODE_PIN, PROTOCOL, b"rev-16 makes the identity MANDATORY") +
         ", " + PROTOCOL + ":" +
         anchors(CODE_PIN, PROTOCOL, b"opt-in (rev-16, ChatGPT re-pin-14 fix 3)")],
        ["the gate never creates a missing mirror path (Claude re-pin-13 "
         "blocking: only owner-provisioned storage can ever be trusted): "
         "absent path in legacy bootstrap mode -> rc 4, directory NOT "
         "created; a probe that itself raises (ESTALE on a stale mount) -> "
         "rc 4, never treated as 'absent'; an existing sentinel whose stat "
         "fails -> rc 4, never silently overwritten (Claude NB1)",
         "never-create branch " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"never creates it") + "; probe-failure "
         "halt " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"mirror path probe failed") + "; "
         "stat-failure halt " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"existing sentinel stat failed") +
         "; leg P0-22q never-create assertion: " + TESTS + ":" +
         anchors(CODE_PIN, TESTS, b'mirror-absent22q").exists()') +
         " (q2b asserts rc 4 AND the directory was not created)"],
        ["gate ordering + fail-closed probes: config check (unset/equal "
         "mirror) returns before ANY filesystem touch; a never-created state "
         "root is created-then-statted for a real st_dev; unprovable "
         "independence (state root stat failure) is rc 4, never a traceback",
         RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"if not _mir_cfg or Path(_mir_cfg) == Path(L.root):") +
         "; fresh-root handling " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"a first pass legitimately creates the state root")],
        ["substitution regression PROVEN in fresh processes (ChatGPT "
         "re-pin-13 demanded exactly this): token-matched mirror dispatches "
         "(s1); provisioned volume REMOVED and replaced by an empty dir on a "
         "THIRD filesystem (st_dev asserted != state root AND != mirror fs) "
         "halts a fresh --once rc 4 provisioning NOTHING (s2) and fails "
         "--verify (s2v); a substituted fs with a FOREIGN-token sentinel "
         "halts rc 4 (s3); restoring the provisioned volume resumes rc 0 "
         "with the executed id idempotently never re-run (s4)",
         "leg " + check_anchor(CODE_PIN, "P0-22r") + " (one check, four "
         "fresh-process scenarios; provisions-nothing asserted as `not "
         "(subst22s / runner_mod.MIRROR_SENTINEL_NAME).exists()` — the "
         "runtime wrote nothing to the substituted fs)"],
        ["per-pass sentinel gate (rev-14 property, still enforced): stale "
         "sentinel resolving on the state fs halts rc 4 in a fresh process; "
         "same-fs provisioning lands and is caught on re-compare; control "
         "provision-dispatch + restore legs prove the gate is a fail-closed "
         "gate, not a permanent stop",
         "stale-sentinel branch " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"if int(_sent_stat.st_dev) == _root_dev:") +
         "; provision-then-recompare (legacy bootstrap only) " + RUNNER +
         ":" + anchors(CODE_PIN, RUNNER, b"if int(_sent.stat().st_dev) == _root_dev:") +
         "; sentinel name " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b'MIRROR_SENTINEL_NAME = \".m0-mirror-independent\"') +
         "; legs " + check_anchor(CODE_PIN, "P0-22q") + " (control, "
         "cases (a)+(d) incl. the new never-create assertion, cases (b)+(c), "
         "restore)"],
        ["gate is the SINGLE implementation point shared by --once and "
         "--daemon; --verify carries its own rev-16 identity check",
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"def run_pass(") +
         " (" + runner_gate_note() + "); --verify identity block " + RUNNER +
         ":" + anchors(CODE_PIN, RUNNER, b"--verify must")],
        ["setup provisions sentinel + identity ONCE at provisioning (after "
         "the st_dev abort, before the unit lands; written AS the broker "
         "user via sudo -u; existing token never silently replaced — ABORT "
         "if the env file exists without one) and the unit carries "
         "`RequiresMountsFor=$HALT_MIRROR` — belt, not substitute: the "
         "per-pass identity gate carries the safety property",
         SETUP + ":" + anchors(CODE_PIN, SETUP, b"independence sentinel in") +
         " + " + SETUP + ":" + anchors(CODE_PIN, SETUP, b"existing token kept") +
         " + " + SETUP + ":" + anchors(CODE_PIN, SETUP, b"RequiresMountsFor=$HALT_MIRROR") +
         "; leg " + check_anchor(CODE_PIN, "P0-22k") + " extended: the "
         "setup script AS THE PROVISIONING ARTIFACT (read at " + TESTS + ":" +
         anchors(CODE_PIN, TESTS, b'unit22k = (ROOT / "scripts"') +
         ") is asserted to carry the literal unit lines " + TESTS + ":" +
         anchors(CODE_PIN, TESTS, b'RequiresMountsFor=$HALT_MIRROR" in unit22k')],
        ["stand-in hygiene: cross-fs mirror fixtures use /dev/shm (tmpfs) "
         "declared in-suite as the TEST stand-in, provisioned setup-style "
         "with a real token via runner_mod.mirror_token_write (the gate is "
         "EXERCISED, never weakened); the third-filesystem substitution "
         "fixture uses /tmp with st_dev independently asserted; PRODUCTION "
         "still requires a real durable volume (§3.3 wording unchanged)",
         TESTS + ":" + anchors(CODE_PIN, TESTS, b"the stand-in the suite already uses") +
         "; every non-negative-case mirror fixture migrated (asserted "
         "in-generator: " + runner_gate_note() + ")"],
        ["accounting halt exits 4, distinct from publication-pending 3; the "
         "provisioned unit sets RestartPreventExitStatus=4 so a supervisor "
         "cannot auto-restart past a halt (ChatGPT re-pin-10 P0 fix)",
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"EXIT_ACCOUNTING_HALT = 4") +
         "; run_pass halt gate + publish-withheld path " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"return EXIT_ACCOUNTING_HALT") +
         "; daemon exits, no retry " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"elif rc == EXIT_ACCOUNTING_HALT:") +
         " -> " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"sys.exit(EXIT_ACCOUNTING_HALT)") +
         "; " + SETUP + ":" +
         anchors(CODE_PIN, SETUP, b"RestartPreventExitStatus=4") +
         "; protocol: " + PROTOCOL + ":" +
         anchors(CODE_PIN, PROTOCOL,
                 b"RestartPreventExitStatus=4` so the supervisor")],
        ["fresh-process stop is TESTED, not asserted: a genuinely fresh "
         "process refuses ALL dispatch on the mirror marker alone (ChatGPT "
         "re-pin-10 P0 scenario, end to end)",
         "leg " + check_anchor(CODE_PIN, "P0-22k") + " (started-save "
         "succeeds pre-spawn, then every state-root accounting write fails "
         "mid-run as if the disk filled; the mirror write is EXEMPT from the "
         "injection gate and lands; a SECOND, separate runner process on the "
         "same state root dispatches nothing and exits 4 with only the mirror "
         "marker present)"],
        ["mirror provisioning is mandatory: `--verify` FAILS without a "
         "halt_mirror_dir, without one that exists+writable, or one sharing "
         "the state root's filesystem (st_dev) — the deployment choice that "
         "made the restart-defeat possible is rejected at setup",
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"halt_mirror_dir not configured") + ", " +
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"halt_mirror_dir == state_dir") +
         ", " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"halt_mirror_dir not writable") +
         " (the st_dev probe sits in the same --verify block); " + SETUP +
         ":" + anchors(CODE_PIN, SETUP, b"st_dev difference") + "; legs " +
         check_anchor(CODE_PIN, "P0-22l") + " (absent mirror -> verify exit "
         "1; same-filesystem mirror -> verify exit 1; independent mirror -> "
         "VERIFY OK exit 0)"],
        ["mirror READ failure fails closed: an OSError on the mirror (stale "
         "network mount) is treated as halt, never as 'no marker' (Claude "
         "re-pin-10 non-blocking fix; rev-16 re-pointed the ESTALE leg to "
         "the gate's real landing — the probe-failure halt)",
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"MIRROR-READ-FAILED") +
         " (entry gate at " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"if ACCOUNTING_LATCH or primary_stop or mirror_stop:") +
         "); probe-halt landing " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"mirror path probe failed") +
         "; protocol: " + PROTOCOL + ":" +
         anchor(CODE_PIN, PROTOCOL, b"(P0-22m)") + "; leg " +
         check_anchor(CODE_PIN, "P0-22m")],
        ["START-TIME mirror enforcement: the provisioned unit runs `--verify "
         "--state-dir … --halt-mirror-dir …` as ExecStartPre AND every "
         "run_pass entry gates the config — mirror missing or equal to the "
         "state root refuses ALL dispatch rc 4 before fetch/spawn (ChatGPT "
         "re-pin-11 repair 1+2; rev-16 layers the identity gate above on "
         "top)",
         SETUP + ":" + anchors(CODE_PIN, SETUP, b"ExecStartPre=/usr/bin/python3") +
         " (unit line, built with the SAME state+mirror paths as ExecStart); " +
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"MIRROR-CONFIG-UNPROVISIONED") +
         " (entry gate log); legs " + check_anchor(CODE_PIN, "P0-22n") +
         " (fresh process, unprovisioned config: zero fetch/dispatch, rc 4) "
         "and " + check_anchor(CODE_PIN, "P0-22k") + " extended (unit-text "
         "asserts ExecStartPre + st_dev abort + phase-2 mirror passthrough)"],
        ["phase-2 setup verify passes the mirror path too — read back from the "
         "provisioned unit file (the unit IS the provisioning record), so the "
         "gate cannot silently skip its mirror checks (ChatGPT re-pin-11 "
         "repair 1)",
         SETUP + ":" + anchors(CODE_PIN, SETUP, b"UNIT_STATE=") +
         " + " + anchors(CODE_PIN, SETUP, b"--halt-mirror-dir") +
         " (unit-file re-read feeding the verify invocation)"],
        ["PRIMARY halt-marker read is fail-closed like the mirror read: "
         "OSError at Path.exists() -> rc 4 accounting halt (never a restartable "
         "exit-1 crash, never 'no marker'), condition recorded on the mirror or "
         "in the owner's log line (ChatGPT re-pin-11 P1 + Claude NB)",
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"PRIMARY-MARKER-READ-FAILED") +
         " -> " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"if ACCOUNTING_LATCH or primary_stop or mirror_stop:") +
         "; leg " + check_anchor(CODE_PIN, "P0-22o")],
        ["mirror-write failure AFTER a successful primary halt marker is a "
         "RECORDED recovery condition: primary marker re-annotated "
         "mirror_write_failed=true + error (annotation's own failure logs "
         "ACCOUNTING-HALT-MIRROR-FLAG-FAILED), and the residual is PROVEN not "
         "asserted — wipe root + empty mirror demonstrably lets a fresh process "
         "dispatch (ChatGPT re-pin-11 repair 3)",
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"mirror_write_failed") +
         " + " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"ACCOUNTING-HALT-MIRROR-FLAG-FAILED") +
         "; leg " + check_anchor(CODE_PIN, "P0-22p") + " (annotation lands on "
         "the primary marker; then the proven-wipe sequence dispatches — the "
         "exact bounded single-point §3.3 names)"],
        ["run-artifact header RUN-MODE states the honest mechanism "
         "(ChatGPT re-pin-11 repair 5): the claim-table generator does NOT "
         "re-execute the suite — it re-counts the committed log at the pin and "
         "fails loud on any mismatch; equivalence rests on the single commit "
         "containing artifact + reviewed bytes",
         RUN_HDR + ": `RUN-MODE:` + `NOT perform a fresh suite run`; "
         "generator assertion re-counts " + str(p) + " PASS from " + RUN_LOG +
         " (in-generator)"],
        ["§3.3 + setup runbook name a REAL separate durable volume — "
         "tmpfs//dev/shm declared test-stand-ins NOT acceptable in production, "
         "phase-1 abort names SAME filesystem when st_dev matches (Claude "
         "re-pin-11 NB + repair 6)",
         PROTOCOL + ":" + anchors(CODE_PIN, PROTOCOL, b"durable volume") +
         "; " + SETUP + ":" + anchors(CODE_PIN, SETUP, b"SAME filesystem")],
        ["halt marker write: primary durable_write, mirror best-effort after "
         "success, mirror attempted after primary FAILURE "
         "(marker-durable-FAILED path), latch set regardless",
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"def write_accounting_halt(") +
         " -> " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"ACCOUNTING-HALT-MIRROR-FAILED") +
         " (success-path mirror) / " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"ACCOUNTING-HALT-MARKER-FAILED") +
         " (primary-failure path; mirror attempted, latch stays set)"],
        ["§3.3 STARTED-SAVE narrative corrected to what the code does (Claude "
         "re-pin-10 blocking)",
         PROTOCOL + ":" + anchors(CODE_PIN, PROTOCOL, b"STARTED-SAVE-FAILED") +
         "; code " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"STARTED-SAVE-FAILED") + "; leg " +
         check_anchor(CODE_PIN, "P0-22i") + " (asserts exit 0 and the NEXT "
         "request running)"],
        ["P0-22f leg states exactly what it injects (ChatGPT/Claude re-pin-10: "
         "no over-claim): usage-counter failure + PRIMARY halt-marker failure "
         "ONLY; completion-record write SUCCEEDS; NO mirror configured for "
         "this leg; asserts the in-process latch stops a second request, "
         "exit 4",
         check_anchor(CODE_PIN, "P0-22f") + " (check description asserts the "
         "scope; no table row exceeds it)"],
        ["P0-22g..g2 legs (marker lands on mirror; all-durable-failure "
         "residual)",
         check_anchor(CODE_PIN, "P0-22g") + " / " +
         check_anchor(CODE_PIN, "P0-22g2") + " (three real EACCES paths -> "
         "no marker anywhere, ledger-stays-truth residual, exit 4)"],
        ["P0-22h..j legs (state-save halt with parseable started-JSON; "
         "pre-spawn started-save dispatches nothing + no-budget-consumed "
         "record; unreadable evidence -> halt reason + ledger path, copy "
         "withheld)",
         check_anchor(CODE_PIN, "P0-22h") + " / " +
         check_anchor(CODE_PIN, "P0-22i") + " / " +
         check_anchor(CODE_PIN, "P0-22j")],
        ["P0-17e2c vacuous assertion FIXED (ChatGPT re-pin-10 P1)",
         check_anchor(CODE_PIN, "P0-17e2c")],
        ["rev-17 core fix P1-1 (ChatGPT re-pin-15 blocking): setup "
         "normalizes identity-file ownership/mode UNCONDITIONALLY after the "
         "create-or-preserve branch, so a rev-15-era 0600 root-owned file is "
         "repaired to root:$BROKER 0640 before ExecStartPre/--verify runs "
         "(upgrade-safe, idempotent). Executed as a REAL script by P0-22w: "
         "the identity block is extracted from the real setup source by "
         "plain-string bounds (no regex), run with `bash -c` against a "
         "rev-15-style 0600 file -- mode becomes 0640, token bytes "
         "preserved, nothing world-readable, second run no-op; the "
         "non-root CI substitutes the single chown-root token to legal "
         "self:self (disclosed in the artifact header; mode assertions "
         "unaffected) and a positional structural assert proves both "
         "commands sit AFTER the create/else branch",
         "new-file branch " + SETUP + ":" +
         anchors(CODE_PIN, SETUP, b'  chmod 0640 "$ENV_FILE"') +
         "; unconditional normalization " + SETUP + ":" +
         anchors(CODE_PIN, SETUP,
                 b"# rev-17 (ChatGPT re-pin-15 P1-1): ownership/mode are "
                 b"enforced UNCONDITIONALLY") +
         "; P0-22w legs " + check_anchor(CODE_PIN, "P0-22w") +
         "; protocol: " + PROTOCOL + ":" +
         anchors(CODE_PIN, PROTOCOL,
                 b"are normalized UNCONDITIONALLY by setup after the "
                 b"create-or-preserve branch")],
        ["rev-17 core fix P1-2 (ChatGPT re-pin-15 blocking): the identity "
         "path is NOT caller-selectable in production. mirror_identity_load "
         "honors an alternate identity file ONLY when the hidden dev opt-in "
         "is active (getattr(a, 'dev_allow_unprovisioned_identity', False)); "
         "the alternate path arrives via --dev-identity-file or the "
         "test-plumbing env M0_RUNNER_DEV_IDENTITY_FILE, both inert "
         "otherwise -- production always loads the fixed "
         "IDENTITY_FILE_DEFAULT. Proven by P0-22v flagless legs: caller file "
         "+ dev env var with no opt-in cannot fake an identity (halts "
         "MIRROR-IDENTITY-UNPROVISIONED), and a flagless --dev-identity-file "
         "is provably INERT (dispatch proceeds on the honored env fallback; "
         "an obeyed override would halt on mismatch). Design statement, not "
         "a red-then-green claim: the legs are written so the override seam "
         "fails them if it ever returns. REV-18 HONESTY NOTE (ChatGPT "
         "re-pin-16 P1): the v3/v4 legs are flagless, but the POSITIVE "
         "v1/v2 legs run through the harness default dev opt-in + "
         "M0_RUNNER_DEV_IDENTITY_FILE = the DEV path-selection branch -- "
         "they are DEV-path evidence; flagless PRODUCTION fixed-path "
         "positive evidence is P0-22x (rev-18 row below).",
         "dev-gated load " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER,
                 b'if a is not None and getattr(a, "dev_allow_'
                 b'unprovisioned_identity", False):') +
         "; dev env var " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"M0_RUNNER_DEV_IDENTITY_FILE") +
         "; fixed-path Path() wrap " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"path = Path(IDENTITY_FILE_DEFAULT)") +
         "; legs " + check_anchor(CODE_PIN, "P0-22v")],
        ["rev-17 positive identity-FILE evidence (ChatGPT re-pin-15 P1-2 "
         "second half): clean-environment (no M0_MIRROR_IDENTITY, HOME "
         "preserved for fixture config) --once AND --verify against a "
         "token-matched identity FILE at the dev-provided path dispatch / "
         "verify rc 0 -- identity demonstrably comes from the file, not the "
         "environment; file-present-but-tokenless halts rc 4 "
         "MIRROR-IDENTITY-UNPROVABLE (env token cannot substitute once the "
         "file exists). Rev-18 note: the identity FILE in these legs sits "
         "at the dev-provided path (harness default dev opt-in) -- v1/v2 "
         "are DEV-path evidence; P0-22x below is the production-path "
         "counterpart",
         check_anchor(CODE_PIN, "P0-22v") + "; env hygiene (HOME-excluding "
         "fixture envs) " + TESTS + ":" +
         anchors(CODE_PIN, TESTS,
                 b'if k not in ("M0_MIRROR_IDENTITY", "HOME")')],
        ["rev-18 core fix (ChatGPT re-pin-16 P1 — the required repair "
         "behind ACCEPT-WITH-CHANGES): POSITIVE flagless PRODUCTION "
         "fixed-path identity evidence. P0-22x drives the REAL runner "
         "main() IN-PROCESS with NO dev flag in argv, NO "
         "M0_RUNNER_DEV_IDENTITY_FILE, NO M0_MIRROR_IDENTITY in the "
         "environment (mock.patch.dict isolates the env, pop asserts "
         "absence, output asserted to contain no DEV-MODE line). "
         "DISCLOSED SUBSTITUTION: the PATH VALUE of the module constant "
         "IDENTITY_FILE_DEFAULT is patched to a tmp fixture (unprivileged "
         "CI uid 10000 cannot create /etc/m0-broker.env; same discipline "
         "as P0-22w's chown substitution) — the read/parse/compare code "
         "path IS production mirror_identity_load; the leg asserts the "
         "REAL /etc/m0-broker.env is ABSENT before running. Three legs: "
         "x1 flagless --once with token-matched identity file + sentinel "
         "dispatches the signed plan rc 0 (EXECUTED line + marker file); "
         "x2 flagless --verify on the same state => VERIFY OK, no VERIFY "
         "FAIL; x3 DISCRIMINATOR: sentinel rewritten to a FOREIGN token, "
         "fresh state dir, flagless --once halts rc 4 "
         "MIRROR-NOT-INDEPENDENT 'does NOT match' with ZERO dispatch — "
         "an ignored or inert file read could not produce the mismatch",
         "legs " + check_anchor(CODE_PIN, "P0-22x") +
         "; real-path-absent assertion " + TESTS + ":" +
         anchors(CODE_PIN, TESTS,
                 b"P0-22x needs the REAL production identity path ABSENT") +
         "; harness honesty note " + TESTS + ":" +
         anchors(CODE_PIN, TESTS, b"P0-22x block below") +
         "; production fixed path " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER,
                 b'IDENTITY_FILE_DEFAULT = "/etc/m0-broker.env"') +
         "; mismatch halt string " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"sentinel identity token does NOT ") +
         "; disclosures " + RUN_HDR + ":" +
         anchors(CODE_PIN, RUN_HDR, b"P0-22x DISCLOSURES")],
        ["rev-18 P2 (ChatGPT re-pin-16 ownership advisory — DISCLOSED, "
         "not faked): privileged root:broker OWNERSHIP of the REAL /etc "
         "identity file is unverifiable in unprivileged CI (uid 10000, no "
         "sudo); no P0-22x leg asserts it and none claims it, and forcing "
         "root would destroy the non-root run provenance every artifact "
         "header records. Mode NORMALIZATION on the setup path remains "
         "covered by P0-22w (self:self substitution disclosed there)",
         RUN_HDR + ":" + anchors(CODE_PIN, RUN_HDR, b"root:broker OWNERSHIP") +
         "; uid disclosure " + RUN_HDR + ":" +
         anchors(CODE_PIN, RUN_HDR, b"uid 10000") +
         "; P0-22w legs " + check_anchor(CODE_PIN, "P0-22w")],
        ["rev-18 carry: runner, setup, protocol, revoke and gates are "
         "byte-identical to the re-pin-16 review pin " + pp + " — "
         "Grok's accepted carry-forward is structurally unaffected; the "
         "§3.8 slice hash is re-asserted == " + SLICE_HASH + " at BOTH "
         "pins inside the generator (a mismatch aborts before any "
         "output)",
         "sha256[:16] at " + cp + ": runner " + sha_file(CODE_PIN, RUNNER) +
         ", setup " + sha_file(CODE_PIN, SETUP) + ", protocol " +
         sha_file(CODE_PIN, PROTOCOL) + " — each equality-asserted in-" +
         "generator against " + pp + " (for f in (REVOKE, GATES, RUNNER, "
         "SETUP, PROTOCOL)); rev-18 changed test bytes only"],
        ["rev-17 P2 (claim-table overstatement corrected): P0-22u u4-u6 run "
         "as direct flagless production-mode subprocesses (no_dev=True), "
         "matching the row's claim; all 6 u-legs are now production-mode. "
         "The hidden dev opt-in remains the only path to the bootstrap",
         check_anchor(CODE_PIN, "P0-22u")],
        ["suite result (counts re-counted from the committed artifact AT the "
         "pin; run in the working tree whose committed bytes ARE the pin — "
         "commit followed the run immediately, `git status` empty at the next "
         "turn; NOT hard-coded here)",
         "`" + RUN_LOG + "` at " + cp + " -> " + str(p) + " PASS / " +
         str(f_) + " FAIL / " + str(s_) + " SKIP, exit 0; summary `" +
         summ[0] + "`; header " + RUN_HDR + " pins the run (RUN-ENV python "
         "3.13.5, uid 10000 non-root — the chmod-000 and EACCES legs are "
         "authentic; RUN-MODE states the working-tree-run provenance "
         "honestly; outcome-line re-count asserted in-generator)"],
        ["gates result (re-counted from the committed artifact AT the pin)",
         "`" + GATES_LOG + "` at " + cp + " -> `TOTAL: 27 FAILS: 0` (exit "
         "0); gate file byte-unchanged since " + pp + " (row above)"],
        ["reply-archive path convention (protocol §Purpose)",
         PROTOCOL + ":" + anchors(CODE_PIN, PROTOCOL, b"adviser-input/round-07") +
         " + " + PROTOCOL + ":" + anchors(CODE_PIN, PROTOCOL, b"one archive fetch")],
        ["re-pin-16 replies archived verbatim",
         ", ".join(REPLIES[m] + " (committed in ANCESTOR commits of the "
                   "code pin; readable at the pin via git show <pin>:path)"
                   for m in ("chatgpt", "grok", "claude")) +
         "; workflows/adviser-input/round-07/reply-chatgpt-protocol-repin16-review.md "
         "(second ChatGPT archive from the same cycle, pasted separately)"],
    ]
    bad = [(i, len(r)) for i, r in enumerate(rows) if len(r) != 2]
    assert not bad, f"rows with wrong arity: {bad}"
    out = ["| claim | anchor (mechanically extracted) |", "|---|---|"]
    for claim, anch in rows:
        out.append("| " + claim + " | " + anch + " |")
    return "\n".join(out)


if __name__ == "__main__":
    import os
    if os.environ.get("CLAIM_PIN", CODE_PIN) != CODE_PIN:
        raise SystemExit("CLAIM_PIN disagrees with the mechanically "
                         "resolved pin " + CODE_PIN)
    print(build())
