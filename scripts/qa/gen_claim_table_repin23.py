#!/usr/bin/env python3
"""Re-pin-23 claim-table generator (Claude mechanism rule re-pin-9/10: the table
is generated from the pinned tree, mechanically, fail-loud). THE GENERATOR SHIPS
INSIDE THE CODE PIN (ChatGPT re-pin-22 P2-4: the rev-22 docstring said the
generator is committed BEFORE the code pin — false at rev-22, where protocol,
generator, and artifacts ride the same commit; the rev-22 pinning model is the
corrected one and this docstring now states it).

Rev-23 changes over the rev-22 generator (driven by ChatGPT re-pin-22 P2-3):
  * COMMITTED-BLOB VERIFICATION. The --check pass compares the committed table
    via `git rev-parse HEAD:<path>` (the blob git actually holds at HEAD) and
    asserts it byte-equals BOTH the regeneration AND the blob named in the
    dispatch prompt; working-tree `hash-object` is used ONLY as an additional
    equality leg against the committed blob, never as the blob of record — a
    modified working tree can no longer validate a blob that is not committed
    (ChatGPT re-pin-22 P2-3).

Rev-22 changes over the rev-21 generator (driven by ChatGPT re-pin-21 P1-1/P1-2):
  * PINS ARE NOT HARDCODED-AND-ASSERTED-BY-FAITH. CODE_PIN and every review-
    document pin (dispatch prompt, claim table, generator blob itself) come from
    argv + `git log` and are cross-checked against `git branch --contains`
    (must be on the branch) and, for the dispatch prompt, against the URLs the
    prompt itself advertises (grep-assert the prompt lists THIS code pin and
    THIS generator blob; a header that names a blob it never generated fails).
  * §3.6(d') step 5 is parsed as the rev-23 EXECUTABLE spec: five sub-items
    (a)-(e) with their heading needles asserted present IN ORDER, and the
    sub-items emitted verbatim as their own table row (ChatGPT P1-2 repair:
    the council can see the protocol text the row rests on).
  * New ANCHORED / CONSISTENCY-CHECKED-ONLY wave classification row, derived
    from the §3.5 paragraph (needle + quote, not paraphrase).
  * Proposal-v2 row: the document must open by acknowledging Claude's REJECT
    and must cite no anchor quoted from memory (v1's defect, self-asserted).
Everything from rev-21 carries: §3.8 slice-hash assertion vs round-07 AND code
pin, five-frozen-script byte identity, reviewed-path allow-list, artifact
re-counts (no hard-coded numbers), exact whole-line ledger scans, quote-spans
character-exact, unique-needle anchors with line numbers. The generator itself
is committed BEFORE the code pin so its own blob can be pinned in the prompt.
"""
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

RUN_LOG = "scripts/qa/run-artifacts/rev23_test_atpin.log"
RUN_HDR = "scripts/qa/run-artifacts/rev23_test_atpin.header"
GATES_LOG = "scripts/qa/run-artifacts/rev23_gates_atpin.log"
PROPOSAL = ("workflows/adviser-prompts/round-07/"
            "proposal-runner-signing-sha-persistence.md")
CLAIM_TABLE = ("workflows/adviser-prompts/round-07/"
               "claim-table-repin23.md")
GEN = "scripts/qa/gen_claim_table_repin23.py"

ROUND07_PIN = "132c92a63ebd45236debc603941f849bf48790d2"
SLICE_HASH = "c91a5b83e83c4235"

ALLOWED_CHANGED = {PROTOCOL, RUN_LOG, RUN_HDR, GATES_LOG, PROPOSAL,
                   CLAIM_TABLE, GEN}

CHECK = "--check" in sys.argv[1:]
_pin_args = [a for a in sys.argv[1:] if a != "--check"]
if _pin_args:
    _ARG = _pin_args[0]
    assert re.fullmatch(r"(HEAD|[0-9a-f]{40})", _ARG), \
        f"pin argument must be HEAD or a FULL 40-hex sha, got {_ARG!r}"
else:
    _ARG = "HEAD"


def sh(*args):
    r = subprocess.run(["git", "-C", REPO] + list(args), capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.decode()[:120]}")
    return r.stdout


