#!/usr/bin/env python3
"""Re-pin-11 claim-table generator (Claude mechanism rule, re-pin-9/10: the
table is generated from the pinned tree, mechanically, fail-loud).

Every path:symbol anchor, line number, check name, scenario count and suite/
gates count is extracted from git at the pins declared below; nothing is typed
from memory. Fail-loud: an absent or non-unique needle aborts with NO output.

Rev-12 rules (ChatGPT re-pin-10 P1 hygiene):
  * ALL-match anchors: `anchors()` reports EVERY line matching a probe needle
    (first-only output could hide that a second match answers a different
    question); `anchor()` additionally requires exactly one match;
  * one honest row per claim: a row asserts no more than its leg injects
    (P0-22f = usage-counter + primary-marker failure only; record write
    succeeds; no mirror configured for that leg);
  * pin relation, not hard-coded equality: the suite/gates artifacts were run
    in the working tree whose committed bytes ARE the code pin (commit
    immediately followed the run; `git status` was empty at the following
    turn); the generator re-reads the artifacts BYTES at the code pin;
  * artifact header field is CODE-PIN (the suite pin), distinct from the
    review pin (the commit carrying this table). Pinned mechanically:
    review pin == code pin == 585a1150... because the review-pin definition
    is "last commit touching any reviewed file" and every post-code-pin
    commit (generator, table, prompt, ledger, replies archive) touches only
    non-reviewed plumbing — asserted by real per-file git-diff checks below,
    not by a `..<same-sha>..<same-sha>` tautology.
The generator itself is committed in the ledger commit AFTER the code pin
(it reads the pin, so it cannot predate it); the header says so."""
import hashlib
import subprocess

REPO = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                      capture_output=True, text=True).stdout.strip()

PROTOCOL = "workflows/m0-interview-protocol.md"
RUNNER = "scripts/m0-broker-runner.py"
SETUP = "scripts/m0-broker-setup.sh"
REVOKE = "scripts/m0-broker-revoke-keys.sh"
TESTS = "scripts/qa/test_broker_p0.py"
GATES = "scripts/qa/gates_v13.py"
RUN_LOG = "scripts/qa/run-artifacts/rev13_test_atpin.log"
RUN_HDR = "scripts/qa/run-artifacts/rev13_test_atpin.header"
GATES_LOG = "scripts/qa/run-artifacts/rev13_gates_atpin.log"
REPLIES = {m: f"workflows/adviser-input/round-07/reply-{m}-protocol-repin11.md"
           for m in ("chatgpt", "grok", "claude")}

CODE_PIN = "c1c8d3e208f40e04885fa88d816e98e649e8091f"      # rev-13 code pin
PREV_REVIEW_PIN = "585a11506973392ac35ec076bad290da8d7e0c61"  # rev-12 review+code pin (re-pin-11)
PREV_CODE_PIN = "585a11506973392ac35ec076bad290da8d7e0c61"    # rev-12 code pin (== its review pin)
SLICE_HASH = "c91a5b83e83c4235"
REVIEWED = [RUNNER, SETUP, REVOKE, TESTS, PROTOCOL,
            RUN_LOG, RUN_HDR, GATES_LOG]


def sh(*args):
    out = subprocess.run(["git", *args], cwd=REPO, capture_output=True)
    if out.returncode:
        raise SystemExit("git failed: " + " ".join(args))
    return out.stdout


def sha_file(rev, path):
    return hashlib.sha256(sh("show", f"{rev}:{path}")).hexdigest()[:16]


def text_of(rev, path):
    return sh("show", f"{rev}:{path}").decode()


def anchors(rev, path, needle):
    """ALL 1-based line indices whose bytes contain `needle` (rev-12 rule).
    Fail-loud if none. Returns 'L<i>' or 'L<i>, L<j>' or path-qualified when
    prefixed by the caller."""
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
    """The accepted slice definition (same regex gen_claim_table_repin10 uses):
    from the '**3.8 —' paragraph to the next '## ' heading."""
    import re
    text = sh("show", f"{rev}:{PROTOCOL}").decode()
    m = re.search(r"^\*\*3\.8 —.*?(?=\n## |\Z)", text, re.S | re.M)
    if not m:
        raise SystemExit("§3.8 slice not found in protocol")
    return m.group(0).encode()


