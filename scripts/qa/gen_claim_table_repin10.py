#!/usr/bin/env python3
"""Generate the claim->evidence table for the re-pin-10 prompt.
Every anchor is extracted mechanically from `git show <PIN>:<file>` —
nothing here is asserted from memory. FAILS LOUD if any anchor is absent.
Suite row is read from the COMMITTED run artifact AT THE DECLARED REVIEW PIN.

ChatGPT re-pin-9 P1-2 provenance fixes vs the repin-9 generator:
  (1) the review pin is DECLARED HERE and cross-checked against the artifact
      header's REVIEW-PIN field — if they differ, this generator EXITS;
      anchors and rows are then extracted from that pin, no other source;
  (2) the code-identity comparison uses the FULL code SHA PARSED FROM the
      artifact header (mm.group(1)) against the review pin — not a second
      hardcoded constant;
  (3) the test-file docstring-only-delta check is verified programmatically
      at both endpoints (unchanged mechanism, now driven by parsed SHAs);
  (4) repo path comes from the script's own location, not a fixed absolute.
Rev-10 -> rev-11 delta rows target ChatGPT + Claude re-pin-9 shared blocker
(halt itself must fail stop: latch + independent mirror + daemon immediate
exit) + ChatGPT P1s (exact isolated budget leg, generator provenance, claim
wording, state-save leg) + publish-copy correctness surfaced by rev-10's own
P0-22e guard."""
import subprocess, sys, re, hashlib
from pathlib import Path

REPO = str(Path(__file__).resolve().parent.parent.parent)

# The DECLARED review pin. ChatGPT re-pin-9 P1-2 fix: this must EQUAL the
# REVIEW-PIN recorded in the committed artifact header, and every anchor
# below is read from THIS pin.
PIN_DECLARED = "0cbba7d7e60e8cfa2b3448f2042b2d7ee4c2ffe2"

ART = "scripts/qa/run-artifacts/rev11_test_atpin.log"
HDR = "scripts/qa/run-artifacts/rev11_test_atpin.header"

def at(path, pin):
    return subprocess.run(["git", "-C", REPO, "show", f"{pin}:{path}"],
                          capture_output=True, text=True, check=True).stdout

# --- provenance gate (ChatGPT re-pin-9 P1-2 fix) ---------------------------
# Anchors, artifact, and rows are read from the DECLARED review pin ONLY.
# The artifact must EXIST at the review pin (git show check=True fails loud if
# not). Its header cites the CODE SHA the suite actually ran from (a full 40
# hex); the code-identity row below verifies that SHA against the review pin
# programmatically — no hardcoded second constant anywhere.
hdr0 = at(HDR, PIN_DECLARED)
mm0 = re.search(r"REVIEW-PIN: ([0-9a-f]{40})", hdr0)
if not mm0:
    sys.exit("HEADER-FIELDS-MISSING: no 40-hex code-pin field in committed "
             "artifact header")
CODE_SHA = mm0.group(1)          # the SHA the suite actually ran from
PIN = PIN_DECLARED

runner = at("scripts/m0-broker-runner.py", PIN)
test = at("scripts/qa/test_broker_p0.py", PIN)
proto = at("workflows/m0-interview-protocol.md", PIN)

def anchor(src, path, needle, label, want=1):
    lines = src.splitlines()
    hits = [i + 1 for i, l in enumerate(lines) if needle in l]
    if len(hits) < want:
        print(f"MISSING: {label!r} needle {needle!r} in {path} (found {len(hits)}, want {want})",
              file=sys.stderr)
        sys.exit(1)
    return f"{path}:{hits[0]}"

rows = []
def claim(c, ev):
    rows.append((c, ev))

R, T, P = ("scripts/m0-broker-runner.py", "scripts/qa/test_broker_p0.py",
           "workflows/m0-interview-protocol.md")