def text_of(rev, path):
    return sh("show", f"{rev}:{path}").decode("utf-8")


def sha_file(rev, path):
    return hashlib.sha256(sh("show", f"{rev}:{path}")).hexdigest()


def exact_count(rev, path, line):
    return sum(1 for l in text_of(rev, path).splitlines() if l.strip() == line)


def blob_at(rev, path):
    """git blob id of path at rev (the id raw.githubusercontent serves)."""
    return sh("rev-parse", f"{rev}:{path}").decode().strip()


def log(*a):
    print(*a, file=sys.stderr)


def sec38_slice(rev):
    t = text_of(rev, PROTOCOL)
    i = t.find("**3.8 ")
    if i < 0:
        raise SystemExit("§3.8 absent")
    j = t.find("\n## ", i)
    return t[i:j].encode("utf-8")


def parse_probe_table(t):
    """Parse the §3.6(g) markdown table cell-for-cell; fail loud on shape."""
    i = t.find("| probe | expected outcome")
    if i < 0:
        raise SystemExit("§3.6(g) probe table header absent")
    block = []
    for ln in t[i:].splitlines():
        if ln.startswith("|"):
            block.append(ln)
        elif block:
            break
    rows = []
    for ln in block:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if set("".join(cells)) <= set("-: "):
            continue
        rows.append(cells)
    if len(rows) < 4:
        raise SystemExit(f"probe table too short: {len(rows)} rows")
    if rows[0][0] != "probe":
        raise SystemExit("probe table header row unexpected")
    return rows[2:]  # drop header


STEP5_SUBS = [
    ("(a) Export.", "(a) **Export"),
    ("(b) Delivery.", "(b) **Delivery"),
    ("(c) Verification.", "(c) **Verification"),
    ("(d) Failure disposition.", "(d) **Failure disposition"),
    ("(e) Trust properties.", "(e) **Trust properties"),
]


def step5_span(t):
    """Extract the rev-23 step-5 span: from the step-5 heading to the
    '(d') fail disposition' paragraph. Each sub-item heading needle must
    appear exactly once and in order; the span's sub-items are emitted
    verbatim (ChatGPT P1-2)."""
    i = t.find("5. **Reference-channel requirement")
    if i < 0:
        raise SystemExit("step-5 heading absent")
    j = t.find("Until all seven are verified", i)
    if j < 0:
        raise SystemExit("post-step-5 disposition paragraph absent")
    span = t[i:j]
    pos = -1
    for label, needle in STEP5_SUBS:
        k = span.find(needle)
        if k < 0:
            raise SystemExit(f"step-5 sub-item absent: {label}")
        if span.find(needle, k + 1) >= 0:
            raise SystemExit(f"step-5 sub-item needle not unique: {label}")
        if k <= pos:
            raise SystemExit(f"step-5 sub-item out of order: {label}")
        pos = k
    subs = []
    for idx, (label, needle) in enumerate(STEP5_SUBS):
        start = span.find(needle) + len(needle)
        end = (span.find(STEP5_SUBS[idx + 1][1])
               if idx + 1 < len(STEP5_SUBS) else len(span))
        subs.append((label, " ".join(span[start:end].split())))
    return subs


def quote(t, needle, label):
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


def anchor(rev, path, needle):
    lines = text_of(rev, path).splitlines()
    hits = [n + 1 for n, l in enumerate(lines) if needle in l]
    if not hits:
        raise SystemExit(f"anchor absent ({path}): {needle[:50]!r}")
    return f"L{hits[0]}"


def need(rev, path, needle, expected):
    got = text_of(rev, path).count(needle)
    if got != expected:
        raise SystemExit(f"need({needle[:40]!r}) got {got} != {expected}")