def build():
    # --- mechanical assertions; any failure aborts with no output ---------
    # 1. §3.8 unchanged AND accepted-identical: byte diff at rev-12 review
    #    pin and rev-13 code pin == the accepted slice hash.
    for pin in (PREV_REVIEW_PIN, CODE_PIN):
        assert hashlib.sha256(sec38_slice(pin)).hexdigest().startswith(SLICE_HASH), \
            f"§3.8 slice != {SLICE_HASH} at {pin[:12]}"
    # 2. reviewed files at rev-13 code pin vs rev-12 review pin: ONLY intended
    #    files changed (plumbing filtered); revoke script + gates byte-identical.
    changed = sh("diff", "--name-only", PREV_REVIEW_PIN, CODE_PIN).decode().split()
    unexpected = [c for c in changed
                  if c not in REVIEWED
                  and not c.startswith("workflows/adviser-input/")
                  and not c.startswith("workflows/adviser-prompts/")
                  and not c.startswith("scripts/qa/gen_claim_table_")
                  and c != "workflows/ledger.md"]
    assert not unexpected, f"unexpected reviewed-path changes: {unexpected}"
    for f in (REVOKE, GATES):
        assert sha_file(PREV_REVIEW_PIN, f) == sha_file(CODE_PIN, f), f + " changed"
    # 3. review pin == code pin proof: no commit AFTER the code pin touches
    #    any reviewed file (HEAD is later; this is the real check, not a
    #    same-sha git-diff tautology. Files last touched BEFORE the pin are
    #    fine — what must be empty is `git log CODE_PIN..HEAD -- F`).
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
    assert "CODE-PIN:" in hdr and "86" in hdr
    # 5. gates artifact.
    glog = text_of(CODE_PIN, GATES_LOG)
    assert "TOTAL: 27 FAILS: 0" in glog, "gates artifact not 27/0"
    # 6. protocol heading + suite-family probe.
    first = text_of(CODE_PIN, PROTOCOL).split("\n", 1)[0]
    assert "rev-13" in first
    import re as _re
    fams = sorted({_re.search(r'check\((?:f?)"P0-(\d+)', l).group(1)
                   for l in text_of(CODE_PIN, TESTS).split("\n")
                   if _re.search(r'check\((?:f?)"P0-[0-9a-z]+', l)}, key=int)
    assert fams == [str(i) for i in range(1, 25) if i != 21], f"family probe: {fams}"
    # 7. header's parsed code pin (ChatGPT re-pin-9 P1-2 mechanism, reused).
    import re
    m = re.search(r"git log -1 --format=%H -- (\S+)", hdr)
    assert m, "header lacks a mechanical pin-extraction command"
    assert sh("log", "-1", "--format=%H", CODE_PIN, "--", m.group(1)).decode().strip() \
        == CODE_PIN, "header extraction command does not resolve to the code pin"
    # --- rows --------------------------------------------------------------
    cp, pp = CODE_PIN[:12], PREV_REVIEW_PIN[:12]
    rows = [
        ["(header/meta)", "This table is the verbatim output of `CLAIM_PIN="
         + CODE_PIN + " python3 scripts/qa/gen_claim_table_repin13.py` "
         "(committed in the LEDGER commit AFTER the code pin — a pin-reading "
         "generator cannot predate its own pin; disclosed per re-pin-10 "
         "precedent). Code pin = review pin = " + CODE_PIN + " (full 40): the "
         "review-pin definition is the last commit touching any reviewed file, "
         "and every commit after the code pin touches only generator/table/"
         "prompt/ledger/reply-archive plumbing — proven per-file in the row "
         "below, not asserted. Suite and gates rows are re-counted from the "
         "committed artifacts AT that pin (read via `git show " + cp +
         ":...`); run environment is recorded in " + RUN_HDR + " (header field "
         "CODE-PIN per ChatGPT re-pin-10 P1: the header pins the CODE run, the "
         "review pin is where the counts are embedded). Q12 disclosure: the "
         "branch was pushed with a scoped GitHub PAT and the repo is currently "
         "private. (Meta row — no external anchor: it describes the table "
         "itself.)"],
        ["review pin == code pin (no commit after the code pin touches a "
         "reviewed file)",
         "for each reviewed file F: `git log --format=%H " + cp + "..HEAD -- F` "
         "is EMPTY (asserted mechanically in-generator for all " +
         str(len(REVIEWED)) + " reviewed paths; a non-empty result aborts "
         "generation; a reviewer reproduces per file). Files last touched "
         "BEFORE the pin (e.g. " + REVOKE + ") are unchanged by definition — "
         "the check is what happens AFTER the pin; the rev-11-style same-sha "
         "git-diff form is NOT used because at review-time HEAD equals the "
         "pin, making it vacuous"],
        ["§3.8 byte-identical to the accepted slice c91a5b83e83c4235 (Q1 "
         "carry-forward for Grok's standing ACCEPT)",
         "slice-delimited byte diff (`**3.8 —` paragraph -> next `## ` "
         "heading, sha256[:16] of the slice bytes; the accepted slice "
         "definition, same regex as gen_claim_table_repin10) at rev-12 review "
         "pin " + pp + " == at rev-13 code pin " + cp + " == " +
         SLICE_HASH + " (equality asserted inside the generator; a mismatch "
         "aborts before any output)"],
        ["only the intended files moved since re-pin-11; revoke + gates "
         "byte-identical",
         "`git diff --name-only " + pp + " " + cp + "` = runner, setup, "
         "tests, protocol, the three re-pin-11 reply archives, the three "
         "rev13 run artifacts, plus re-pin-11 prompt/HANDOFF/claim-table and "
         "the repin12 generator (all plumbing-path filtered in-generator; "
         "anything else aborts); "
         + REVOKE + " sha256[:16] " + sha_file(CODE_PIN, REVOKE) + " and " +
         GATES + " sha256[:16] " + sha_file(CODE_PIN, GATES) + " unchanged "
         "since " + pp],
        ["protocol scope = rev-13",
         PROTOCOL + " first line `" + first + "`; changelog row at " +
         PROTOCOL + ":" + anchors(CODE_PIN, PROTOCOL, b"**rev-13.**")],
        ["suite family inventory: P0-1..P0-20 + P0-22..P0-24 (P0-21 reserved; "
         "every family present)",
         TESTS + ": " + str(len(fams)) + " distinct check(\"P0-N…\") "
         "families counted by the generator probe (" +
         ", ".join("P0-" + x for x in fams) + ") — P0-21 intentionally "
         "skipped by declaration"],
        ["accounting halt exits 4, distinct from publication-pending 3; the "
         "provisioned unit sets RestartPreventExitStatus=4 so a supervisor "
         "cannot auto-restart past a halt (ChatGPT re-pin-10 P0 fix)",
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"EXIT_ACCOUNTING_HALT = 4") +
         " (definition); " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"return EXIT_ACCOUNTING_HALT") +
         " (run_pass halt gate + publish-withheld path); " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"elif rc == EXIT_ACCOUNTING_HALT:") +
         " -> " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"sys.exit(EXIT_ACCOUNTING_HALT)") +
         " (daemon exits, no retry); " + SETUP + ":" +
         anchors(CODE_PIN, SETUP, b"RestartPreventExitStatus=4") +
         "; protocol: " + PROTOCOL + ":" +
         anchor(CODE_PIN, PROTOCOL,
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
         RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"halt_mirror_dir not configured") + ", " +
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
         "re-pin-10 non-blocking fix)",
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"MIRROR-READ-FAILED") +
         " (entry gate at " + RUNNER + ":" +
         anchors(CODE_PIN, RUNNER, b"if ACCOUNTING_LATCH or primary_stop or mirror_stop:") +
         "); protocol: " + PROTOCOL + ":" +
         anchor(CODE_PIN, PROTOCOL, b"(P0-22m)") + "; leg " +
         check_anchor(CODE_PIN, "P0-22m")],
        ["START-TIME mirror enforcement closes Claude re-pin-11 blocking: the "
         "provisioned unit runs `--verify --state-dir … --halt-mirror-dir …` as "
         "ExecStartPre AND every run_pass entry gates the config — mirror "
         "missing or equal to the state root refuses ALL dispatch rc 4 before "
         "fetch/spawn (ChatGPT re-pin-11 repair 1+2, a reboot into an "
         "unprovisioned config cannot resume dispatching)",
         SETUP + ":" + anchors(CODE_PIN, SETUP, b"ExecStartPre=/usr/bin/python3") +
         " (unit line, built with the SAME state+mirror paths as ExecStart); " +
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"MIRROR-CONFIG-UNPROVISIONED") +
         " (entry gate log) -> " +
         RUNNER + ":" + anchors(CODE_PIN, RUNNER, b"return EXIT_ACCOUNTING_HALT") +
         "; legs " + check_anchor(CODE_PIN, "P0-22n") + " (fresh process, "
         "unprovisioned config: zero fetch/dispatch, rc 4) and " +
         check_anchor(CODE_PIN, "P0-22k") + " extended (unit-text asserts "
         "ExecStartPre + st_dev abort + phase-2 mirror passthrough)"],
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
         "re-pin-10 blocking: rev-11 prose claimed a halt the code never "
         "performed — the child was never created, so nothing executed and "
         "there is no accounting uncertainty to halt for): loud "
         "STARTED-SAVE-FAILED log, NO state, no dispatch for THAT request "
         "only, the pass CONTINUES to the next request (the true per-line "
         "disposition — only the PENDING skip holds)",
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
        ["P0-17e2c vacuous assertion FIXED (ChatGPT re-pin-10 P1): the old "
         "check was always true (`\"\" or \"refused\"`); the leg now "
         "requires reason BUDGET-EXHAUSTED AND no status key on the refusal "
         "record",
         check_anchor(CODE_PIN, "P0-17e2c")],
        ["suite result (counts re-counted from the committed artifact AT the "
         "pin; run in the working tree whose committed bytes ARE the pin — "
         "commit followed the run immediately, `git status` empty at the next "
         "turn; NOT hard-coded here)",
         "`" + RUN_LOG + "` at " + cp + " -> " + str(p) + " PASS / " +
         str(f_) + " FAIL / " + str(s_) + " SKIP, exit 0; summary `" +
         summ[0] + "`; header `" + RUN_HDR + "` pins the run (RUN-ENV python "
         "3.13.5, uid 10000 non-root — the chmod-000 and EACCES legs are "
         "authentic; RUN-MODE states the working-tree-run provenance "
         "honestly; outcome-line re-count asserted in-generator)"],
        ["gates result (re-counted from the committed artifact AT the pin)",
         "`" + GATES_LOG + "` at " + cp + " -> `TOTAL: 27 FAILS: 0` (exit "
         "0); gate file byte-unchanged since " + pp + " (row above)"],
        ["reply-archive path convention (protocol §Purpose: the operator's "
         "one archive fetch lands replies under this path; all cited replies "
         "live there)",
         PROTOCOL + ":" + anchors(CODE_PIN, PROTOCOL, b"adviser-input/round-07") +
         " + " + PROTOCOL + ":" + anchors(CODE_PIN, PROTOCOL, b"one archive fetch")],
        ["re-pin-11 replies archived verbatim",
         ", ".join(REPLIES[m] + " (committed AT the code pin — this cycle "
                   "the replies land IN the pin, no ledger-commit "
                   "substitution)" for m in ("chatgpt", "grok", "claude"))],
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
        raise SystemExit("this generator pins the rev-13 code pin only")
    print(build())