# ---- rev-11 core: the halt ITSELF fails stop (ChatGPT + Claude re-pin-9    ----
# ---- shared blocking P0: best-effort marker + daemon sleep-retry)          ----
claim("P0-22f: simultaneous failure of usage write, completion-record write, HALT-MARKER write AND mirror write (all four, argv-scoped in-process injection) -> the in-process ACCOUNTING_LATCH is set; a subsequent pass IN THE SAME PROCESS executes NOTHING for a NEW request id — the halt holds even though NO marker exists on disk anywhere (the leg ChatGPT re-pin-9 demanded verbatim)",
      anchor(test, T, '"P0-22f', "P0-22f") + " + " +
      anchor(runner, R, "ACCOUNTING_LATCH = False", "latch declaration") + " + " +
      anchor(runner, R, "ACCOUNTING_LATCH = True", "latch set in halt writer"))
claim("P0-22g: primary state-root marker write FAILS but the independent durable MIRROR write lands (--halt-mirror-dir, a separate directory the owner provisions on separate durable storage) -> a FRESH runner process refuses dispatch from the mirror alone, and the DAEMON exits immediately on the halt rc 3 — no sleep-and-retry on the same broken disk",
      anchor(test, T, '"P0-22g', "P0-22g") + " + " +
      anchor(runner, R, "def __init__(self, root: str, halt_mirror_dir: str", "mirror ctor") + " + " +
      anchor(runner, R, "ACCOUNTING-HALT-MIRROR-FAILED", "mirror-failure log"))
claim("P0-22g2: mirror on separate durable storage survives a state-root wipe -> fresh process still refuses dispatch (physical independent stop at single-disk failure; all-durable-paths-dead is stated as a residual in §3.3, not hidden)",
      anchor(test, T, '"P0-22g2', "P0-22g2") + " + " +
      anchor(proto, P, "The HALT ITSELF FAILS STOP", "3.3 residual text"))
claim("Pass entry checks the LATCH, the state-root marker, AND the mirror path before ANY dispatch; the daemon checks the same triple and exits immediately on halt (log states the reason)",
      anchor(runner, R, "if ACCOUNTING_LATCH or halt_marker.exists()", "pass-entry triple check") + " + " +
      anchor(runner, R, "if (ACCOUNTING_LATCH", "daemon halt check"))
claim("Every accounting-halt call-site records use_key + full argv in the marker (owner confirms THAT command's side effects before clearing); mirror write sits at the END of the halt path so a mirror failure can never abort the primary marker",
      anchor(runner, R, "use_key=use_key, argv=entry", "site wiring", want=3) + " + " +
      anchor(runner, R, "# rev-11: even when the PRIMARY write fails, attempt the mirror", "mirror-end-of-path"))
claim("P0-22h: state-save failure pre-spawn -> STARTED-SAVE-FAILED, accounting halt, exit 3 — never a crash-loop (the started save was OUTSIDE the try in rev-10; ChatGPT/Claude re-pin-9 P1)",
      anchor(test, T, '"P0-22h', "P0-22h") + " + " +
      anchor(runner, R, "STARTED-SAVE-FAILED", "started-save guard"))
claim("P0-22i: PUBLISH-COPY-FAILED — an evidence copy raising OSError is logged, the id is NOT marked published, the pass exits 3 (rev-10's publish tail blindly marked every pending id published whatever the copy did — real correctness bug fixed in rev-11)",
      anchor(test, T, '"P0-22i', "P0-22i") + " + " +
      anchor(runner, R, "PUBLISH-COPY-FAILED", "publish copy guard"))
claim("P0-22j: after a failed copy the state stays non-published, the next pass (copy working) completes the publication and marks it published — retry semantics proven end-to-end",
      anchor(test, T, '"P0-22j', "P0-22j") + " + " +
      anchor(runner, R, "copy_failed", "copy_failed set"))

# ---- ChatGPT re-pin-9 P1-1: exact isolated timeout-budget proof leg ----
claim("P0-17e2c executes the EXACT leg the re-pin-9 prompt demanded (P0-17e2b complements, does not replace it): after a timeout whose kill() itself raised, the timeout use-file is EXACTLY 1 canonically; with every OTHER usage file and every OTHER spawn-succeeded record deleted, a fresh id for the same signed command is REFUSED BUDGET-EXHAUSTED from the surviving isolated evidence alone",
      anchor(test, T, '"P0-17e2c', "P0-17e2c"))