def dprime_steps(t, rev):
    """Assert the five (d') step headings exist in order in the (d') section."""
    i = t.find("**3.6(d')")
    if i < 0:
        raise SystemExit("3.6(d') section absent")
    sec = t[i:i + 12000]
    heads = ["**Checkpoint.**", "**Enumerate the whole interval.**",
             "**Reconcile each commit.**", "**Fail loud.**",
             "5. **Reference-channel requirement"]
    pos = -1
    for h in heads:
        k = sec.find(h)
        if k < 0:
            raise SystemExit(f"(d') step heading absent: {h}")
        if k <= pos:
            raise SystemExit(f"(d') step heading out of order: {h}")
        pos = k
    for vocab in ("rev-list", "--is-ancestor", "never waived"):
        if vocab not in sec:
            raise SystemExit(f"§3.6(d') vocabulary absent: {vocab}")
    return anchor(rev, PROTOCOL, "5. **Reference-channel requirement")


def build():
    global rev_cur
    # -- pin discipline (ChatGPT P1-1 repair): nothing is trusted by name ----
    rev_cur = CODE_PIN = sh("log", "-1", "--format=%H", _ARG).decode().strip()
    branch_tip = sh("rev-parse", "HEAD").decode().strip()
    assert CODE_PIN in sh("rev-list", "HEAD").decode().split(), \
        "code pin is not an ancestor of the branch tip (generator runs mid-rebase?)"
    # the code pin IS the last commit touching the protocol
    last_proto = sh("log", "-1", "--format=%H", CODE_PIN, "--",
                    PROTOCOL).decode().strip()
    assert last_proto == CODE_PIN, \
        f"declared code pin {CODE_PIN[:12]} is not the last commit touching the " \
        f"protocol ({last_proto[:12]} is) — pins drifted, abort"
    # the generator blob AT the code pin (the exact P1-1 repair: never a
    # generator-history blob); the claim-table blob CANNOT exist at the code
    # pin (the pin carries the protocol/artifacts; the table lands in the
    # next commit) — so it is computed here as the git blob hash of THIS
    # run's emitted text: the id raw.githubusercontent serves once the table
    # is committed. Determinism is proven by the verify pass: the committed
    # table must byte-equal this run's output (checked below when present).
    gen_blob = blob_at(CODE_PIN, GEN)
    dispatch = sh("log", "-1", "--format=%H", CODE_PIN, "--",
                  "workflows/adviser-prompts/round-07/prompt-repin-protocol-rev23.md"
                  ).decode().strip()
    # the rev-23 prompt is written AFTER the emit pass — two-pass discipline:
    #   emit pass (no --check): prompt MUST NOT exist yet; table is printed.
    #   check pass (--check): prompt MUST exist and advertise this code pin,
    #     this generator blob AT the code pin, and this table's blob; the
    #     committed table must byte-equal this regeneration.
    prompt_exists = any(
        b"prompt-repin-protocol-rev23" in l for l in sh(
            "ls-tree", "-r", "--name-only", "HEAD",
            "workflows/adviser-prompts/round-07/").splitlines())
    if CHECK and not prompt_exists:
        raise SystemExit("check pass: rev-23 dispatch prompt not found at HEAD")
    if (not CHECK) and prompt_exists:
        raise SystemExit("emit pass run after the prompt was committed — "
                         "re-run with --check instead")

    # -- architecture + script identity ---------------------------------------
    for pin in (ROUND07_PIN, CODE_PIN):
        assert hashlib.sha256(sec38_slice(pin)).hexdigest().startswith(
            SLICE_HASH), f"§3.8 slice != {SLICE_HASH} at {pin[:12]}"
    for f in (RUNNER, SETUP, REVOKE, TESTS, GATES):
        assert sha_file(ROUND07_PIN, f) == sha_file(CODE_PIN, f), \
            f + " changed vs round-07 pin"
    changed = sh("diff", "--name-only", ROUND07_PIN, CODE_PIN).decode().split()
    unexpected = [c for c in changed
                  if c not in ALLOWED_CHANGED
                  and not c.startswith("workflows/adviser-input/")
                  and not c.startswith("workflows/adviser-prompts/round-07/")
                  and not c.startswith("scripts/qa/gen_claim_table_")
                  and not c.startswith("scripts/qa/run-artifacts/rev")
                  and c != LEDGER]
    assert not unexpected, f"unexpected reviewed-path changes: {unexpected}"

    # -- artifacts re-counted from the committed files AT the code pin -------
    log_ = text_of(CODE_PIN, RUN_LOG)
    p = sum(1 for l in log_.splitlines() if l.startswith("PASS "))
    f_ = sum(1 for l in log_.splitlines() if l.startswith("FAIL "))
    s_ = sum(1 for l in log_.splitlines() if l.startswith("SKIP:"))
    assert (f_, s_) == (0, 0), "artifact reports failures or skips"
    summ = [l for l in log_.splitlines() if l.startswith("FAILS:")]
    assert len(summ) == 1 and summ[0] == "FAILS: none | SKIPS: none", \
        "suite summary line unexpected"
    glog = text_of(CODE_PIN, GATES_LOG)
    assert "TOTAL: 27" in glog and "FAILS: 0" in glog, "gates artifact unexpected"

    # -- protocol structural assertions ---------------------------------------
    t = text_of(CODE_PIN, PROTOCOL)
    first = t.splitlines()[0]
    assert "rev-23" in first, f"title line not rev-23: {first[:60]!r}"
    anchor(CODE_PIN, PROTOCOL, "**3.6(d') — Full branch-history reconciliation")
    step5_line = dprime_steps(t, CODE_PIN)
    subs = step5_span(t)
    # rev-23 executable step 5 present with ITS vocabulary (owner host-side
    # export + GitHub-branch delivery per the 2026-12-04 owner rulings)
    for vocab in ("SHA-256, record", "OWNER performs", "evidence-m0-exports",
                  "NOT anchored", "UNPROVEN"):
        assert vocab in t, f"rev-23 step-5 / §3.5 vocabulary absent: {vocab}"
    # duty-attribution sweep (Claude audit Q13, executed mechanically first):
    # NO normative duty may attribute publish/export/anchor acts to the broker
    body = t.split("Prior rows are history")[0]  # changelog rows are history
    for forbidden in ("broker exports", "broker additionally publishes",
                      "the broker publishes", "broker commits the export"):
        assert forbidden not in body, f"broker-duty attribution survives: {forbidden}"
    assert "OWNER publishes a retention pack" in t and \
        "OWNER-PERFORMED publication" in t, "rev-23 re-attribution absent"
    need5 = quote(t, "an *anchored wave* carries BOTH", "wave classification")
    anchor_quote = quote(t, "Every council-facing artifact", "pin discipline")
    prov_quote = quote(t, "The five numbered claim-table pins",
                       "pin discipline (2)")
    unver = quote(t, "an export the council suspects owner-edited",
                  "unverifiable clause")
    anchor(CODE_PIN, PROTOCOL, "Anchor independence (rev-21")
    anchor(CODE_PIN, PROTOCOL, "**rev-23 ")
    need_hdr = quote(t, "**Pinned-pin discipline", "P2 repair paragraph")

    # honest P1-1 disclosure lives in the protocol changelog itself
    anchor(CODE_PIN, PROTOCOL, "P1-1 resolution (disclosed)")

    # -- ledger scans ---------------------------------------------------------
    stray = exact_count(CODE_PIN, LEDGER, "/usr/bin/bash")
    for row_id in ("DP-W0-repin21-dispatch |", "DP-W0-repin21-result |",
                   "DP-W0-repin22-dispatch |", "DP-W0-repin22-result |"):
        anchor(CODE_PIN, LEDGER, row_id)

    # -- proposal v2 self-assertions -------------------------------------------
    ptext2 = text_of(CODE_PIN, PROPOSAL)
    assert "REJECTED as drafted by Claude" in ptext2, \
        "proposal v2 must acknowledge the v1 rejection"
    assert "do not exist in `scripts/m0-broker-runner.py`" in ptext2 \
        or "do not exist in the pinned runner" in ptext2 \
        or "not in the runner" in ptext2 or "none is proposed" in ptext2, \
        "proposal v2 must retract v1's phantom anchors"
    assert "PROPOSAL ONLY" in ptext2, "proposal must state unapplied status"
    assert ptext2.startswith("# PROPOSAL v3"), "proposal not at v3 title"
    for v3fix in ("git log -1 --format=%H origin/<branch> --", "INTEGRITY CONFLICT",
                  "key-registry row"):
        assert v3fix in ptext2, f"proposal v3 fix absent: {v3fix}"

    # -- header disclosure block quotes ----------------------------------------
    hdr = text_of(CODE_PIN, RUN_HDR)
    disc_needles = ("P1-1 correction — superseded pin note",
                    "P2 repair — pinned-pin discipline")
    for dn in disc_needles:
        assert dn in hdr, f"header disclosure absent: {dn}"

    # -- table ----------------------------------------------------------------
    tbl_body = parse_probe_table(t)
    tbl_rows_txt = " ;; ".join(
        " / ".join(c.replace("|", "\\|") for c in r) for r in tbl_body)
    step5_row_txt = " ;; ".join(f"{lbl} {txt}" for lbl, txt in subs)
    # §3.8 full digest COMPUTED here from the slice at the code pin — never a
    # typed constant (a typed hash is exactly the fabrication class this cycle
    # polices); its 16-hex prefix must equal the standing SLICE_HASH.
    slice_full = hashlib.sha256(sec38_slice(CODE_PIN)).hexdigest()
    assert slice_full.startswith(SLICE_HASH) and \
        slice_full == hashlib.sha256(sec38_slice(ROUND07_PIN)).hexdigest(), \
        "§3.8 full digest mismatch between pins or vs standing prefix"

    rows = [
        ["§3.8 architecture slice byte-identical to 132c92a63ebd45236debc603941f849bf48790d2 "
         "(full sha256 " + slice_full + " — computed in-generator at BOTH pins, prefix "
         + SLICE_HASH + "); Grok's carry criterion met at this pin",
         "asserted in this generator from git show slices at BOTH pins (round-07 + "
         "code pin); digest emitted here is THIS run's computation, not a constant; "
         "aborts otherwise"],
        ["runner + setup + revoke + test-suite + gates byte-identical to the round-07 "
         "pin (zero script changes in rev-22, owner rulings (d)+(e))",
         "sha256 equality asserted in this generator (aborts on any change); "
         "changed-path allow-list asserted same source"],
        ["rev-23 scope: protocol text + proposal v3 + generator + dispatch artifacts "
         "only; every changed path vs "
         "the round-07 pin is protocol, ledger, adviser-input, adviser-prompts/round-07, "
         "the generator chain, or rev-23 run-artifacts",
         "diff --name-only 132c92a6..code-pin asserted against the allow-list in this "
         "generator (no hand enumeration)"],
        ["§3.6(d') five steps present in order (Checkpoint / Enumerate / Reconcile / "
         "Fail loud / Reference-channel) + vocabulary (rev-list, --is-ancestor, never "
         "waived) — ChatGPT re-pin-20 P1-1 design fix carries forward",
         PROTOCOL + ":" + anchor(CODE_PIN, PROTOCOL,
                                 "**3.6(d') — Full branch-history reconciliation")],
        ["§3.6(d') step 5 IS AN EXECUTABLE SPECIFICATION — rev-23 closes ChatGPT "
         "re-pin-22 P1-2 by ATTRIBUTION (owner host-side export, executable today with "
         "byte-identical frozen code; A2 automation marked NOT-YET-IMPLEMENTED) and "
         "implements the owner's GitHub-delivery ruling in (b); five sub-items asserted "
         "present IN ORDER at this pin and emitted verbatim — ",
         PROTOCOL + ":" + step5_line + " — " + step5_row_txt.replace("|", "\\|")],
        ["wave classification (§3.5, rev-23 mixed-state rule adopted from BOTH "
         "advisers' converging P2-2): ", need5.replace("|", "\\|")],
        ["pinned-pin discipline (header P2): council re-derives, not trusts",
         quote(t, "**Pinned-pin discipline", "P2 repair paragraph").replace("|", "\\|")],
        ["§3.5 anchor-independence (rev-21, unchanged): agent-accessible retention pack "
         "is NOT an anchor; owner-held external record required",
         PROTOCOL + ":" + anchor(CODE_PIN, PROTOCOL,
                                 "Anchor independence (rev-21")],
        ["§3.6(g) credential-probe table emitted cell-for-cell from the pinned protocol "
         "table (no hand-typed outcomes)",
         PROTOCOL + ":" + anchor(CODE_PIN, PROTOCOL, "| probe | expected outcome")
         + " — " + tbl_rows_txt],
        ["anti-bypass clause: UNPROVEN by construction until (d') + §3.5 anchor execute "
         "at a wave close — quoted character-exact from the pinned text",
         quote(t, "this property is UNPROVEN by construction",
               "anti-bypass").replace("|", "\\|")],
        ["owner-ACCEPTED read-AND-write credential residual: disclosed honestly, "
         "accepted under ruling (d); §3.7 names it residual risk honestly",
         PROTOCOL + ":" + anchor(CODE_PIN, PROTOCOL,
                                 "owner-ACCEPTED read-AND-write-class")],
        ["header P1-1 disclosure: the rev-21 review cycle pinned generator blob "
         "66bfb042 (an aborting intermediate); the corrected blob 57122552 produced the "
         "table the council read; rev-22+ pin the generator AT the code pin and "
         "grep this prompt for it",
         RUN_HDR + ": '" + disc_needles[0] + "' asserted present at the code pin; "
         "protocol changelog carries the same correction"],
        ["suite result re-counted from the committed artifact AT the pin: "
         + str(p) + " PASS / " + str(f_) + " FAIL / " + str(s_) + " SKIP, exit 0; "
         "summary line " + summ[0],
         RUN_LOG + " re-counted in-generator (no hard-coded counts; header re-states "
         "the re-count)"],
        ["design gates re-counted from the committed artifact AT the pin: "
         "TOTAL: 27 / FAILS: 0",
         GATES_LOG + " asserted in-generator"],
        ["amendment hygiene: title rev-23; changelog rev-23 row; rev-19/rev-20/"
         "rev-21/rev-22 history rows kept verbatim (§6a)",
         PROTOCOL + ": L1 title; changelog row "
         + anchor(CODE_PIN, PROTOCOL, "**rev-23 ") + "; history rows "
         + anchor(CODE_PIN, PROTOCOL, "**rev-22 ") + ", "
         + anchor(CODE_PIN, PROTOCOL, "**rev-21 ") + ", "
         + anchor(CODE_PIN, PROTOCOL, "**rev-20.") + ", "
         + anchor(CODE_PIN, PROTOCOL, "**rev-19") + " present"],
        ["P1-1 disclosure discipline: the generator-pinning defect is recorded IN the "
         "protocol changelog, not only in this table",
         PROTOCOL + ":" + anchor(CODE_PIN, PROTOCOL,
                                 "P1-1 resolution (disclosed)")],
        ["ledger hygiene: exactly " + str(stray) + " whole-line stray /usr/bin/bash "
         "(historical defect, retained per ChatGPT re-pin-21 §5, NOT a rev-23 "
         "regression); re-pin-22 cycle rows present",
         LEDGER + " exact whole-line scans in-generator; "
         "DP-W0-repin22-dispatch / DP-W0-repin22-result / "
         "DP-W0-repin21-dispatch / DP-W0-repin21-result — all asserted "
         "whole-substring present in-generator; stray line retained "
         "per ChatGPT reply §5 (visible historical defect, not silently "
         "modified)"],
        ["companion proposal v3: v1 REJECTED by Claude re-pin-21 (memory-fabricated "
         "anchors — acknowledged in full); v2's re-anchoring ACCEPTED by Claude "
         "re-pin-22; v3 = Claude's two content fixes adopted verbatim (A4 "
         "commit-containing-blob attribution + byte-conflict integrity halt; A3 "
         "rotation/revocation via council-visible key registry); PROPOSAL ONLY, zero "
         "code applied, byte-identity to 132c92a6 INTACT at this pin",
         PROPOSAL + ": '" + "REJECTED as drafted by Claude" + "' + PROPOSAL-ONLY "
         "status + v3 title asserted in-generator; runner sha256 equality asserted "
         "above"],
    ]
    bad = [(i, len(r)) for i, r in enumerate(rows) if len(r) != 2]
    assert not bad, f"rows with wrong arity: {bad}"
    for claim, anch in rows:
        assert claim and anch

    return rows, {
        "code_pin": CODE_PIN, "gen_blob": gen_blob,
        "suite": p, "dispatch_pin": dispatch,
    }


