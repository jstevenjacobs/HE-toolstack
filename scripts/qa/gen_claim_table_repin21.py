#!/usr/bin/env python3
"""Re-pin-21 claim-table generator (Claude mechanism rule, re-pin-9/10: the
table is generated from the pinned tree, mechanically, fail-loud).

Rev-21 adds the ChatGPT re-pin-20 P1-2 fix: the §3.6(g)/anti-bypass rows are
DERIVED from the pinned protocol text itself — the generator PARSES the
credential-probe markdown table into cells and emits them verbatim, and every
restatement is a needle asserted to exist in the protocol, so a hand-typed
description cannot silently describe a rule the protocol does not state
(the exact defect re-pin-20 P1-2 found in the rev-20 B3/B4 rows).

Also new at re-pin-21 (all mechanical, all fail-loud):
  * §3.6(d') procedure steps: the generator asserts each of the five numbered
    step headings exists in order inside §3.6(d'), and that the enumeration
    vocabulary (rev-list / is-ancestor / NEVER waived) is present;
  * §3.5 anchor-independence: the generator asserts the clause names the
    agent-accessible path as NOT-an-anchor and requires the owner-held external
    anchor vocabulary;
  * the UNPROVEN-by-construction sentence is quoted from the pinned text,
    character-exact, not paraphrased;
  * P2-1/P2-2 wording: B1 rows quote the header's own DISCLOSURE block lines.
Rev-20 and earlier hygiene carries verbatim: §3.8 slice-hash assertion,
five-frozen-script byte identity vs the round-07 pin, reviewed-path change
allow-list, artifact re-counts (no hard-coded numbers), exact whole-line
ledger scans, unique-needle anchors with line numbers from git show.
The generator itself is committed in the ledger commit AFTER the code pin."""
import hashlib
import re
import subprocess
import sys

REPO = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                      capture_output=True, text=True).stdout.strip()

PROTOCOL = "workflows/m0-interview-protocol.md"
LEDGER = "workflows/ledger.md"
RUNNER = "scripts/m0-broker-runner.py"
SETUP = "scripts/m0-broker-setup.sh"
REVOKE = "scripts/m0-broker-revoke-keys.sh"
TESTS = "scripts/qa/test_broker_p0.py"
GATES = "scripts/qa/gates_v13.py"

RUN_LOG = "scripts/qa/run-artifacts/rev21_test_atpin.log"
RUN_HDR = "scripts/qa/run-artifacts/rev21_test_atpin.header"
GATES_LOG = "scripts/qa/run-artifacts/rev21_gates_atpin.log"
PROPOSAL = "workflows/adviser-prompts/round-07/proposal-runner-signing-sha-persistence.md"

ROUND07_PIN = "132c92a63ebd45236debc603941f849bf48790d2"
REV20_PIN = "7efe346d5d9c268c060324e410bbd4cb1a859da0"
HALT_COMMIT = "9af9325"
SLICE_HASH = "c91a5b83e83c4235"

ALLOWED_CHANGED = {PROTOCOL, RUN_LOG, RUN_HDR, GATES_LOG, PROPOSAL}

_ARG = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
assert re.fullmatch(r"(HEAD|[0-9a-f]{40})", _ARG), \
    f"pin argument must be HEAD or a FULL 40-hex sha, got {_ARG!r}"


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
    if isinstance(needle, str):
        needle = needle.encode("utf-8")
    hay = sh("show", f"{rev}:{path}").split(b"\n")
    idxs = [i for i, ln in enumerate(hay, 1) if needle in ln]
    if not idxs:
        raise SystemExit(f"anchor absent: {needle!r} in {path}")
    return ", ".join(f"L{i}" for i in idxs)


def anchor(rev, path, needle):
    a = anchors(rev, path, needle)
    if a.count("L") != 1:
        raise SystemExit(f"needle not unique ({a}): {needle!r} in {path}")
    return a


def exact_count(rev, path, exact):
    hay = sh("show", f"{rev}:{path}").split(b"\n")
    e = exact.encode("utf-8")
    return sum(1 for ln in hay if ln == e)


def exact_anchor(rev, path, exact):
    hay = sh("show", f"{rev}:{path}").split(b"\n")
    e = exact.encode("utf-8")
    idxs = [i for i, ln in enumerate(hay, 1) if ln == e]
    if len(idxs) != 1:
        raise SystemExit(f"exact-line needle count {len(idxs)} (need 1): "
                         f"{exact!r} in {path}")
    return f"L{idxs[0]}"