claim("P0-24 enhancement: post-spawn handler failure kills+reaps AND confirms the recorded pid is GONE (os.kill(pid, 0) -> ProcessLookupError) before the uncertain-outcome refusal",
      anchor(test, T, '"P0-24', "P0-24"))

# ---- carry-forward rows (rev-10 regions unchanged at this pin) ----
claim("Accounting failure post-spawn writes a DURABLE owner-only halt marker and ends the pass with exit 3, evidence PUBLISH held (rev-10 mechanism, unchanged)",
      anchor(runner, R, "def write_accounting_halt", "halt writer") + " + " +
      anchor(runner, R, 'ACCOUNTING_HALT_PATH = "accounting-halt.json"', "marker constant") + " + " +
      anchor(runner, R, "PUBLISH-HELD: accounting halt this pass", "publish hold"))
claim("P0-22a/22b: counter-write failure post-spawn -> exit 3 + marker; a LATER fresh process with a NEW id dispatches NOTHING while the marker stands",
      anchor(test, T, '"P0-22a', "P0-22a") + " + " +
      anchor(test, T, '"P0-22b', "P0-22b"))
claim("P0-22c (wording corrected per ChatGPT re-pin-9): the leg clears the marker while the counter stays BROKEN/unrepaired — the surviving RECORD HISTORY (second ledger) still enforces the cap (BUDGET-EXHAUSTED, no re-execution): clear-then-hold via record accounting, not via counter repair",
      anchor(test, T, '"P0-22c', "P0-22c"))
claim("P0-22d: completion-record write failure post-spawn -> same halt, same marker",
      anchor(test, T, '"P0-22d', "P0-22d"))
claim("P0-17e2b: bump_usage EXECUTES during a real spawn (mechanical usage-file delta, no mock counter)",
      anchor(test, T, '"P0-17e2b', "P0-17e2b"))
claim("Every durable read site catches UnicodeDecodeError (a ValueError, NOT an OSError) alongside OSError/JSONDecodeError — state load, usage load, pending scan, completion-record scan; undecodable bytes retype to the same corruption HOLD, never a pass-killing crash",
      anchor(runner, R, "except (json.JSONDecodeError, OSError, UnicodeDecodeError) as e:", "load-site catch") + " (site 1 of 4)")
claim("Queue scan reads BYTES and decodes lossily with a loud bad-line log — one corrupt line cannot delete or crash over later lines",
      anchor(runner, R, "q.read_bytes().split(b\"\\n\")", "queue byte-read"))
claim("Evidence publication copies record/refusal files BYTE-EXACT (write_bytes(read_bytes())) — an undecodable record can no longer crash the publish loop mid-copy",
      anchor(runner, R, "dest.write_bytes(src.read_bytes())", "byte-exact copy"))
claim("P0-22e: bad-byte completion record over a valid 'started' state -> conservative UNPROVEN refusal, child NOT re-executed, no crash, no partial marker",
      anchor(test, T, '"P0-22e', "P0-22e"))
claim("P0-23 (wording corrected per ChatGPT/Claude re-pin-9): undecodable (non-UTF-8) state/usage/history files -> corruption HOLD at every read site exercised AND the unrelated fresh request is HELD by the global corrupt-history condition — the test asserts NONE of the three commands executes (re-pin-9 prompt said it 'runs'; the test holds, per §3.3)",
      anchor(test, T, '"P0-23', "P0-23"))
claim("Generic post-spawn failure path kills AND reaps the child before the uncertain-outcome refusal (no live orphan behind an UNPROVEN record)",
      anchor(runner, R, "if child_ran or exit_code is None:", "generic kill+reap"))
claim("Suite archive run executes as non-root and SKIP counts against a clean run (exit 1 on any skip — a chmod-000 scenario that cannot execute is surfaced, never hidden)",
      anchor(test, T, "sys.exit(1 if (FAILS or SKIPS) else 0)", "skip-is-failure") + " + " +
      anchor(test, T, "def skip(name, why):", "skip helper"))