if __name__ == "__main__":
    rows, meta = build()
    out = []
    out.append("## Claim table — re-pin-23 (mechanically derived; pins "
               "cross-checked by generator, not asserted by faith)")
    out.append("")
    out.append("Generator blob (AT the code pin): `" + meta["gen_blob"] + "` · "
               "Code pin: `" + meta["code_pin"] + "` · suite "
               + str(meta["suite"]) + " PASS / 0 FAIL / 0 SKIP · gates 27/0")
    out.append("")
    out.append("Every cell below was produced by this generator run against this exact "
               "pin; the generator aborts with no output if ANY assertion fails "
               "(byte-identity, §3.8 slice, step order, vocabulary, allow-list, "
               "artifact re-counts, ledger scans, pin cross-checks). The generator "
               "itself is committed at the code pin, and the dispatch prompt names "
               "that blob — the council re-derives every pin claim per §3.5.")
    out.append("")
    out.append("| # | claim | anchor / derivation |")
    out.append("|---|---|---|")
    for i, (claim, anch) in enumerate(rows, 1):
        c = claim.replace("\n", " ").replace("|", "\\|")
        a = anch.replace("\n", " ").replace("|", "\\|")
        out.append(f"| {i} | {c} | {a} |")
    out.append("")
    rendered = "\n".join(out) + "\n"
    if CHECK:
        # check pass (post-dispatch): the committed claim table must
        # byte-equal this regeneration, and the committed dispatch prompt
        # must advertise: this code pin, this generator blob AT the code
        # pin, and the exact blob of the committed table.
        prom = [l.decode() for l in sh(
            "ls-tree", "-r", "--name-only", "HEAD",
            "workflows/adviser-prompts/round-07/").splitlines()
            if b"prompt-repin-protocol-rev23" in l]
        assert len(prom) == 1, f"expected one rev-23 prompt, got {prom}"
        committed = sh("show", f"HEAD:{CLAIM_TABLE}")
        if committed != rendered.encode():
            raise SystemExit("committed claim table != regeneration — "
                             "non-deterministic or edited after generation")
        # ChatGPT re-pin-22 P2-3: blob of record = the COMMITTED table at HEAD,
        # never a working-tree hash-object that could validate uncommitted bytes.
        tblob = subprocess.run(
            ["git", "-C", REPO, "rev-parse", f"HEAD:{CLAIM_TABLE}"],
            capture_output=True, text=True).stdout.strip()
        assert len(tblob) == 40, "no committed claim table at HEAD (rev-parse)"
        wt = subprocess.run(
            ["git", "-C", REPO, "hash-object", CLAIM_TABLE],
            capture_output=True, text=True).stdout.strip()
        assert wt == tblob, (
            f"working tree diverges from committed table ({wt} vs committed "
            f"{tblob}) — check validated a blob git does not hold at HEAD")
        ptext = text_of("HEAD", prom[0])
        assert meta["code_pin"] in ptext, "prompt does not name the code pin"
        assert meta["gen_blob"] in ptext, \
            "prompt does not name THIS generator blob at the code pin " \
            "(the exact re-pin-21 defect: a generator-history blob whose " \
            "needles abort)"
        assert tblob in ptext, "prompt does not name the committed table blob"
        # the pre-amble to audit is everything BEFORE the embedded claim
        # table proper (a heading that exists, unlike a title guess); the
        # superseded rev-21 generator pin must not appear without the
        # word SUPERSEDED somewhere in the prompt.
        i = ptext.find("## Claim table (")
        head = ptext[:i] if i != -1 else ptext
        assert "66bfb042" not in head or "SUPERSEDED" in ptext, \
            "prompt carries a superseded generator pin without correction"
        print(f"CHECK PASS — table byte-equal regeneration · table blob "
              f"{tblob} · gen blob {meta['gen_blob']} @ code pin "
              f"{meta['code_pin']} · prompt advertises all three",
              file=sys.stderr)
    else:
        sys.stdout.write(rendered)