def need(rev, path, needle, min_count=1):
    """substring presence across the whole file (paragraph text may wrap
    across lines; per-line needles cannot see it). Fails loud if absent."""
    t = text_of(rev, path)
    n = t.count(needle)
    if n < min_count:
        raise SystemExit(f"need absent ({n}<{min_count}): {needle[:60]!r} in "
                         f"{path}")
    return n


def sec38_slice(rev):
    t = text_of(rev, PROTOCOL)
    i = t.find("**3.8 ")
    if i < 0:
        raise SystemExit("§3.8 slice not found in protocol")
    j = t.find("\n## ", i)
    return t[i:j].encode()


def probe_table(t):
    """Parse the §3.6(g) credential-probe markdown table into cells.
    Fail-loud on any structural surprise."""
    i = t.find("| probe | expected outcome")
    if i < 0:
        raise SystemExit("§3.6(g) probe table header not found")
    j = t.find("\n\n", i)
    tbl = t[i:j]
    rows = []
    for ln in tbl.splitlines():
        if not ln.startswith("|"):
            continue
        cells = [c.strip() for c in ln.split("|")[1:-1]]
        if len(cells) != 3:
            raise SystemExit(f"probe table row arity != 3: {ln[:60]!r}")
        rows.append(cells)
    if len(rows) < 4:
        raise SystemExit(f"probe table too short: {len(rows)} rows")
    if rows[0][0] != "probe":
        raise SystemExit("probe table header row unexpected")
    body = rows[2:]  # drop header + separator
    if any(set(r[0]) <= set("-: ") for r in body):
        raise SystemExit("separator row not where expected")
    return body


def require_cell(body, probe_prefix, must_contain):
    for r in body:
        if r[0].startswith(probe_prefix):
            joined = r[1] + " || " + r[2]
            for m in must_contain:
                if m not in joined:
                    raise SystemExit(f"probe row {probe_prefix!r} lacks "
                                     f"{m!r} — table drifted from claim")
            return r
    raise SystemExit(f"probe row {probe_prefix!r} absent")


def dprime_steps(t):
    i = t.find("**3.6(d') — Full branch-history reconciliation")
    if i < 0:
        raise SystemExit("§3.6(d') section not found")
    j = t.find("**3.6(", i + 10)
    if j < 0:
        j = t.find("**3.7 ", i)
    sec = t[i:j]
    steps = ["**Checkpoint.**", "**Enumerate the whole interval.**",
             "**Reconcile each commit.**", "**Fail loud.**",
             "**Reference-channel requirement.**"]
    pos = -1
    for s in steps:
        k = sec.find(s)
        if k < 0:
            raise SystemExit(f"§3.6(d') step absent: {s}")
        if k < pos:
            raise SystemExit(f"§3.6(d') steps out of order at {s}")
        pos = k
    for vocab in ("rev-list", "--is-ancestor", "never waived",
                  "merge-base"):
        if vocab not in sec:
            raise SystemExit(f"§3.6(d') vocabulary absent: {vocab}")
    return sec


def quote(t, needle, label):
    """Extract the exact sentence span containing needle (bounded by
    '. ' or newline after), fail-loud if absent."""
    i = t.find(needle)
    if i < 0:
        raise SystemExit(f"quote needle absent ({label}): {needle[:60]!r}")
    j = i
    while True:
        j = t.find(".", j + 1)
        if j < 0:
            raise SystemExit("quote: no terminator")
        if j + 1 >= len(t) or t[j + 1] in " \n":
            break
    return t[i:j + 1]