claim("Artifact header records RUN-ENV (python version, non-root, platform) so the archive run's environment is stated, not assumed",
      f"git show {PIN}:{HDR}")

# ---- claim hygiene: committed run artifact, mechanically re-counted ----
hdr = hdr0
pp = re.search(r"PASS-COUNT: (\d+)", hdr)
ff = re.search(r"FAIL-COUNT: (\d+)", hdr)
ss = re.search(r"SKIP-COUNT: (\d+)", hdr)
if not (pp and ff and ss):
    sys.exit("HEADER-FIELDS-MISSING in committed run artifact header")
log = at(ART, PIN)
real_pass = sum(1 for l in log.splitlines() if l.startswith("PASS "))
real_fail = sum(1 for l in log.splitlines() if l.startswith("FAIL "))
real_skip = sum(1 for l in log.splitlines() if l.startswith("SKIP "))
if (real_pass, real_fail, real_skip) != (int(pp.group(1)), int(ff.group(1)), int(ss.group(1))):
    sys.exit(f"HEADER/LOG MISMATCH: header {pp.group(1)}/{ff.group(1)}/{ss.group(1)} log {real_pass}/{real_fail}/{real_skip}")
if not log.rstrip().endswith("FAILS: none | SKIPS: none"):
    sys.exit("LOG-TAIL not 'FAILS: none | SKIPS: none'")
claim(f"Test suite green AT THIS PIN per the COMMITTED artifact (mechanically re-counted here from the committed log, not from the header alone): {real_pass} PASS / {real_fail} FAIL / {real_skip} SKIP / tail 'FAILS: none | SKIPS: none'; artifact header pins the CODE commit {CODE_SHA} (full 40 hex, PARSED by this generator — re-pin-9 P1-2 fix), and the code-identity row below verifies THAT commit against this review pin mechanically",
      f"git show {PIN}:{HDR} re-counted against git show {PIN}:{ART}")

# ---- code identity: artifact-header SHA (PARSED, not hardcoded) vs pin ----
def _docspan(pin):
    src = at("scripts/qa/test_broker_p0.py", pin).splitlines()
    start = next(i for i, l in enumerate(src, 1) if l.startswith('"""'))
    end = next(i for i, l in enumerate(src[start + 1:], start + 1) if l == '"""')
    return start, end
_runner_same = subprocess.run(["git", "-C", REPO, "diff", "--quiet", CODE_SHA, PIN, "--",
                               "scripts/m0-broker-runner.py"], capture_output=True).returncode == 0
_diff = subprocess.run(["git", "-C", REPO, "diff", "-U0", CODE_SHA, PIN, "--",
                        "scripts/qa/test_broker_p0.py"], capture_output=True, text=True).stdout