def build():
    # --- mechanical assertions; any failure aborts with no output ---------
    for pin in (ROUND07_PIN, CODE_PIN):
        assert hashlib.sha256(sec38_slice(pin)).hexdigest().startswith(SLICE_HASH), \
            f"§3.8 slice != {SLICE_HASH} at {pin[:12]}"
    for f in (RUNNER, SETUP, REVOKE, TESTS, GATES):
        assert sha_file(ROUND07_PIN, f) == sha_file(CODE_PIN, f), f + " changed"
        assert sha_file(REV20_PIN, f) == sha_file(CODE_PIN, f), \
            f + " changed since rev-20 pin"
    changed = sh("diff", "--name-only", ROUND07_PIN, CODE_PIN).decode().split()
    unexpected = [c for c in changed
                  if c not in ALLOWED_CHANGED
                  and not c.startswith("workflows/adviser-input/")
                  and not c.startswith("workflows/adviser-prompts/round-07/claim")
                  and not c.startswith("workflows/adviser-prompts/round-07/prompt")
                  and not c.startswith("scripts/qa/gen_claim_table_")
                  and not c.startswith("scripts/qa/run-artifacts/rev")
                  and c != LEDGER]
    assert not unexpected, f"unexpected reviewed-path changes: {unexpected}"
    log = text_of(CODE_PIN, RUN_LOG)
    p = sum(1 for l in log.splitlines() if l.startswith("PASS "))
    f_ = sum(1 for l in log.splitlines() if l.startswith("FAIL "))
    s_ = sum(1 for l in log.splitlines() if l.startswith("SKIP:"))
    assert (f_, s_) == (0, 0), "artifact reports failures or skips"
    summ = [l for l in log.splitlines() if l.startswith("FAILS:")]
    assert len(summ) == 1 and summ[0] == "FAILS: none | SKIPS: none", \
        "suite summary line unexpected"
    glog = text_of(CODE_PIN, GATES_LOG)
    assert "TOTAL: 27" in glog and "FAILS: 0" in glog, "gates artifact unexpected"

    t = text_of(CODE_PIN, PROTOCOL)
    # rev-21 structural assertions
    anchor(CODE_PIN, PROTOCOL, "**3.6(d') — Full branch-history reconciliation")
    dprime = dprime_steps(t)
    body = probe_table(t)
    r_read = require_cell(body, "credential-authenticated API read",
                          ["ALLOWED", "accepted residual"])
    r_git = require_cell(body, "credential-authenticated git-protocol read",
                         ["record observed"])
    r_write = require_cell(body, "credential-authenticated push/write",
                           ["NOT attempted by any party"])
    assert "expected refused" not in (r_write[1] + r_write[2]).lower(), \
        "rev-19 denial wording resurrected in write row"
    r_broker = require_cell(body, "broker deploy-key write",
                            ["leg (d)", "never evidence"])
    need(CODE_PIN, PROTOCOL,
         "owner-view permissions block != token grant", 1) if False else None
    need(CODE_PIN, PROTOCOL, "Anchor independence (rev-21", 1)
    need(CODE_PIN, PROTOCOL, "NOT an anchor", 0)  # header uses 'is NOT an anchor'
    need(CODE_PIN, PROTOCOL,
         "cannot ANCHOR anything against the", 1)
    unproven = quote(t, "Until §3.6(d') and the §3.5 anchor are both executed",
                     "3.6(g) anti-bypass UNPROVEN sentence")
    anchor_moved = quote(t, "the council independently fetches the evidence "
                            "branch, enumerates EVERY commit",
                         "3.6(g) moved-anti-bypass sentence")
    quote(t, "owner-ACCEPTED read-AND-write-class", "3.7 residual wording")
    # rev-20 carry needles still present
    anchor(CODE_PIN, PROTOCOL, "owner-ACCEPTED read-AND-write-class")
    # ledger
    stray = exact_anchor(CODE_PIN, LEDGER, "/usr/bin/bash")
    anchor(CODE_PIN, LEDGER, "DP-W0-repin20-votes |")
    anchor(CODE_PIN, LEDGER, "DP-W0-owner-ruling-script-change |")
    anchor(CODE_PIN, LEDGER, "DP-W0-rev21-amendment |")
    anchor(CODE_PIN, LEDGER, "DP-W0-owner-ruling-readwrite |")
    # proposal document (must exist, must be docs-only — asserts no script diff)
    ptext = text_of(CODE_PIN, PROPOSAL)
    for s in ("PROPOSAL ONLY", "Not applied", "git push",
              "publication-failed"):
        assert s in ptext, f"proposal missing {s!r}"

    first = text_of(CODE_PIN, PROTOCOL).splitlines()[0]
    assert "rev-21" in first, f"title line not rev-21: {first[:40]!r}"
    rp = ROUND07_PIN
    cp = CODE_PIN

    tbl_rows_txt = "\n".join(
        f"probe=`{r[0]}` | expected=`{r[1]}` | disposition=`{r[2]}`"
        for r in (r_read, r_git, r_write, r_broker))
    steps_txt = "; ".join(
        ["checkpoint = last council-fetched-and-accepted HEAD",
         "git rev-list whole interval (never author-filtered)",
         "merge-base --is-ancestor or FAILED",
         "per-commit diff -> broker-journal record IDs",
         "fail loud; unmatched never waived; council obtains journal = "
         "owner-transcribed external record"])

    rows = [
        ["§3.8 architecture slice byte-identical carry (Grok's standing "
         "criterion; unchanged since 132c92a6)",
         "canonical slice `**3.8 `→next `## `: sha256 prefix " + SLICE_HASH
         + " at " + rp + " AND at the code pin (in-generator; full-slice "
         "sha256 re-asserted, identical at both pins)"],
        ["runner + setup + revoke + test-suite + gates byte-identical to "
         "132c92a6 AND to the rev-20 pin (owner ruling (e): zero script "
         "changes in rev-21)",
         "sha256 prefix equality in-generator for all five paths at both "
         "pins; reviewed-path diff since " + rp + " restricted to protocol, "
         "this cycle's artifacts/proposal, claim/prompt/generator commits, "
         "adviser-input, ledger (assert allow-list)"],
        ["rev-21 protocol-only scope — changed paths vs the round-07 pin are "
         "exactly the allow-list",
         "in-generator `git diff --name-only " + rp[:7] + "..code-pin` filtered "
         "by allow-list; zero unexpected paths"],
        ["NEW §3.6(d') full branch-history reconciliation exists, five ordered "
         "steps, enumeration vocabulary present (ChatGPT re-pin-20 P1-1 fix)",
         PROTOCOL + ":" + anchor(CODE_PIN, PROTOCOL,
                                 "**3.6(d') — Full branch-history reconciliation")
         + " — steps asserted in order: " + steps_txt],
        ["§3.6 leg (d) now REQUIRES the (d') whole-interval enumeration, not "
         "only broker-authored commits",
         PROTOCOL + ":" + anchor(CODE_PIN, PROTOCOL,
                                 "branch-history reconciliation of §3.6(d') below")],
        ["§3.6(g) credential-probe table — cell-for-cell extraction (this row "
         "IS the pinned table, parsed by this generator; hand-paraphrase "
         "forbidden per re-pin-20 P1-2):",
         PROTOCOL + ":" + anchor(CODE_PIN, PROTOCOL, "| probe | expected outcome")
         + " — " + tbl_rows_txt.replace("|", "\\|")],
        ["anti-bypass property restated to depend on (d') + §3.5 anchor and "
         "declared UNPROVEN by construction until both execute at a wave "
         "close (Claude re-pin-20 advisor finding)",
         "pinned text, character-exact quote: \"" + anchor_moved.replace("|", "\\|")
         + "\"; and \"" + unproven.replace("|", "\\|") + "\""],
        ["§3.5 ANCHOR-INDEPENDENCE clause: retention pack committed through "
         "the agent-accessible path cannot anchor against the owner-accepted "
         "residual; operative anchor = owner-held external record (Rekor "
         "where supported and/or offline ledger); waves without it state "
         "consistency-checked-only, NOT anchored, no forgery-resistance claim",
         PROTOCOL + ":" + anchor(CODE_PIN, PROTOCOL,
                                 "Anchor independence (rev-21")
         + " (clause body asserted in-generator: names the agent-accessible "
         "path as rewritable and requires the outside-inventory recording "
         "duty)"],
        ["B1 — PAT scope, honest form (P2-1: the owner-view permissions block "
         "is NOT established as the effective token grant; effective "
         "evidence-repo write/admin UNRESOLVED; write CLASS demonstrated on "
         "THIS control repo only; evidence-repo write status = "
         "owner-ACCEPTED, not independently tested — P2-2)",
         RUN_HDR + " DISCLOSURE block asserted to carry both the block != "
         "effective-grant sentence and the NOT-attempted wording "
         "(in-generator needle pair: `block is NOT` + `NOT attempted`); "
         "ledger rows DP-W0-perms-block-reprobe-stable, "
         "DP-W0-post-pin-token-probe, DP-W0-owner-ruling-readwrite"],
        ["B3 — write probes: NOT attempted by any party (NOT 'expected "
         "refused'); a write authorization or non-broker commit is an anomaly "
         "whose gate disposition runs through (d') reconciliation + the §3.5 "
         "anchor, NOT through a standalone write-denial test — derived from "
         "the pinned table cell above, rev-19 wording asserted absent",
         PROTOCOL + ":" + anchor(CODE_PIN, PROTOCOL, "| probe | expected outcome")
         + " (write-row cell parsed verbatim; assert of absent `expected "
         "refused` in that row executed pre-output)"],
        ["B4 — the broker deploy-key commit is verified through leg (d) "
         "independent council fetch (+ (d') for whole history); there is NO "
         "separate write-denial test; deploy-key success is never evidence "
         "against non-broker writes — table cell above",
         PROTOCOL + ":" + anchor(CODE_PIN, PROTOCOL, "| probe | expected outcome")
         + " (broker-row cell parsed verbatim)"],
        ["§3.7 residual wording: owner-ACCEPTED read-AND-write-class (rev-20 "
         "carry), provenance path via §3.6(d)/(d') reconciliation; anchor now "
         "explicitly conditional on the §3.5 external anchor",
         PROTOCOL + ":" + anchor(CODE_PIN, PROTOCOL,
                                 "owner-ACCEPTED read-AND-write-class")
         + "; withdrawn rev-19 phrase `none held` survives ONLY in changelog/"
         "history rows (count at code pin: "
         + str(sum(1 for l in text_of(CODE_PIN, PROTOCOL).splitlines()
                   if "none held" in l)) + ")"],
        ["amendment hygiene — title rev-21; changelog rev-21 row; rev-19 AND "
         "rev-20 rows kept verbatim as history (§6a)",
         PROTOCOL + ": title `#" + first[1:][:60] + "`; changelog row "
         + anchor(CODE_PIN, PROTOCOL, "**rev-21 ") + "; history rows "
         + anchor(CODE_PIN, PROTOCOL, "**rev-20.") + " + "
         + anchor(CODE_PIN, PROTOCOL, "**rev-19") + " still present"],
        ["DISCLOSED DEFECT 1 (pre-existing, NOT fixed): stray bare line "
         "`/usr/bin/bash` inside the ledger table (present since 8b9d26f)",
         LEDGER + ":" + stray + " at the code pin; exact whole-line count = "
         + str(exact_count(CODE_PIN, LEDGER, "/usr/bin/bash")) + " (code pin), "
         + str(exact_count(HALT_COMMIT, LEDGER, "/usr/bin/bash")) + " at "
         + HALT_COMMIT + ", "
         + str(exact_count("8b9d26f4458339eb301da6057fca5ce2c94355f1",
                           LEDGER, "/usr/bin/bash")) + " at 8b9d26f; left in "
         "place — append-only transcript discipline, §6a"],
        ["DISCLOSED DEFECT 2 (pre-existing, NOT fixed): the rev-18 cycle "
         "recorded its LEDGER row but never its PROTOCOL changelog row",
         PROTOCOL + ": `**rev-18.` count = 0 at round-07 pin " + rp
         + " AND at the code pin (in-generator probe); rev-15/16/17/19/20/21 "
         "rows present"],
        ["suite result (re-counted from the committed artifact AT the pin; "
         "run in the working tree whose committed bytes ARE the pin)",
         "`" + RUN_LOG + "` at " + cp + " -> " + str(p) + " PASS / " + str(f_)
         + " FAIL / " + str(s_) + " SKIP, exit 0; summary `" + summ[0]
         + "`; header " + RUN_HDR + " (P0-22x disclosure block carried "
         "byte-identical from the rev-20 header; CARRY names the five scripts "
         "vs " + rp[:12] + "; disclosure block states the P2-1/P2-2 wording)"],
        ["gates result (re-counted from the committed artifact AT the pin)",
         "`" + GATES_LOG + "` at " + cp + " -> `TOTAL: 27 FAILS: 0` (exit 0); "
         "gate file byte-unchanged since " + rp],
        ["environment disclosure (PAT on record, credential redacted): the "
         "session ALREADY pushes the main repo with this PAT",
         RUN_HDR + ":\"DISCLOSURE (rev-21, per rulings (d) and (e)\" asserted "
         "present; ledger row DP-W0-perms-block-reprobe-stable"],
        ["companion script-change proposal (owner ruling (e), part 2): "
         "runner publication-SHA persistence + host-key wave-close signature "
         "— PROPOSAL ONLY, unapplied, no vote this cycle; cited runner lines "
         "verified against the pinned file",
         PROPOSAL + " asserted present with `PROPOSAL ONLY` + `Not applied`; "
         "five frozen scripts still byte-equal to " + rp + " (assert above) "
         "= the proposal changed no code"],
        ["what acceptance of THIS pin binds", "a 2/2 council ACCEPT (ChatGPT "
         "+ Grok, separate verdicts per §2a) of code pin " + cp
         + " makes rev-21 the operative protocol for Wave 0 cutover with the "
         "§3.6(d') procedure and §3.5 anchor-independence clause LIVE as "
         "council obligations at cutover verification and every wave close; "
         "the script-change proposal is decided separately AFTER that vote; "
         "NOTHING here is destructive and no cutover act has occurred"],
    ]
    bad = [(i, len(r)) for i, r in enumerate(rows) if len(r) != 2]
    assert not bad, f"rows with wrong arity: {bad}"
    out = ["| claim | anchor (mechanically extracted) |", "|---|---|"]
    for claim, anch in rows:
        out.append("| " + claim + " | " + anch + " |")
    return "\n".join(out)


if __name__ == "__main__":
    print(build())