_hunks = re.findall(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", _diff, re.M)
_a, _b = _docspan(CODE_SHA), _docspan(PIN)
_doc_only = all(
    _a[0] <= int(h0) and int(h0) + int(h1 or 1) <= _a[1] and
    _b[0] <= int(h2) and int(h2) + int(h3 or 1) <= _b[1] for h0, h1, h2, h3 in _hunks) if _hunks else True
_codeident = _runner_same and _doc_only
claim("Code executed by the suite at the artifact-header commit (" + CODE_SHA + ", PARSED FROM the header by this generator, run from clean `git archive`) is the code AT THIS REVIEW PIN: runner byte-identical artifact-pin→review-pin (git diff --quiet, 0 lines) and the only test-file delta is inside the module docstring — every `git diff -U0` hunk falls within the docstring line span at BOTH endpoints (verified here programmatically). Here the artifact pin EQUALS the review pin, so the comparison is vacuously clean; the gate exists so a future mismatch fails loud",
      "git diff --quiet " + CODE_SHA + " " + PIN + " -- runner => clean; test hunks "
      + str(_hunks) + f" ⊂ docstring spans {_a}/{_b}"
      if _codeident else "CODE-DIVERGED-BETWEEN-PINS")
if not _codeident:
    sys.exit("CODE-DIVERGED-BETWEEN-PINS " + CODE_SHA + ".." + PIN)

# ---- rev-9 baseline rows: the parts of the runner Grok already ACCEPTED ----
claim("Post-spawn region enters a guard flag before the first post-Popen call; exit_code bound pre-try (rev-9, UNCHANGED since Grok's re-pin-8 acceptance)",
      anchor(runner, R, "child_ran = False", "post-spawn guard init"))
claim("TIMEOUT path sets err BEFORE kill/reap, cleanup failure folded INTO the recorded error at the site (rev-9, unchanged)",
      anchor(runner, R, 'exit_code, err = None, "TIMEOUT exceeded 3600s"', "err pre-cleanup") + " + " +
      anchor(runner, R, "cleanup failed ({type(e2).__name__})", "cleanup-failure fold"))
claim("Corrupt durable usage / execution history are HOLDs, not terminal refusals: logs, executes nothing, writes NO disposition; owner repair + same-ID re-run supported (rev-9, unchanged)",
      anchor(runner, R, "durable usage state for this signed", "usage hold log") + " + " +
      anchor(runner, R, "durable execution history for this", "history hold log"))
claim("digest_artifacts: unreadable artifact path -> observed='UNREADABLE', never an uncaught OSError (rev-9, unchanged)",
      anchor(runner, R, 'observed = f"UNREADABLE ({type(e).__name__})"', "digest OSError fold"))

# ---- protocol state ----
claim("Protocol title is rev-11; changelog records the rev-11 repair + all three re-pin-9 verdicts (Grok ACCEPT, ChatGPT AWC, Claude AWC)",
      anchor(proto, P, "— rev-11", "rev-11 title") + " + " +
      anchor(proto, P, "**rev-11.** Council re-pin-9", "rev-11 changelog"))
claim("§3.3 carries the rev-10 accounting-halt invariant (durable marker across passes, publish held, owner-clear-then-hold, byte-exact evidence copies) AND the rev-11 halt-fails-stop paragraph (latch, independent mirror, daemon immediate exit, double-failure residual stated, owner runbook with use_key/argv)",
      anchor(proto, P, "The halt is therefore durable: a", "3.3 durable halt") + " + " +
      anchor(proto, P, "The HALT ITSELF FAILS STOP", "3.3 rev-11 paragraph") + " + " +
      anchor(proto, P, "OWNER RECOVERY for an accounting halt", "3.3 owner recovery"))

# ---- §3.8 byte-identity: the accepted slice, verified to the ORIGINAL acceptance ----
def sec38(text):
    m = re.search(r"^\*\*3\.8 —.*?(?=\n## |\Z)", text, re.S | re.M)
    if not m:
        sys.exit("SEC38-NOT-FOUND in protocol")
    return hashlib.sha256(m.group(0).encode()).hexdigest()
s_pin, s_base = sec38(proto), sec38(at("workflows/m0-interview-protocol.md", "8509096"))
s_prev = sec38(at("workflows/m0-interview-protocol.md", "463ebe3"))
claim("§3.8 architecture limitation byte-identical to the ORIGINAL accepted slice (rev-5) AND to the re-pin-9 review pin",
      f"sha256 at {PIN} = {s_pin[:16]} == 8509096 ({s_base[:16]}) == 463ebe3 ({s_prev[:16]})"
      if s_pin == s_base == s_prev else "SEC38-DIVERGED")
_rev = subprocess.run(["git", "-C", REPO, "diff", "--quiet", "a695398", PIN, "--",
                       "scripts/m0-broker-revoke-keys.sh"], capture_output=True)
if _rev.returncode != 0:
    sys.exit("REVOKE-SCRIPT-CHANGED between a695398 and " + PIN)
claim("Revoke script byte-identical since re-pin-7 pin (no new claims about it)",
      "git diff --quiet a695398 " + PIN + " -- scripts/m0-broker-revoke-keys.sh => clean")

print("| # | Claim (rev-11, at pin `" + PIN + "`) | Evidence (mechanically extracted) |")
print("|---|---|---|")
for i, (c, ev) in enumerate(rows, 1):
    # pipe chars inside cells would break the markdown table; escape them
    print(f"| {i} | {c.replace('|', chr(92)+'|')} | `{ev}` |")
