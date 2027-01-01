#!/usr/bin/env python3
"""Exercise rev-5 + rev-6 + rev-7 + rev-8 P0 repairs against the broker.

Real mechanisms throughout: ssh-keygen -Y sign/verify for plan authorization, a
local bare git remote (with a real rejecting pre-receive hook) for publish paths,
real ssh-keygen fingerprint inventories for the revoke script, real subprocess
crash/restart simulations (fresh runner PROCESS per pass). Two instrumented
exceptions: P0-12 uses unittest.mock ONLY to COUNT os.fsync calls, and P0-17c
traps subprocess.Popen (argv-scoped) to inject ONE non-OSError at the spawn
call; the writes themselves are real. There is no sshd involvement anywhere —
the revoke tests operate on authorized_keys FILES directly (the docstring
previously overclaimed "no mocks"; corrected rev-7, ChatGPT re-pin-5 P1). No
network. Rev-10 adds the across-pass
accounting-halt + decode-safe ledger scenarios (P0-22a-e, P0-23, P0-24,
P0-17e2b) and makes SKIP count against a clean run. Rev-11 adds the
halt-fails-stop scenarios (P0-22f/22g/22g2: latch + independent mirror +
daemon immediate exit), the guarded started-save and publish-copy
correctness legs (P0-22h/22i/22j), the exact isolated timeout-budget leg
(P0-17e2c), and the P0-24 pid-gone enhancement. Rev-18 adds P0-22x
(FLAGLESS PRODUCTION fixed-path identity read, in-process — ChatGPT
re-pin-16 P1). Result counts are NEVER asserted from this sentence: the suite
row is re-counted from
the committed scripts/qa/run-artifacts/rev12_test_atpin.log (re-counted from
that artifact, never from this sentence) (ChatGPT re-pin-7 P1: the result
row cites the artifact committed IN this repo, not a /tmp scratch log; the
review pin is recorded inside that artifact's header, not hardcoded here so
this line can never go stale between pins; scenario/check counts below are
re-counted mechanically FROM the committed artifact by the claim-table
generator, never asserted from this file (ChatGPT re-pin-7 P1-2). Checks:
  P0-1 unsigned plan            -> nothing executes; requests stay PENDING
                                  (rev-7: unverifiable is never terminal) and a
                                  later signature runs the SAME id
  P0-2 tampered plan            -> signature FAILED -> PENDING, no disposition,
                                  no execution; superseded by a later valid sign
  P0-3 signed plan, in-plan     -> executes; record has full capture fields
  P0-4 out-of-plan argv         -> refusal record, never executed
  P0-5 evidence pushed          -> broker commits visible on the remote branch
  P0-6 restart / replay         -> an executed request NEVER re-executes on a fresh
                                  runner process (durable state replaces memory set)
  P0-7 exec ok, push FAILED     -> retry publishes WITHOUT re-executing the command
  P0-8 crash mid-exec (started) -> UNPROVEN refusal, zero automatic re-execution
  P0-9 malformed / id-less lines-> invalid-request refusal records (no silent drop)
  P0-9b non-UTF8 queue byte     -> that line refused on record; the pass continues
                                  with the next line (rev-7, Claude re-pin-5)
  P0-9c empty-argv plan entry   -> plan invalid -> PENDING; never spawns, never
                                  crashes the pass (rev-7)
  P0-9d plan not an object /    -> explicit PENDING, never an uncaught
      commands not a list          structural exception (rev-8, ChatGPT re-pin-6)
  P0-10 --once                  -> exactly one cycle (cycle-counted), exact exit 0
  P0-11 revoke script           -> selective by fingerprint; owner key retained;
                                  inventory-wide expected-state verification;
                                  strict recovery declarations (rev-6); missing
                                  inventory FAILS closed (rev-7, P1 regression)
  P0-12 fsync durability        -> durable_write fsyncs file AND full new-directory
                                  chain (rev-6 repair 1 + rev-7 P1 hardening)
  P0-13 request-ID collision    -> reused id + different content = explicit refusal
                                  preserving both hashes, checked BEFORE every
                                  lifecycle branch incl. started (rev-6 repair 3 +
                                  rev-7 blocker 1); original stays separately
                                  recoverable as UNPROVEN
  P0-14 pinned artifacts        -> script swapped after signing = nothing runs
                                  (rev-6, Claude condition 1)
  P0-15 use budget              -> executed argv under a FRESH id is refused by the
                                  PER-COMMAND budget (rev-6 cond 2; rev-7 re-keys
                                  argv+artifacts+max_runs, not the whole plan)
  P0-16 plan absent -> pending  -> later signature authorizes; absence never
                                  blacklists an id (rev-6, Claude condition 3)
  P0-17 spawn failure           -> definite failed-spawn record, never UNPROVEN;
                                  ANY spawn exception, not just OSError (rev-6
                                  condition 4 + rev-7 residual)
  P0-17d post-spawn decode      -> a command printing invalid UTF-8 is recorded
                                  EXECUTED (spawn_succeeded true), budget consumed,
                                  never re-run under a fresh id (rev-8, Claude
                                  re-pin-6 REQUIRED regression)
  P0-18 record-before-state     -> crash between definite record and state save
                                  RECOVERS the definite outcome, never degrades to
                                  UNPROVEN (rev-7, ChatGPT blocker 2); the definite
                                  SPAWN-FAILURE record variant is covered too
                                  (rev-8, ChatGPT re-pin-6 P0)
  P0-19 corrupt budget state    -> FAILS CLOSED with refusal; zero executions;
                                  owner file removal is the recovery path (rev-7,
                                  ChatGPT blocker 3); non-object usage JSON and
                                  corrupt execution-history records fail closed
                                  too (rev-8, ChatGPT re-pin-6 3A/3B)
  P0-20 budget vs state loss    -> usage counter removed but durable execution
                                  record kept = budget still exhausted (rev-8,
                                  ChatGPT Q2 dedicated coverage for row 12)
  P0-20f–h corrupt request state -> request HELD (LEDGER-STATE-CORRUPT, incl.
                                  non-object and unreadable file), never
                                  re-executed, never silently blacklisted (rev-8,
                                  Claude re-pin-6 non-blocking 1; P0-20 family)
  P0-22a–e post-spawn ACCOUNTING failure (budget-counter write, completion-record
                                  write, state save) at the spawn->durability
                                  boundary is fail-closed THREE ways: the pass
                                  halts and withholds publication; a DURABLE
                                  accounting-halt marker blocks ALL dispatch on
                                  EVERY later pass, daemon retry or restart
                                  included; and the completion record is written
                                  anyway on counter failure, so execution
                                  history exhausts the budget for a fresh id
                                  even after the marker is removed and the
                                  counter repaired (ChatGPT re-pin-8 blocking
                                  P0 + cross-pass gap; Claude re-pin-8 blocking
                                  2; rev-10)
  P0-23   undecodable state/usage/history FILES yield the same integrity holds
                                  as malformed JSON — a child printing non-UTF-8
                                  into a terminal does NOT crash every later
                                  pass; a non-UTF-8 signed plan likewise yields
                                  PENDING (ChatGPT re-pin-8 P0-2 + non-blocking
                                  2; Claude re-pin-8 non-blocking 2; rev-10)
  P0-24   a generic post-spawn failure kills AND reaps the child — no live
                                  orphan survives the uncertainty path
                                  (ChatGPT re-pin-8 non-blocking 3; Claude
                                  re-pin-7 non-blocking 3; rev-10)
  P0-22x  flagless PRODUCTION fixed-path identity read (--once + --verify +
                                  mismatch discriminator), driven IN-PROCESS
                                  with the production path constant
                                  IDENTITY_FILE_DEFAULT patched to a fixture —
                                  the path VALUE and the in-process call are
                                  disclosed substitutions; root:broker
                                  ownership of the real /etc file stays
                                  unverifiable in non-root CI (disclosed,
                                  not faked)
                                  (ChatGPT re-pin-16 P1; rev-18)
  P0-45a–h export-wave (rev-24, owner ruling A2 adopted): happy path bundles
                                  interval journal + manifest digest honesty;
                                  empty interval, reversed range, durable-vs-
                                  branch byte divergence, missing record, out
                                  inside either store, and missing --export-out
                                  ALL refuse exit 2 with NO artifact written
Usage: python3 scripts/qa/test_broker_p0.py
"""
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest.mock as mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNNER = ROOT / "scripts" / "m0-broker-runner.py"
REVOKE = ROOT / "scripts" / "m0-broker-revoke-keys.sh"
PRINCIPAL = "steven@he-toolstack.local"
FAILS = []
SKIPS = []


def sh(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True)


def canon(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def make_env(tmp):
    home = Path(tmp) / "home"
    home.mkdir()
    state = Path(tmp) / "state"
    remote = Path(tmp) / "remote.git"
    sh("git", "init", "--bare", "-b", "m0-evidence", str(remote))
    clone = Path(tmp) / "clone"
    sh("git", "clone", str(remote), str(clone))   # empty repo: -b would fail
    sh("git", "checkout", "-b", "m0-evidence", cwd=clone)
    sh("git", "commit", "--allow-empty", "-m", "bootstrap", cwd=clone)
    sh("git", "push", "origin", "m0-evidence", cwd=clone)
    sh("git", "config", "user.email", "m0-broker@local", cwd=clone)
    sh("git", "config", "user.name", "m0-broker", cwd=clone)
    key = Path(tmp) / "owner_key"
    sh("ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key), "-C", PRINCIPAL)
    pub = Path(str(key) + ".pub").read_text().split()
    signers = Path(tmp) / "allowed_signers"
    signers.write_text(f'{PRINCIPAL} namespaces="file" {pub[0]} {pub[1]}\n')
    (home / ".m0-broker.json").write_text(json.dumps({
        "repo": str(clone), "branch": "m0-evidence", "poll": 1,
        "allowed_signers": str(signers), "owner_principal": PRINCIPAL,
        "state_dir": str(state),
        # rev-13: run_pass FAILS CLOSED with no mirror config (rev-13 gate), so
        # the default provisioning fixture mirrors what setup provisions. Legs
        # that test the unconfigured case pass --halt-mirror-dir "" explicitly.
        "halt_mirror_dir": str(Path(f"/dev/shm/m0p0-mir-{os.getpid()}")
                                 / "mirror-default")}))
    return clone, key, home, state


def stage_and_push(clone, msg):
    sh("git", "add", "-A", cwd=clone)
    sh("git", "commit", "-m", msg, cwd=clone)
    sh("git", "push", "origin", "m0-evidence", cwd=clone)


def plan_payload(cmds):
    """rev-6 plan_digest: covers argv + pinned artifacts + max_runs per command."""
    return canon(sorted(canon({"argv": c["argv"], "artifacts": c["artifacts"],
                               "max_runs": c.get("max_runs", 1)}) for c in cmds))


def write_plan(clone, argv_lists, artifacts=None, budgets=None):
    cmds = [{"argv": a, "artifacts": (artifacts or {}).get(tuple(a), []),
             "max_runs": (budgets or {}).get(tuple(a), 1)}
            for a in argv_lists]
    plan = {"wave": "0", "commands": cmds, "plan_digest": plan_payload(cmds)}
    pf = clone / "workflows/m0-plans/open.json"
    pf.parent.mkdir(parents=True, exist_ok=True)
    pf.write_text(json.dumps(plan))
    for stale in (pf.parent / "open.json.sig", pf.parent / "open.sig"):
        if stale.exists():
            stale.unlink()
    stage_and_push(clone, "plan draft")


def authority_clone(tmp):
    auth = Path(tmp) / "authority"
    if not auth.exists():
        sh("git", "clone", "-b", "m0-evidence", str(Path(tmp) / "remote.git"), str(auth))
        sh("git", "config", "user.email", "owner@local", cwd=auth)
        sh("git", "config", "user.name", "owner", cwd=auth)
    sh("git", "pull", "--rebase", "origin", "m0-evidence", cwd=auth)
    return auth


def tamper_plan(tmp, extra_argv):
    auth = authority_clone(tmp)
    pf = auth / "workflows/m0-plans/open.json"
    body = json.loads(pf.read_text())
    body["commands"].append({"argv": extra_argv, "artifacts": [], "max_runs": 1})
    body["plan_digest"] = plan_payload(body["commands"])
    pf.write_text(json.dumps(body))
    stage_and_push(auth, "tamper (attack sim)")


def sign_plan_authority(tmp, key):
    auth = authority_clone(tmp)
    pf = auth / "workflows/m0-plans/open.json"
    for stale in (pf.parent / "open.json.sig", pf.parent / "open.sig"):
        if stale.exists():
            stale.unlink()
    r = sh("ssh-keygen", "-Y", "sign", "-f", str(key), "-n", "file", str(pf))
    assert r.returncode == 0, r.stderr
    stage_and_push(auth, "plan + owner signature")


def enqueue(clone, reqs, raw_lines=()):
    """Queue reaches the broker via the REMOTE branch. Sync first — the
    authority clone may have advanced the branch."""
    q = clone / "workflows/m0-evidence/requests.jsonl"
    sh("git", "pull", "--rebase", "origin", "m0-evidence", cwd=clone)
    q.parent.mkdir(parents=True, exist_ok=True)
    body = "".join(json.dumps(r) + "\n" for r in reqs) + \
        "".join(l + "\n" for l in raw_lines)
    q.write_text(body)
    sh("git", "add", "-A", cwd=clone)
    sh("git", "commit", "-m", "requests", cwd=clone)
    sh("git", "push", "origin", "m0-evidence", cwd=clone)


def run_broker(tmp, home, *flags, extra_env=None, no_dev=False):
    """A FRESH runner process per call — exactly what a systemd restart gives.
    Returns the CompletedProcess plus 'cycles' (EXECUTED/REFUSED/PENDING/
    UNPROVEN/COLLISION decision lines emitted by that one process).

    rev-16 (ChatGPT re-pin-14 fix 3): the suite is a dev/test caller, so the
    runner gets the EXPLICIT no-identity bootstrap opt-in (hidden
    --dev-allow-unprovisioned-identity). no_dev=True runs it flagless —
    production mode, where a missing identity must halt fail-closed."""
    env = dict(os.environ, HOME=str(home))
    if extra_env:
        env.update(extra_env)
    pre = [] if no_dev else ["--dev-allow-unprovisioned-identity"]
    r = subprocess.run(
        [sys.executable, str(RUNNER), *pre, "--branch", "m0-evidence", *flags],
        capture_output=True, text=True, env=env, timeout=120)
    r.cycles = sum(r.stdout.count(f"{tag} ") for tag in
                   ("EXECUTED", "REFUSED", "PENDING", "UNPROVEN"))
    return r


def all_records(clone):
    out = []
    for d in ("records", "refusals"):
        p = clone / "workflows/m0-evidence" / d
        if p.is_dir():
            out += [json.loads(f.read_text()) for f in p.glob("*.json")]
    return out


def check(name, cond, detail=""):
    print(("PASS  " if cond else "FAIL  ") + name + (f"   {detail[:300]}" if not cond else ""))
    if not cond:
        FAILS.append(name)


# rev-10 (ChatGPT re-pin-8 P1): a SKIPPED leg must never masquerade as a clean
# suite run. Skips are counted and force a non-zero exit — the archive run used
# as council evidence is only valid when every scenario actually EXECUTED.
def skip(name, why):
    print("SKIP  " + name + f"   ({why})")
    SKIPS.append(name)



def scenario_export_wave(check):
    """P0-45 (rev-24, owner ruling 2026-12-04 A2 adopted): --export-wave.
    Self-contained git fixture: two commits touching the evidence journal +
    one non-evidence path, matching durable store, then the full fail-closed
    matrix. No plan signing or keys needed — export is read+hash only."""
    tmp = Path(tempfile.mkdtemp(prefix="p0-45-"))
    repo, state, out = tmp / "repo", tmp / "state", tmp / "out"
    try:
        (repo / "workflows" / "m0-evidence" / "records").mkdir(parents=True)
        (repo / "workflows" / "m0-evidence" / "refusals").mkdir(parents=True)
        env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}

        def gcommit(*args):
            return subprocess.run(("git", "-C", str(repo)) + args, capture_output=True,
                                  text=True, env=env, check=True).stdout.strip()
        subprocess.run(("git", "init", "-q", "-b", "main", str(repo)), check=True, env=env)
        (repo / "workflows" / "m0-evidence" / "records" / "r1.json").write_text(
            json.dumps({"id": "r1", "kind": "record"}) + "\n")
        gcommit("add", "-A"); gcommit("commit", "-qm", "c1")
        ck = gcommit("rev-parse", "HEAD")
        (repo / "workflows" / "m0-evidence" / "records" / "r2.json").write_text(
            json.dumps({"id": "r2", "kind": "record"}) + "\n")
        (repo / "workflows" / "m0-evidence" / "refusals" / "q1.json").write_text(
            json.dumps({"id": "q1", "kind": "refusal"}) + "\n")
        (repo / "other.txt").write_text("new\n")
        gcommit("add", "-A"); gcommit("commit", "-qm", "c2")
        hd = gcommit("rev-parse", "HEAD")
        (state / "records").mkdir(parents=True); (state / "refusals").mkdir()
        for f in (repo / "workflows" / "m0-evidence" / "records").glob("*.json"):
            shutil.copy(f, state / "records" / f.name)
        for f in (repo / "workflows" / "m0-evidence" / "refusals").glob("*.json"):
            shutil.copy(f, state / "refusals" / f.name)

        def run_export(ckv, hdv, outdir, extra_env=None):
            env2 = {**os.environ, **(extra_env or {})}
            return subprocess.run(
                (sys.executable, str(RUNNER), "--repo", str(repo),
                 "--state-dir", str(state), "--export-wave", ckv, hdv,
                 "--export-out", str(outdir)),
                capture_output=True, text=True, env=env2)

        # -- T1 happy path: bundle + manifest, digest honest, members exact --
        out.mkdir()
        r = run_export(ck, hd, out)
        tars = sorted(out.glob("wave-export-*.tar.xz"))
        mans = sorted(out.glob("wave-manifest-*.json"))
        ok_t1, why = False, ""
        if r.returncode == 0 and len(tars) == 1 and len(mans) == 1:
            import tarfile
            with tarfile.open(tars[0]) as tf:
                names = tf.getnames()
                idx = json.load(tf.extractfile("export-index.json"))
            man = json.loads(mans[0].read_text())
            digest = hashlib.sha256(tars[0].read_bytes()).hexdigest()
            ok_t1 = ("journal/records/r2.json" in names
                     and "journal/refusals/q1.json" in names
                     and "interval/" in " ".join(names)
                     and idx["record_count"] == 1 and idx["refusal_count"] == 1
                     and idx["span"]["commit_count"] == 1
                     and man["export_sha256"] == digest
                     and man["record_count"] == 1)
            why = f"rc={r.returncode} names={names} idx={idx.get('record_count')}/{idx.get('refusal_count')} digest_match={man.get('export_sha256') == digest}"
        else:
            why = f"rc={r.returncode} out={r.stdout[-200:]}{r.stderr[-200:]}"
        check("P0-45a export happy path: bundle carries the interval's journal "
              "members from the DURABLE store + export-index + manifest whose "
              "SHA-256 equals the tar's bytes (rev-24 A2)", ok_t1, why)

        def refused(label, ckv, hdv, outdir, needle):
            od = Path(outdir)
            od.mkdir(parents=True, exist_ok=True)
            r2 = run_export(ckv, hdv, od)
            wrote = any(od.iterdir())
            check(f"P0-45 {label}: {needle}",
                  r2.returncode == 2 and not wrote
                  and needle in (r2.stdout + r2.stderr),
                  f"rc={r2.returncode} wrote={wrote} out={(r2.stdout + r2.stderr)[-160:]}")
            return r2

        # -- fail-closed matrix: no artifact on ANY refusal --
        refused("empty", ck, ck, tmp / "x1", "EMPTY interval")
        refused("reversed", hd, ck, tmp / "x2", "NOT an ancestor")
        diverged = state / "records" / "r2.json"
        diverged.write_text("tampered\n")
        refused("divergent", ck, hd, tmp / "x3", "BYTE DIVERGENCE")
        diverged.write_text(json.dumps({"id": "r2", "kind": "record"}) + "\n")
        r2b = state / "records" / "r2.json"; r2b.unlink()
        refused("missing", ck, hd, tmp / "x4", "MISSING")
        shutil.copy(repo / "workflows" / "m0-evidence" / "records" / "r2.json", r2b)
        refused("inside-state", ck, hd, state / "sub", "lies INSIDE")
        refused("inside-repo", ck, hd, repo / "sub", "lies INSIDE")
        r5 = subprocess.run((sys.executable, str(RUNNER), "--repo", str(repo),
                             "--state-dir", str(state), "--export-wave", ck, hd),
                            capture_output=True, text=True)
        check("P0-45 no-silent-cwd: --export-wave WITHOUT --export-out refuses",
              r5.returncode == 2 and "--export-out is required" in r5.stdout,
              f"rc={r5.returncode} out={r5.stdout[-160:]}")

        # -- rev-25 legs (ChatGPT re-pin-24 blocking 1 + Claude re-pin-24
        #    required-1/-2): no-clobber publication and the exit-2 contract
        #    when the write stage fails BEFORE the partial path is assigned. --

        # L1 re-export over a PUBLISHED interval must refuse and preserve bytes
        first_bytes = tars[0].read_bytes()
        first_digest = hashlib.sha256(first_bytes).hexdigest()
        r6 = run_export(ck, hd, out)
        still = sorted(out.glob("wave-export-*.tar.xz"))
        ok_l1 = (r6.returncode == 2
                 and "refusing to overwrite" in (r6.stdout + r6.stderr)
                 and len(still) == 1 and still[0].read_bytes() == first_bytes
                 and hashlib.sha256(still[0].read_bytes()).hexdigest() == first_digest)
        check("P0-45b no-clobber: re-export over a published interval refuses "
              "exit 2 and the published tar's bytes/digest are UNCHANGED "
              "(rev-25)", ok_l1,
              f"rc={r6.returncode} n={len(still)} out={(r6.stdout + r6.stderr)[-160:]}")

        # L2 manifest-only residue for the same interval also refuses
        out2 = tmp / "n2"; out2.mkdir()
        (out2 / f"wave-manifest-{ck[:12]}-{hd[:12]}.json").write_text("{}\n")
        r7 = run_export(ck, hd, out2)
        ok_l2 = (r7.returncode == 2
                 and "refusing to overwrite" in (r7.stdout + r7.stderr)
                 and len(list(out2.iterdir())) == 1)
        check("P0-45b2 no-clobber manifest residue: pre-existing manifest alone "
              "refuses, no tar written (rev-25)", ok_l2,
              f"rc={r7.returncode} files={sorted(p.name for p in out2.iterdir())} "
              f"out={(r7.stdout + r7.stderr)[-160:]}")

        # L3 torn partial from a crashed run blocks a fresh export
        out3 = tmp / "n3"; out3.mkdir()
        (out3 / ".wave-export.part").write_text("torn\n")
        r8 = run_export(ck, hd, out3)
        ok_l3 = (r8.returncode == 2
                 and "torn" in (r8.stdout + r8.stderr)
                 and len(list(out3.iterdir())) == 1)
        check("P0-45b3 no-clobber torn partial: .wave-export.part present => "
              "refuse, refuse to run over torn state (rev-25)", ok_l3,
              f"rc={r8.returncode} files={sorted(p.name for p in out3.iterdir())} "
              f"out={(r8.stdout + r8.stderr)[-160:]}")

        # L4 exit-2 CONTRACT on a write-stage failure that happens BEFORE the
        # partial path is assigned: --export-out names a REGULAR FILE, so the
        # try's first statement (mkdir) raises FileExistsError — exist_ok=True
        # only suppresses the existing-DIRECTORY case — with tmp still None.
        # The rev-24 handler reached bare tmp.unlink() there and died with
        # UnboundLocalError + exit 1 + traceback; rev-25 must print
        # EXPORT-REFUSED and exit 2 with NO traceback.
        out4 = tmp / "n4"; out4.write_text("not a dir\n")
        r9 = run_export(ck, hd, out4)
        combined9 = r9.stdout + r9.stderr
        ok_l4 = (r9.returncode == 2
                 and "EXPORT-REFUSED" in combined9
                 and "Traceback" not in combined9
                 and "UnboundLocalError" not in combined9)
        check("P0-45c exit-2 contract: write-stage failure with partial path "
              "UNASSIGNED refuses exit 2, no traceback, no UnboundLocalError "
              "(rev-25 Claude required-2)", ok_l4,
              f"rc={r9.returncode} out={combined9[-200:]}")

        # L5 manifest schema = what the sanctioned path actually emits
        # (owner ruling (b) 2026-12-04: §3.6(d') 5(a) amended TO this schema;
        # the test pins it so a silent schema drift re-breaks the protocol text)
        man2 = json.loads(sorted(out.glob("wave-manifest-*.json"))[0].read_text())
        need = {"checkpoint", "head", "exported_at", "export_name", "export_sha256",
                "export_bytes", "span", "record_count", "refusal_count",
                "file_count", "note"}
        ok_l5 = (need.issubset(man2.keys())
                 and man2["export_name"] == still[0].name
                 and man2["export_sha256"] == first_digest
                 and man2["span"]["commit_count"] == 1
                 and "OWNER" in man2["note"])
        check("P0-45d manifest schema: the committed §3.6(d') 5(a) schema is "
              "exactly the emitted fields, names cross-consistent with the tar "
              "(rev-25 owner ruling (b))", ok_l5,
              f"keys={sorted(man2)} name={man2.get('export_name')} "
              f"sha={man2.get('export_sha256') == first_digest}")

        # L6 rev-26 (owner ruling Q2, INSTRUMENTED fault — disclosed, not a
        # permission trick): inject a fault into the manifest write path AFTER
        # tar publication. Contract: exit 2; the message names the PUBLISHED
        # tar and says the manifest is MISSING (never "no artifact written");
        # the tar SURVIVES (append-only trail); the manifest is absent.
        out5 = tmp / "n6"; out5.mkdir()
        r10 = run_export(ck, hd, out5,
                         extra_env={"M0_TEST_FAULT_AFTER_TAR": "q2-leg"})
        c10 = r10.stdout + r10.stderr
        tar6 = sorted(out5.glob("wave-export-*.tar.xz"))
        man6 = sorted(out5.glob("wave-manifest-*.json"))
        ok_l6 = (r10.returncode == 2
                 and "IS PUBLISHED" in c10 and "manifest is MISSING" in c10
                 and "no artifact written" not in c10
                 and "Traceback" not in c10
                 and len(tar6) == 1 and len(man6) == 0
                 and tar6[0].name in c10)
        check("P0-45e INSTRUMENTED post-tar manifest fault (M0_TEST_FAULT_AFTER_TAR): "
              "exit 2, refusal names the published tar + missing manifest, "
              "tar NOT deleted, no manifest, no traceback (rev-26 owner Q2/Q5b)",
              ok_l6, f"rc={r10.returncode} tar={len(tar6)} man={len(man6)} "
                     f"out={c10[-220:]}")

        # L7 rev-26 recovery contract (owner Q2): the orphaned tar is NOT
        # re-runnable in place (no-clobber refuses) — the sanctioned recovery
        # is a FRESH --export-out directory, which then completes cleanly.
        r11 = run_export(ck, hd, out5)          # same dir, no fault this time
        c11 = r11.stdout + r11.stderr
        out6 = tmp / "n7"; out6.mkdir()
        r12 = run_export(ck, hd, out6)
        ok_l7 = (r11.returncode == 2 and "refusing to overwrite" in c11
                 and len(sorted(out5.glob("wave-export-*.tar.xz"))) == 1
                 and r12.returncode == 0
                 and len(sorted(out6.glob("wave-export-*.tar.xz"))) == 1
                 and len(sorted(out6.glob("wave-manifest-*.json"))) == 1)
        check("P0-45f orphan recovery: re-export over the orphaned tar refuses "
              "exit 2 preserving it; a FRESH --export-out completes tar+manifest "
              "(rev-26 owner Q2 sanctioned recovery)", ok_l7,
              f"rc11={r11.returncode} rc12={r12.returncode} out={c11[-160:]}")

        # L8 rev-26 (owner ruling Q5a, Claude re-pin-25): a NON-READABLE output
        # directory. Path.exists() re-raises EACCES (not in pathlib's ignore
        # set), so rev-25's unguarded pre-check loop died with exit 1 +
        # traceback. rev-26 must refuse exit 2 with the refusal word. This leg
        # is only meaningful non-root: run as root, chmod 000 grants access and
        # the leg FAILS (owner: fail, never skip — SKIP-counts-as-failure).
        out7 = tmp / "n8"; out7.mkdir()
        (out7 / "shield").mkdir()
        (out7 / "shield").chmod(0o000)
        try:
            r13 = run_export(ck, hd, out7 / "shield")
            c13 = r13.stdout + r13.stderr
            ok_l8 = (os.geteuid() != 0
                     and r13.returncode == 2
                     and "EXPORT-REFUSED" in c13 and "Traceback" not in c13)
            why8 = (f"euid={os.geteuid()} rc={r13.returncode} "
                    f"out={c13[-200:]}")
        finally:
            (out7 / "shield").chmod(0o755)
        check("P0-45g unreadable export dir: pre-check OSError refuses exit 2, "
              "no traceback (rev-26 owner Q5a; FAILS on purpose if run as root)",
              ok_l8, why8)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        clone, key, home, state = make_env(tmp)
        # rev-14 (ChatGPT re-pin-12 P1): the run_pass gate VERIFIES
        # st_dev(mirror) != st_dev(state root) EVERY pass, so mirror
        # fixtures must live on a fs independent of the tmp state root.
        # /dev/shm (tmpfs) is the stand-in the suite already uses for the
        # cross-restart leg (P0-22k). TemporaryDirectory does NOT clean
        # it, hence the explicit rmtree before the final print.
        MIRRORROOT = Path("/dev/shm") / f"m0p0-mir-{os.getpid()}"
        MIRRORROOT.mkdir(parents=True, exist_ok=True)
        # rev-15: the per-pass gate NEVER creates the mirror path (only setup
        # provisions). The suite's mirrors are the fixture stand-in for
        # setup-provisioned storage: create them all at suite setup, on the
        # independent /dev/shm fs. Same-fs NEGATIVE mirrors live under tmp and
        # are made by their own legs; identity-token legs write their own
        # sentinels. (rev-18: mirror22x joins the list for the P0-22x
        # production-path legs; mirror22v — P0-22v's fixture — was never in
        # this list: it is created by its own leg and removed at its end.)
        for _mf in ("mirror-default", "mirror17", "mirror17e", "mirror22",
                    "mirror22d", "mirror22e", "mirror22f", "mirror22g",
                    "mirror22h", "mirror22i", "mirror22j",
                    "mirror22n", "mirror22q", "mirror22r", "mirror22s",
                    "mirror22x", "mirror24"):
            (MIRRORROOT / _mf).mkdir(parents=True, exist_ok=True)
        counter = Path(tmp) / "counter.txt"

        # P0-1: unsigned plan authorizes NOTHING — and (rev-7, Claude re-pin-5
        # required change) is not terminal either: the request stays PENDING with
        # zero disposition, and the SAME id executes once the owner signs.
        def line_hash(req):
            return hashlib.sha256(json.dumps(req).encode()).hexdigest()

        write_plan(clone, [["echo", "hi"]])
        enqueue(clone, [{"id": "r1", "argv": ["echo", "hi"]}])
        rp1 = run_broker(tmp, home)
        recs = all_records(clone)
        check("P0-1a unsigned plan -> no execution; request stays PENDING (never terminal)",
              "PENDING r1" in rp1.stdout and not [r for r in recs if "exit" in r]
              and not any(r.get("id") == "r1" for r in recs), rp1.stdout[-250:])
        sign_plan_authority(tmp, key)
        run_broker(tmp, home)
        recs = all_records(clone)
        check("P0-1b later owner signature runs the SAME id (unsigned plan blacklists nobody)",
              any(r.get("id") == "r1" and r.get("exit") == 0 for r in recs), str(recs)[:300])

        # P0-2: sign, then tamper -> signature FAILED. rev-7: unverifiable is PENDING,
        # zero disposition, zero execution; a later valid signature supersedes.
        write_plan(clone, [["echo", "hi2"]])   # fresh argv: rev-7 per-command budget
        sign_plan_authority(tmp, key)          # was spent by r1's identical argv
        tamper_plan(tmp, ["rm", "-rf", "/"])
        enqueue(clone, [{"id": "r2", "argv": ["echo", "hi2"]}])
        rp2 = run_broker(tmp, home)
        recs = all_records(clone)
        check("P0-2 tampered plan -> no execution",
              not [r for r in recs if "exit" in r and r["id"] == "r2"])
        check("P0-2b tampered plan -> PENDING, zero disposition written",
              "PENDING r2" in rp2.stdout
              and not any(r.get("id") == "r2" and "reason" in r for r in recs),
              rp2.stdout[-250:])
        write_plan(clone, [["echo", "hi2"]])   # supersede = the queued argv
        sign_plan_authority(tmp, key)
        run_broker(tmp, home)
        recs = all_records(clone)
        check("P0-2c tamper superseded by re-sign -> the queued id still runs",
              any(r.get("id") == "r2" and r.get("exit") == 0 for r in recs), str(recs)[:300])

        # P0-3/4: valid signature -> in-plan executes, out-of-plan refused.
        write_plan(clone, [["echo", "hello"], ["true"]])
        sign_plan_authority(tmp, key)
        enqueue(clone, [
            {"id": "r3", "argv": ["echo", "hello"]},
            {"id": "r4", "argv": ["id", "evil"]},
        ])
        run_broker(tmp, home)
        recs = all_records(clone)
        r3 = next((r for r in recs if r.get("id") == "r3"), None)
        r4 = next((r for r in recs if r.get("id") == "r4"), None)
        check("P0-3 in-plan executes; full capture fields",
              r3 is not None and r3.get("exit") == 0 and "request_raw" in r3
              and "artifact_digests" in r3 and "runner_computed_digest" in r3
              and "caller_supplied_digest" in r3, str(r3)[:400])
        check("P0-4 out-of-plan refused, never executed",
              r4 is not None and "exit" not in r4 and "reason" in r4, str(r4)[:400])

        # P0-5: broker evidence commits reached the REMOTE branch.
        remote = Path(tmp) / "remote.git"
        ls = sh("git", "log", "--oneline", "m0-evidence", cwd=str(remote))
        check("P0-5 records+refusals pushed to remote", "broker(" in ls.stdout,
              ls.stdout[:300])
        show = sh("git", "show", "--stat", "--format=", "m0-evidence", cwd=str(remote))
        check("P0-5b pushed diff contains record files",
              "m0-evidence/records" in show.stdout or "m0-evidence/refusals" in show.stdout)

        # ---- rev-5 lifecycle tests (ChatGPT re-pin-3 principal P0) ----
        # P0-6 restart/replay: executed request must NEVER run twice across
        # fresh processes. Side effect counted via a real counter file.
        count_argv = ["sh", "-c", f"echo x >> {counter}"]
        write_plan(clone, [count_argv])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r6", "argv": count_argv}])
        run_broker(tmp, home)
        first = counter.read_text().count("x") if counter.exists() else 0
        run_broker(tmp, home)              # fresh process = restart simulation
        run_broker(tmp, home)              # and again
        after = counter.read_text().count("x") if counter.exists() else 0
        check("P0-6 executed request never re-executes across restarts",
              first == 1 and after == 1, f"first={first} after={after}")

        # P0-7 exec ok + push FAILED -> retry must publish WITHOUT re-execution.
        # Real rejecting hook, broker-specific: rejects pushes whose tip was
        # committed by the broker identity; owner (test harness) pushes still pass.
        hook = remote / "hooks" / "pre-receive"
        hook.write_text(
            "#!/bin/sh\n"
            "while read -r old new ref; do\n"
            "  case \"$new\" in *[!0]*) : ;; *) continue ;; esac\n"
            "  ce=$(git show -s --format=%ce \"$new\" 2>/dev/null || echo \"\")\n"
            "  if [ \"$ce\" = \"m0-broker@local\" ]; then\n"
            "    echo 'rejecting broker push (test hook)'; exit 1\n"
            "  fi\n"
            "done\n"
            "exit 0\n")
        hook.chmod(0o755)
        count2 = Path(tmp) / "counter2.txt"
        c2_argv = ["sh", "-c", f"echo x >> {count2}"]
        # During the hook window, test pushes must carry the OWNER identity:
        auth = authority_clone(tmp)
        pf = auth / "workflows/m0-plans/open.json"
        cmds2 = [{"argv": c2_argv, "artifacts": [], "max_runs": 1}]
        pf.write_text(json.dumps({"wave": "0", "commands": cmds2,
                                  "plan_digest": plan_payload(cmds2)}))
        for stale in (pf.parent / "open.json.sig", pf.parent / "open.sig"):
            if stale.exists():
                stale.unlink()
        r = sh("ssh-keygen", "-Y", "sign", "-f", str(key), "-n", "file", str(pf))
        assert r.returncode == 0, r.stderr
        stage_and_push(auth, "r7 plan + owner signature")
        q = auth / "workflows/m0-evidence/requests.jsonl"
        sh("git", "pull", "--rebase", "origin", "m0-evidence", cwd=auth)
        q.write_text(json.dumps({"id": "r7", "argv": c2_argv}) + "\n")
        sh("git", "add", "-A", cwd=auth)
        sh("git", "commit", "-m", "r7 requests", cwd=auth)
        sh("git", "push", "origin", "m0-evidence", cwd=auth)
        r = run_broker(tmp, home)
        exec_once = count2.read_text().count("x") if count2.exists() else 0
        hook.unlink()                       # network "restored"
        run_broker(tmp, home)               # retry cycle
        exec_retry = count2.read_text().count("x") if count2.exists() else 0
        ls2 = sh("git", "log", "--oneline", "m0-evidence", cwd=str(remote))
        pushed = sh("git", "show", "--format=", "--name-only", "m0-evidence",
                    cwd=str(remote)).stdout
        check("P0-7a failed-push evidence retried WITHOUT re-execution",
              exec_once == 1 and exec_retry == 1 and r.returncode == 3,
              f"exec_once={exec_once} exec_retry={exec_retry} rc={r.returncode}")
        check("P0-7b delayed evidence eventually published to remote",
              "broker(" in ls2.stdout and "r7.json" in pushed, pushed[:200])

        # P0-8 crash mid-exec: state stuck 'started', NO durable record -> genuinely
        # uncertain -> UNPROVEN refusal, never re-executed (rev-7: the original
        # queue line is reproduced EXACTLY so its hash matches the planted state).
        (state / "state").mkdir(parents=True, exist_ok=True)
        count3 = Path(tmp) / "counter3.txt"
        c3_argv = ["sh", "-c", f"echo x >> {count3}"]
        write_plan(clone, [c3_argv])
        sign_plan_authority(tmp, key)
        orig_line = json.dumps({"id": "r8", "argv": c3_argv})
        orig_hash = hashlib.sha256(orig_line.encode()).hexdigest()
        (state / "state" / "r8.json").write_text(json.dumps(
            {"id": "r8", "status": "started", "updated": "2026-11-25T00:00:00+00:00",
             "note": "argv=[]", "request_line_sha256": orig_hash}))
        enqueue(clone, [], raw_lines=[orig_line])
        run_broker(tmp, home)
        recs = all_records(clone)
        u8 = next((x for x in recs if x.get("id") == "r8" and x.get("unproven") is True),
                  None)
        check("P0-8a 'started' + no record -> UNPROVEN refusal",
              u8 is not None and "UNPROVEN" in u8.get("reason", ""), str(u8)[:300])
        check("P0-8b uncertain execution NEVER re-executes (counter file untouched)",
              not count3.exists())
        # rev-7: a CONFLICTING line reusing the 'started' id is caught by the
        # collision-first rule (never masquerades as the original's UNPROVEN):
        enqueue(clone, [{"id": "r8", "argv": ["true"]}])   # different hash, same id
        run_broker(tmp, home)
        recs = all_records(clone)
        col8 = next((x for x in recs if x.get("id") == "r8"
                     and "ID-COLLISION" in x.get("reason", "")), None)
        check("P0-8c conflicting line under an already-disposed 'started' id -> ID-COLLISION "
              "(not UNPROVEN), original line-hash cited in the refusal",
              col8 is not None and col8.get("original_status") == "published"
              and col8.get("original_request_line_sha256") == orig_hash
              and not count3.exists(),
              f"orig_status={col8.get('original_status') if col8 else None} "
              f"ohash_ok={col8.get('original_request_line_sha256') == orig_hash if col8 else None} "
              f"count3={count3.exists()}")

        # P0-9 malformed / id-less lines get refusal records, never vanish.
        enqueue(clone, [], raw_lines=[
            "this is not json {{{",
            '["an", "array", "not", "object"]',
            '{"argv": ["true"]}',                    # no id
            '{"id": "bad/../id", "argv": ["true"]}', # invalid id chars
        ])
        run_broker(tmp, home)
        recs = all_records(clone)
        inval = [x for x in recs if x.get("id", "").startswith(("invalid-", "noid-"))
                 and "invalid-request" in x.get("reason", "")]
        check("P0-9 malformed/id-less lines -> refusal records (no silent drop)",
              len(inval) >= 4, f"invalid refusal records: {len(inval)}")

        # P0-9b rev-7 (Claude re-pin-5): ONE undecodable byte must kill only its
        # own line, never the whole pass (queue is read as bytes, decoded per line).
        write_plan(clone, [["true"]])
        sign_plan_authority(tmp, key)
        q9 = clone / "workflows/m0-evidence/requests.jsonl"
        sh("git", "pull", "--rebase", "origin", "m0-evidence", cwd=clone)
        q9.write_bytes(b'{"id": "bad\xffutf8", "argv": ["true"]}\n'
                       + (json.dumps({"id": "r9b", "argv": ["true"]}) + "\n").encode())
        sh("git", "add", "-A", cwd=clone)
        sh("git", "commit", "-m", "one bad byte (attack sim)", cwd=clone)
        sh("git", "push", "origin", "m0-evidence", cwd=clone)
        rb = run_broker(tmp, home)
        recs = all_records(clone)
        bad9 = [x for x in recs if "not valid UTF-8" in x.get("reason", "")]
        ok9 = next((x for x in recs if x.get("id") == "r9b" and "exit" in x), None)
        check("P0-9b undecodable queue byte -> that line refused on record, "
              "the NEXT line still executes (pass survives)",
              len(bad9) >= 1 and ok9 is not None and ok9.get("exit") == 0,
              f"bad={len(bad9)} r9b={str(ok9)[:150]}")

        # P0-9c rev-7: EMPTY argv inside a SIGNED plan is a plan error caught at
        # verification time -> everything stays PENDING, no crash, no 'started'.
        marker9c = Path(tmp) / "marker9c"
        write_plan(clone, [[], ["touch", str(marker9c)]])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r9c", "argv": ["touch", str(marker9c)]}])
        rc9 = run_broker(tmp, home)
        recs = all_records(clone)
        check("P0-9c empty-argv plan entry -> plan unverifiable: PENDING, no exec, "
              "no crash (rc=0, pass completed)",
              "PENDING r9c" in rc9.stdout and rc9.returncode == 0
              and not marker9c.exists()
              and not any(x.get("id") == "r9c" for x in recs), rc9.stdout[-200:])
        write_plan(clone, [["touch", str(marker9c)]])   # owner fixes the plan
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r9c", "argv": ["touch", str(marker9c)]}])
        run_broker(tmp, home)
        check("P0-9c2 corrected signature then executes the same id", marker9c.exists())

        # P0-9d rev-8 (ChatGPT re-pin-6 P1): a syntactically VALID JSON plan whose
        # top level is a LIST (not an object) used to crash verify_plan with an
        # uncaught AttributeError instead of the promised PENDING path.
        auth9d = authority_clone(tmp)
        pf9d = auth9d / "workflows/m0-plans/open.json"
        argv9d = ["touch", str(Path(tmp) / "marker9d")]
        list9d = [{"argv": argv9d, "artifacts": [], "max_runs": 1}]   # valid JSON, WRONG shape
        pf9d.write_text(json.dumps(list9d))
        for stale in (pf9d.parent / "open.json.sig", pf9d.parent / "open.sig"):
            if stale.exists():
                stale.unlink()
        r9d = sh("ssh-keygen", "-Y", "sign", "-f", str(key), "-n", "file", str(pf9d))
        assert r9d.returncode == 0, r9d.stderr
        stage_and_push(auth9d, "structurally invalid plan (list top level)")
        enqueue(clone, [{"id": "r9d", "argv": argv9d}])
        rc9d = run_broker(tmp, home)
        check("P0-9d valid-JSON list plan -> PENDING, no crash, no exec",
              rc9d.returncode == 0 and "PENDING r9d" in rc9d.stdout
              and not (Path(tmp) / "marker9d").exists(),
              f"rc={rc9d.returncode} out={rc9d.stdout[-180:]} err={rc9d.stderr[-120:]}")

        # P0-10 --once performs exactly ONE cycle (decision-line counted) and exits 0.
        # Stage exactly one fresh in-plan request so the counted cycle count is 1.
        argv10 = ["echo", "once-10"]
        write_plan(clone, [argv10])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r10", "argv": argv10}])
        r10 = run_broker(tmp, home, "--once")
        check("P0-10 --once = exactly one counted cycle, exit 0",
              r10.returncode == 0 and r10.cycles == 1 and "EXECUTED r10" in r10.stdout,
              f"rc={r10.returncode} cycles={r10.cycles}")

        # P0-11 revoke script (rev-6): selective revocation + inventory-wide
        # expected-state verification + STRICT recovery declarations.
        if shutil.which("ssh-keygen"):
            ak = Path(tmp) / "authorized_keys"
            kh = {}
            for nm in ("hermes1", "hermes2", "ownerkeep"):
                kp = Path(tmp) / f"hostkey_{nm}"
                sh("ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(kp), "-C", nm)
                kh[nm] = Path(str(kp) + ".pub").read_text().strip()
            ak.write_text("".join(v + "\n" for v in kh.values()))
            fpr = {nm: sh("ssh-keygen", "-lf", str(Path(str(kp) + ".pub"))).stdout.split()[1]
                   for nm, kp in (("hermes1", Path(tmp) / "hostkey_hermes1"),
                                  ("hermes2", Path(tmp) / "hostkey_hermes2"),
                                  ("ownerkeep", Path(tmp) / "hostkey_ownerkeep"))}
            # inventory: every credential that ever existed on this account, in
            # the setup.sh format: "<file>  <bits> SHA256:... <comment>"
            inv = Path(tmp) / "inventory.txt"
            lines = []
            for nm in ("hermes1", "hermes2", "ownerkeep"):
                rec = sh("ssh-keygen", "-lf", str(Path(tmp) / f"hostkey_{nm}.pub")).stdout.strip()
                lines.append(f"{str(ak)}  {rec}\n")
            inv.write_text("".join(lines))
            cutover = Path(tmp) / "cutover"
            rv = subprocess.run(
                ["bash", str(REVOKE), "--revoke", str(ak)],
                capture_output=True, text=True,
                env=dict(os.environ,
                         M0_REVOKE_FPR=f"{fpr['hermes1']} {fpr['hermes2']}",
                         M0_RECOVERY=f"keep:{fpr['ownerkeep']}",
                         M0_INVENTORY=str(inv),
                         CUTOVER_DIR=str(cutover)))
            remaining = ak.read_text()
            verif = cutover / "cutover-verification.txt"
            vt = verif.read_text() if verif.exists() else ""
            check("P0-11a revoke is SELECTIVE (Hermes keys gone, owner key kept)",
                  rv.returncode == 0
                  and kh["hermes1"] not in remaining and kh["hermes2"] not in remaining
                  and kh["ownerkeep"] in remaining, rv.stdout[-300:] + rv.stderr[-200:])
            check("P0-11b consolidated EXPECTED=/OBSERVED= verification record, inventory complete",
                  "REVOKE" in vt and "EXPECTED=ABSENT OBSERVED=ABSENT OK" in vt
                  and "RECOVERY" in vt and "EXPECTED=PRESENT OBSERVED=PRESENT OK" in vt
                  and vt.count("INVENTORY") == 3
                  and "FAIL" not in vt, vt[:400])
            # fail-closed: a declared recovery key that is NOT actually present
            # must FAIL the verification and exit non-zero (repair 4 enforcement).
            sh("ssh-keygen", "-q", "-t", "ed25519", "-N", "",
               "-f", str(Path(tmp) / "hostkey_ghost"), "-C", "ghost")
            ghost = sh("ssh-keygen", "-lf", str(Path(tmp) / "hostkey_ghost.pub")).stdout.split()[1]
            rv_s = subprocess.run(
                ["bash", str(REVOKE), "--revoke", str(ak)],
                capture_output=True, text=True,
                env=dict(os.environ, M0_REVOKE_FPR=fpr["hermes1"],
                         M0_RECOVERY=f"keep:{ghost}",
                         M0_INVENTORY=str(inv),
                         CUTOVER_DIR=str(Path(tmp) / "cutover-short")))
            vt_s = (Path(tmp) / "cutover-short" / "cutover-verification.txt")
            vts = vt_s.read_text() if vt_s.exists() else ""
            check("P0-11b2 declared-but-absent recovery key FAILS verification (exit non-zero)",
                  rv_s.returncode != 0
                  and "EXPECTED=PRESENT OBSERVED=ABSENT FAIL" in vts,
                  f"rc={rv_s.returncode} " + vts[:300])
            rv2 = subprocess.run(
                ["bash", str(REVOKE), "--revoke", str(ak)],
                capture_output=True, text=True,
                env=dict(os.environ, M0_REVOKE_FPR=fpr["hermes1"],
                         M0_INVENTORY=str(inv)))  # M0_RECOVERY unset
            check("P0-11c refuses to run without declared recovery path",
                  rv2.returncode != 0 and "M0_RECOVERY" in rv2.stdout + rv2.stderr)
            # rev-6 strict declaration grammar: old 'recovery:<fpr>' form is REMOVED
            rv3 = subprocess.run(
                ["bash", str(REVOKE), "--revoke", str(ak)],
                capture_output=True, text=True,
                env=dict(os.environ, M0_REVOKE_FPR=fpr["hermes1"],
                         M0_RECOVERY=f"recovery:{fpr['ownerkeep']}",
                         M0_INVENTORY=str(inv),
                         CUTOVER_DIR=str(Path(tmp) / "cutover-r3")))
            check("P0-11d removed recovery:<fpr> form is REFUSED (never implicit local-console)",
                  rv3.returncode != 0 and "unrecognized M0_RECOVERY" in rv3.stdout + rv3.stderr,
                  (rv3.stdout + rv3.stderr)[:200])
            # rev-7 (ChatGPT re-pin-5 P1): an UNSET inventory must fail closed —
            # rev-6 treated it as WARN+proceed, so the operator could skip the
            # inventory precisely when completeness mattered most.
            rv4 = subprocess.run(
                ["bash", str(REVOKE), "--revoke", str(ak)],
                capture_output=True, text=True,
                env=dict(os.environ, M0_INVENTORY="",  # explicitly unset (deterministic)
                         M0_REVOKE_FPR=fpr["hermes1"],
                         M0_RECOVERY=f"keep:{fpr['ownerkeep']}"))
            check("P0-11e missing M0_INVENTORY fails CLOSED (rev-6 WARN+proceed removed)",
                  rv4.returncode != 0 and "M0_INVENTORY" in rv4.stdout + rv4.stderr,
                  (rv4.stdout + rv4.stderr)[:200])
        else:
            check("P0-11 skipped (no ssh-keygen)", False)

        # ---- rev-6 repairs: P0-12..P0-17 (bodies matching the docstring) ----

        # P0-12 fsync durability: durable_write fsyncs the temp FILE and then the
        # parent DIRECTORY (so the rename itself survives power loss).
        spec = importlib.util.spec_from_file_location("m0_runner", RUNNER)
        runner_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runner_mod)

        def _rp(ns, *rest):
            """rev-16: in-process run_pass with the EXPLICIT dev bootstrap
            opt-in. The suite is a dev/test caller; production entry points
            must carry an expected identity or halt (P0-22u proves that)."""
            ns.dev_allow_unprovisioned_identity = True
            return runner_mod.run_pass(ns, *rest)
        probe = Path(tmp) / "fsync-probe" / "obj.json"
        with mock.patch.object(runner_mod.os, "fsync") as fs:
            runner_mod.durable_write(probe, {"hello": "world"})
        real_ok = json.loads(probe.read_text()) == {"hello": "world"}
        check("P0-12a durable_write fsyncs file AND parent dir (>=2 calls)",
              fs.call_count >= 2, f"fsync calls: {fs.call_count}")
        check("P0-12b durable_write real write is atomic + correct",
              real_ok and not probe.with_suffix(".json.tmp").exists())

        # P0-12c rev-7 (ChatGPT P1): creating a nested layout must fsync the WHOLE
        # new-directory chain, not just the immediate parent — a rename survives
        # power loss only if every new dir's ENTRY is durable too.
        deep = Path(tmp) / "fsync-probe" / "a" / "b" / "obj.json"
        with mock.patch.object(runner_mod.os, "fsync") as fs:
            runner_mod.durable_write(deep, {"n": 1})
        check("P0-12c first nested write fsyncs file + full new-directory chain",
              fs.call_count >= 4 and json.loads(deep.read_text()) == {"n": 1},
              f"fsync calls: {fs.call_count}")

        # P0-13 request-ID collision: same id, different line content.
        argv13 = ["echo", "collide-1"]
        write_plan(clone, [argv13])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r13", "argv": argv13}])
        run_broker(tmp, home)
        recs = all_records(clone)
        r13 = next((x for x in recs if x.get("id") == "r13" and "exit" in x), None)
        # second line reuses r13 with DIFFERENT argv (tamper/reuse sim)
        enqueue(clone, [{"id": "r13", "argv": ["echo", "collide-2-different"]}])
        run_broker(tmp, home)
        recs = all_records(clone)
        col = next((x for x in recs if x.get("id_collision") is True), None)
        r13b = next((x for x in recs if x.get("id") == "r13"
                     and x.get("argv") == ["echo", "collide-2-different"]
                     and "exit" in x), None)
        check("P0-13a reused id + different content -> explicit ID-COLLISION refusal",
              r13 is not None and col is not None
              and col.get("original_request_line_sha256")
              and col.get("conflicting_request_line_sha256")
              and col["original_request_line_sha256"] != col["conflicting_request_line_sha256"],
              str(col)[:300])
        check("P0-13b colliding argv NEVER executes; original disposition stands",
              r13b is None and r13 is not None and r13.get("exit") == 0)

        # P0-13c/d rev-7 blocker 1 (ChatGPT re-pin-5): collision is checked BEFORE
        # the 'started' recovery branch — a conflicting line reusing a 'started'
        # id must never masquerade as the original's UNPROVEN/recovery outcome.
        (state / "state").mkdir(parents=True, exist_ok=True)
        start_line13 = json.dumps({"id": "r13c", "argv": ["echo", "start-13"]})
        start_hash13 = hashlib.sha256(start_line13.encode()).hexdigest()
        (state / "state" / "r13c.json").write_text(json.dumps(
            {"id": "r13c", "status": "started", "updated": "2026-11-25T00:00:00+00:00",
             "note": "argv=[\"echo\", \"start-13\"]",
             "request_line_sha256": start_hash13}))
        enqueue(clone, [{"id": "r13c", "argv": ["echo", "evil-reuse"]}])
        run_broker(tmp, home)
        recs = all_records(clone)
        col13 = next((x for x in recs if x.get("id") == "r13c"
                      and x.get("id_collision") is True), None)
        unp13 = next((x for x in recs if x.get("id") == "r13c"
                      and x.get("unproven") is True), None)
        s13 = json.loads((state / "state" / "r13c.json").read_text())
        check("P0-13c collision BEFORE started-branch (ID-COLLISION, never UNPROVEN)",
              col13 is not None and unp13 is None
              and col13.get("original_status") == "started"
              and col13.get("original_request_line_sha256") == start_hash13,
              str(col13)[:250])
        check("P0-13d original 'started' state survives the collision untouched",
              s13.get("status") == "started"
              and s13.get("request_line_sha256") == start_hash13, str(s13)[:200])
        # P0-14 pinned artifacts swapped AFTER signing -> refuse before spawn.
        c14 = Path(tmp) / "counter14.txt"
        script14 = clone / "tools" / "job14.sh"
        script14.parent.mkdir(exist_ok=True)
        script14.write_text("#!/bin/sh\necho x >> " + str(c14) + "\n")
        stage_and_push(clone, "artifact v1")
        good_sha = hashlib.sha256(script14.read_bytes()).hexdigest()
        argv14 = ["sh", str(Path(".") / "tools" / "job14.sh")]
        write_plan(clone, [argv14], artifacts={tuple(argv14): [
            {"path": "tools/job14.sh", "sha256": good_sha}]})
        sign_plan_authority(tmp, key)
        # attacker with evidence-repo push rights swaps the script AFTER the owner sign
        script14.write_text("#!/bin/sh\neecho pwned >> /tmp/never\n")
        stage_and_push(clone, "artifact swap (attack sim)")
        enqueue(clone, [{"id": "r14", "argv": argv14}])
        run_broker(tmp, home)
        recs = all_records(clone)
        a14 = next((x for x in recs if x.get("id") == "r14" and "reason" in x), None)
        check("P0-14a post-sign artifact swap -> ARTIFACT-MISMATCH refusal, nothing ran",
              a14 is not None and "ARTIFACT-MISMATCH" in a14.get("reason", "")
              and not c14.exists(),
              str(a14)[:300])
        check("P0-14b refusal preserves observed vs pinned digests",
              a14 is not None and "artifact_verification" in a14
              and a14["artifact_verification"].get("tools/job14.sh", {}).get("match") is False)

        # P0-15 use budget keyed by plan+argv digest: fresh id does not reset it.
        c15 = Path(tmp) / "counter15.txt"
        argv15 = ["sh", "-c", f"echo x >> {c15}"]
        write_plan(clone, [argv15], budgets={tuple(argv15): 1})
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r15", "argv": argv15}])
        run_broker(tmp, home)
        first_count = c15.read_text().count("x") if c15.exists() else 0
        enqueue(clone, [{"id": "r15b", "argv": argv15}])   # FRESH id, same argv
        run_broker(tmp, home)
        recs = all_records(clone)
        b15 = next((x for x in recs if x.get("id") == "r15b"), None)
        second_count = c15.read_text().count("x") if c15.exists() else 0
        check("P0-15 budget survives fresh request ids (per-command key: argv+artifacts+max_runs)",
              first_count == 1 and second_count == 1
              and b15 is not None and "BUDGET-EXHAUSTED" in b15.get("reason", ""),
              f"counts {first_count}->{second_count} rec={str(b15)[:200]}")

        # P0-16 plan ABSENT -> PENDING (never a blacklisting refusal); a later
        # owner signature authorizes the same id.
        argv16 = ["touch", str(Path(tmp) / "marker16")]
        auth = authority_clone(tmp)
        (auth / "workflows/m0-plans/open.json").unlink(missing_ok=True)
        (auth / "workflows/m0-plans/open.json.sig").unlink(missing_ok=True)
        stage_and_push(auth, "withdraw plan (owner action)")
        enqueue(clone, [{"id": "r16", "argv": argv16}])
        rp = run_broker(tmp, home)
        pending_ok = "PENDING r16" in rp.stdout
        mid_recs = all_records(clone)
        check("P0-16a plan absent -> request stays PENDING, no disposition, no exec",
              pending_ok and not (Path(tmp) / "marker16").exists()
              and not any(x.get("id") == "r16" for x in mid_recs),
              rp.stdout[-300:])
        write_plan(clone, [argv16])           # same id re-entered below
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r16", "argv": argv16}])
        run_broker(tmp, home)
        recs = all_records(clone)
        r16 = next((x for x in recs if x.get("id") == "r16" and "exit" in x), None)
        check("P0-16b later owner signature authorizes the SAME id (absence != blacklist)",
              r16 is not None and (Path(tmp) / "marker16").exists(),
              str(r16)[:200])

        # P0-17 spawn OSError -> DEFINITE failed record, never UNPROVEN on restart.
        argv17 = ["m0-no-such-binary-zzz"]
        write_plan(clone, [argv17])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r17", "argv": argv17}])
        run_broker(tmp, home)
        recs = all_records(clone)
        r17 = next((x for x in recs if x.get("id") == "r17"
                    and x.get("spawn_succeeded") is False), None)
        check("P0-17a spawn OSError -> definite record (spawn_succeeded=false, never ran)",
              r17 is not None and "SPAWN-FAILED" in r17.get("error", "")
              and r17.get("exit") is None, str(r17)[:300])
        run_broker(tmp, home, "--once")       # restart over the same queue
        recs = all_records(clone)
        unp = [x for x in recs if x.get("id") == "r17" and x.get("unproven") is True]
        r17dup = [x for x in recs if x.get("id") == "r17" and x.get("spawn_succeeded") is False]
        check("P0-17b definite spawn failure never becomes UNPROVEN after restart",
              not unp and len(r17dup) == 1)

        # P0-17c rev-7 (ChatGPT re-pin-5 P1) / rev-8: the spawn catch is
        # `except Exception` around Popen CONSTRUCTION — a NON-OSError raised at
        # spawn (internal failure) never starts the process, is recorded definite
        # (spawn_succeeded=False), never 'started'. In-process: subprocess.Popen is
        # trapped by argv so only the request spawn is affected; the broker's own
        # git subprocess.run calls run untouched.
        mk17c = Path(tmp) / "marker17c"
        write_plan(clone, [["touch", str(mk17c)]])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r17c", "argv": ["touch", str(mk17c)]}])
        import types as _types
        real_popen = subprocess.Popen
        def trap_popen(cmd, *a2, **k2):
            if isinstance(cmd, (list, tuple)) and cmd and cmd[0] == "touch":
                raise ValueError("injected non-OSError at spawn")
            return real_popen(cmd, *a2, **k2)
        a17 = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                     state_dir=str(state), owner_principal=PRINCIPAL)
        L17 = runner_mod.Ledger(str(state), str(MIRRORROOT / "mirror17"))
        signers17 = Path(tmp) / "allowed_signers"
        with mock.patch.object(runner_mod.subprocess, "Popen", side_effect=trap_popen):
            _rp(a17, signers17, L17)
        recs = all_records(clone)
        r17c = next((x for x in recs if x.get("id") == "r17c"), None)
        s17c = json.loads((state / "state" / "r17c.json").read_text())
        check("P0-17c non-OSError at spawn -> definite SPAWN-FAILED, "
              "spawn_succeeded=false, never 'started', never executed",
              r17c is not None and r17c.get("spawn_succeeded") is False
              and "SPAWN-FAILED (ValueError" in r17c.get("error", "")
              and not mk17c.exists() and s17c.get("status") != "started",
              str(r17c)[:250])

        # P0-17d rev-8 (Claude re-pin-6 REQUIRED): rev-7's subprocess.run(text=True)
        # decoded output strictly AFTER the child ran; invalid UTF-8 raised
        # UnicodeDecodeError INSIDE the except-Exception "never executed" branch ->
        # spawn_succeeded=False, budget NOT consumed -> an executed command could
        # run again. rev-8 separates Popen (spawn) from communicate+lossy decode.
        # (printf \377\376 is valid shell — only the OUTPUT bytes are invalid UTF-8.)
        counter17d = Path(tmp) / "counter17d.txt"
        script17d = clone / "tools" / "job17d.sh"
        script17d.parent.mkdir(parents=True, exist_ok=True)
        script17d.write_text(f"#!/bin/sh\nprintf '\\377\\376'\n"
                             f"echo x >> {counter17d}\n")
        script17d.chmod(0o755)
        argv17d = ["sh", str(script17d)]
        write_plan(clone, [argv17d])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r17d", "argv": argv17d}])
        run_broker(tmp, home)
        recs = all_records(clone)
        r17d = next((x for x in recs if x.get("id") == "r17d"), None)
        check("P0-17d invalid-UTF8 output -> recorded EXECUTED (spawn_succeeded=true), "
              "lossy decode, never 'never executed'",
              r17d is not None and r17d.get("spawn_succeeded") is True
              and r17d.get("exit") == 0 and counter17d.exists()
              and "\ufffd" in r17d.get("stdout", ""),
              str(r17d)[:300])
        run_broker(tmp, home, "--once")   # restart over the same queue
        check("P0-17d2 executed bad-UTF8 command never re-executes across restart",
              counter17d.read_text().count("x") == 1,
              counter17d.read_text())
        enqueue(clone, [{"id": "r17d2", "argv": argv17d}])   # fresh request id
        run_broker(tmp, home)
        recs = all_records(clone)
        r17d2 = next((x for x in recs if x.get("id") == "r17d2"), None)
        check("P0-17d3 post-decode-failure execution consumed the budget "
              "(BUDGET-EXHAUSTED under fresh id, second run refused)",
              r17d2 is not None and "BUDGET-EXHAUSTED" in r17d2.get("reason", "")
              and counter17d.read_text().count("x") == 1,
              str(r17d2)[:250])

        # P0-18 rev-7 blocker 2 (ChatGPT re-pin-5): a crash AFTER the durable
        # completion record but BEFORE the state save leaves status 'started' with a
        # PROVEN outcome. Recovery must read the record and RECOVER the definite
        # result — a known outcome never degrades to UNPROVEN.
        c18 = Path(tmp) / "counter18.txt"
        script18 = clone / "tools" / "job18.sh"
        script18.parent.mkdir(parents=True, exist_ok=True)
        script18.write_text(f"#!/bin/sh\necho x >> {c18}\n")
        script18.chmod(0o755)
        argv18 = ["sh", str(script18)]
        write_plan(clone, [argv18])
        sign_plan_authority(tmp, key)
        line18 = json.dumps({"id": "r18", "argv": argv18})
        hash18 = hashlib.sha256(line18.encode()).hexdigest()
        (state / "state").mkdir(parents=True, exist_ok=True)
        (state / "state" / "r18.json").write_text(json.dumps(
            {"id": "r18", "status": "started", "updated": "2026-11-25T00:00:00+00:00",
             "note": f"argv={json.dumps(argv18)}", "request_line_sha256": hash18}))
        (state / "records").mkdir(parents=True, exist_ok=True)
        (state / "records" / "r18.json").write_text(json.dumps(
            {"id": "r18", "argv": argv18, "exit": 0, "stdout": "x\n", "stderr": "",
             "error": None, "spawn_succeeded": True, "request_line_sha256": hash18,
             "max_runs": 1, "artifact_contract": []}))
        enqueue(clone, [{"id": "r18", "argv": argv18}])
        rp18 = run_broker(tmp, home)
        recs = all_records(clone)
        unp18 = [x for x in recs if x.get("id") == "r18" and x.get("unproven") is True]
        check("P0-18a definite completion record + 'started' -> RECOVERED, never UNPROVEN",
              "RECOVERED r18" in rp18.stdout and not unp18, rp18.stdout[-250:])
        check("P0-18b recovered definite outcome never RE-EXECUTES the command",
              not c18.exists())

        # P0-18c rev-8 (ChatGPT re-pin-6 P0): the EXACT rev-6 failure window —
        # 'started' state + durable record with spawn_succeeded=FALSE (crash
        # between the definite spawn-failure record and the state save). Recovery
        # must restore the definite spawn failure: never UNPROVEN, never re-exec.
        c18c = Path(tmp) / "counter18c.txt"
        script18c = clone / "tools" / "job18c.sh"
        argv18c = ["sh", str(script18c)]
        script18c.write_text(f"#!/bin/sh\necho x >> {c18c}\n")
        script18c.chmod(0o755)
        write_plan(clone, [argv18c])
        sign_plan_authority(tmp, key)
        line18c = json.dumps({"id": "r18c", "argv": argv18c})
        hash18c = hashlib.sha256(line18c.encode()).hexdigest()
        (state / "state").mkdir(parents=True, exist_ok=True)
        (state / "state" / "r18c.json").write_text(json.dumps(
            {"id": "r18c", "status": "started", "updated": "2026-11-25T00:00:00+00:00",
             "note": f"argv={json.dumps(argv18c)}", "request_line_sha256": hash18c}))
        (state / "records").mkdir(parents=True, exist_ok=True)
        (state / "records" / "r18c.json").write_text(json.dumps(
            {"id": "r18c", "argv": argv18c, "exit": None, "stdout": "", "stderr": "",
             "error": "SPAWN-FAILED (FileNotFoundError, never executed): sim",
             "spawn_succeeded": False, "request_line_sha256": hash18c,
             "max_runs": 1, "artifact_contract": []}))
        enqueue(clone, [{"id": "r18c", "argv": argv18c}])
        rp18c = run_broker(tmp, home)
        recs = all_records(clone)
        unp18c = [x for x in recs if x.get("id") == "r18c" and x.get("unproven") is True]
        s18c = json.loads((state / "state" / "r18c.json").read_text())
        check("P0-18c started + spawn_succeeded=false record -> RECOVERED definite, "
              "never UNPROVEN",
              "RECOVERED r18c" in rp18c.stdout and not unp18c
              and s18c.get("status") in ("executed", "published"),
              f"stdout={rp18c.stdout[-200:]} state={s18c.get('status')}")
        check("P0-18c2 crash-window spawn failure never re-executes",
              not c18c.exists())

        # P0-19 rev-7 blocker 3 (ChatGPT re-pin-5): a CORRUPT durable budget file
        # must fail CLOSED — corrupt authorization state can never grant runs.
        mk19 = Path(tmp) / "marker19"
        argv19 = ["touch", str(mk19)]
        write_plan(clone, [argv19])
        sign_plan_authority(tmp, key)
        use_key19 = runner_mod.canonical_sha256([argv19, [], 1])
        ufile = state / "usage" / f"{use_key19}.json"
        ufile.parent.mkdir(parents=True, exist_ok=True)
        ufile.write_text("{not json at all")
        enqueue(clone, [{"id": "r19", "argv": argv19}])
        rp19 = run_broker(tmp, home)
        recs = all_records(clone)
        r19 = next((x for x in recs if x.get("id") == "r19"), None)
        # rev-9 (Claude re-pin-7 BLOCKING): corrupt budget state is now HELD, not
        # terminally refused. A hold writes NOTHING — no disposition, no state
        # file — identical to the unverifiable-plan PENDING path (Claude re-pin-5
        # precedent). The original id stays runnable. (rev-8 wrote a refusal
        # disposition that blocked the id forever — unverifiable-is-never-terminal
        # violation.)
        check("P0-19a corrupt budget file -> BUDGET-STATE-CORRUPT HELD (no "
              "disposition, no state file, zero exec)",
              "BUDGET-STATE-CORRUPT r19" in rp19.stdout and r19 is None
              and not mk19.exists() and not (state / "state" / "r19.json").exists())
        ufile.unlink()   # explicit owner intervention: remove the corrupt state
        # rev-9 REQUIRED test (Claude re-pin-7): repair then re-queue the ORIGINAL
        # id — a hold must let the same request id run exactly once afterwards.
        enqueue(clone, [{"id": "r19", "argv": argv19}])
        run_broker(tmp, home)
        s19 = json.loads((state / "state" / "r19.json").read_text())
        check("P0-19b owner removed corrupt file -> SAME request id r19 runs again "
              "(hold is not terminal)",
              mk19.exists() and s19.get("status") in ("executed", "published"),
              str(s19)[:200])

        # ================= rev-8 budget-history & corrupt-state block =================
        # P0-20 rev-8 (ChatGPT re-pin-6 Q2 REQUIRED): dedicated coverage for the
        # durable-record budget history that row 12 of the re-pin-6 table declared
        # untested.

        # P0-20a/b executed command + usage counter deleted -> the durable execution
        # record preserves max_runs; a fresh request id is still refused.
        mk20 = Path(tmp) / "marker20"
        argv20 = ["touch", str(mk20)]
        write_plan(clone, [argv20])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r20", "argv": argv20}])
        run_broker(tmp, home)
        check("P0-20a first execution runs the command", mk20.exists())
        use20 = runner_mod.canonical_sha256([argv20, [], 1])
        (state / "usage" / f"{use20}.json").unlink()      # simulated state loss
        mk20.unlink()
        enqueue(clone, [{"id": "r20b", "argv": argv20}])  # fresh request id
        run_broker(tmp, home)
        r20b = next((x for x in all_records(clone) if x.get("id") == "r20b"), None)
        check("P0-20b usage counter wiped -> durable-record history preserves budget "
              "(BUDGET-EXHAUSTED under fresh id, no second execution)",
              r20b is not None and "BUDGET-EXHAUSTED" in r20b.get("reason", "")
              and not mk20.exists(), str(r20b)[:220])

        # P0-20c a spawn_succeeded=false record consumes NO budget (never spawned):
        # a fresh id with the exact never-spawned argv REACHES SPAWN again (a new
        # definite spawn attempt) instead of a BUDGET-EXHAUSTED refusal. (argv17
        # is a nonexistent binary — reaching spawn at all IS the budget grant.)
        r17rec = next((x for x in all_records(clone) if x.get("id") == "r17"
                       and x.get("spawn_succeeded") is False), None)
        if r17rec is not None:
            argv20c = r17rec["argv"]
            write_plan(clone, [argv20c])
            sign_plan_authority(tmp, key)
            enqueue(clone, [{"id": "r20c", "argv": argv20c}])
            run_broker(tmp, home)
            recs20c = [x for x in all_records(clone) if x.get("id") == "r20c"]
            exhausted = [x for x in recs20c if "BUDGET-EXHAUSTED" in x.get("reason", "")]
            spawn_again = any(x.get("spawn_succeeded") is False
                              and "SPAWN-FAILED" in x.get("error", "")
                              for x in recs20c)
            check("P0-20c spawn_succeeded=false record consumed no budget (fresh-id "
                  "same argv reaches spawn again, never BUDGET-EXHAUSTED)",
                  spawn_again and not exhausted, str(recs20c)[:220])
        else:
            check("P0-20c spawn_succeeded=false record consumed no budget", False,
                  "P0-17 never-spawned record missing — cannot test budget exclusion")

        # P0-20d structurally invalid usage JSON (valid syntax, wrong shape: [])
        # -> explicit BUDGET-STATE-CORRUPT refusal, no crash, no execution (rev-8 3A).
        mk20d = Path(tmp) / "marker20d"
        argv20d = ["touch", str(mk20d)]
        write_plan(clone, [argv20d])              # must clear the plan gate first —
        sign_plan_authority(tmp, key)             # budget check runs AFTER verification
        use20d = runner_mod.canonical_sha256([argv20d, [], 1])
        (state / "usage").mkdir(parents=True, exist_ok=True)
        (state / "usage" / f"{use20d}.json").write_text("[]")   # valid JSON, not an object
        enqueue(clone, [{"id": "r20d", "argv": argv20d}])
        rp20d = run_broker(tmp, home)
        r20d = next((x for x in all_records(clone) if x.get("id") == "r20d"), None)
        # rev-9: wrong-shape usage file -> HELD (no disposition), not a refusal.
        check("P0-20d usage JSON '[]' (wrong shape) -> BUDGET-STATE-CORRUPT held, "
              "no crash, no exec, no disposition",
              "BUDGET-STATE-CORRUPT r20d" in rp20d.stdout and r20d is None
              and not mk20d.exists()
              and not (state / "state" / "r20d.json").exists(), str(rp20d.stdout)[-200:])

        # P0-20e corrupt execution-HISTORY record -> fail closed, NOT silently
        # skipped: an unparseable record HOLDS a brand-new command even though
        # the intact history around it would grant a run (rev-8 3B). rev-9
        # (Claude re-pin-7): hold, not terminal refusal — after the owner removes
        # the corrupt record, the SAME id runs.
        mk20e = Path(tmp) / "marker20e"
        argv20e = ["touch", str(mk20e)]
        write_plan(clone, [argv20e])              # clear the plan gate first
        sign_plan_authority(tmp, key)
        (state / "records" / "zz-corrupt.json").write_text("{not json at all")
        enqueue(clone, [{"id": "r20e", "argv": argv20e}])
        rp20e = run_broker(tmp, home)
        r20e = next((x for x in all_records(clone) if x.get("id") == "r20e"), None)
        check("P0-20e corrupt execution-history record -> BUDGET-STATE-CORRUPT held "
              "fail-closed (never silently skipped), no exec, no disposition",
              "BUDGET-STATE-CORRUPT r20e" in rp20e.stdout and r20e is None
              and not mk20e.exists()
              and not (state / "state" / "r20e.json").exists(),
              str(rp20e.stdout)[-200:])
        # rev-9 REQUIRED (Claude re-pin-7): repair the record, re-queue the SAME id.
        (state / "records" / "zz-corrupt.json").unlink()
        enqueue(clone, [{"id": "r20e", "argv": argv20e}])
        run_broker(tmp, home)
        check("P0-20e2 owner removed corrupt record -> SAME request id r20e runs "
              "again (hold is not terminal)", mk20e.exists())

        # P0-20f corrupt REQUEST STATE file is held, not treated as unseen (never
        # re-executed); the broker keeps running other requests.
        write_plan(clone, [["touch", str(Path(tmp) / "marker20g")]])
        sign_plan_authority(tmp, key)
        (state / "state" / "r20f.json").write_text("{broken")
        enqueue(clone, [{"id": "r20f", "argv": ["touch", str(Path(tmp) / "marker20f")]},
                        {"id": "r20g", "argv": ["touch", str(Path(tmp) / "marker20g")]}])
        rp20f = run_broker(tmp, home)
        s20f = (state / "state" / "r20f.json").read_text()
        check("P0-20f corrupt request-state file -> LEDGER-STATE-CORRUPT held, "
              "never re-executed, other requests still run",
              "LEDGER-STATE-CORRUPT r20f" in rp20f.stdout and s20f == "{broken"
              and not (Path(tmp) / "marker20f").exists()
              and (Path(tmp) / "marker20g").exists(),
              f"stdout={rp20f.stdout}")

        # ================= rev9 state-shape & timeout legs =================
        # P0-20g (ChatGPT re-pin-7 P1): a VALID-JSON NON-OBJECT request-state file
        # (e.g. [[...]]) used to crash the pass inside pending(); now held at
        # load() and skipped safely by pending(). Id stays undispositioned, cannot
        # execute, and the file is never rewritten.
        marker20h = Path(tmp) / "marker20h"
        write_plan(clone, [["touch", str(marker20h)]])
        sign_plan_authority(tmp, key)
        (state / "state" / "r20h.json").write_text('[["not","an","object"]]')
        enqueue(clone, [{"id": "r20h", "argv": ["touch", str(marker20h)]}])
        rp20h = run_broker(tmp, home)
        check("P0-20g valid-JSON non-object state file -> LEDGER-STATE-CORRUPT held, "
              "pass survives, marker NOT touched, state file untouched",
              "LEDGER-STATE-CORRUPT r20h" in rp20h.stdout
              and not marker20h.exists()
              and (state / "state" / "r20h.json").read_text() == '[["not","an","object"]]',
              f"rc={rp20h.returncode} {rp20h.stdout[-220:]}")

        # P0-20h (ChatGPT re-pin-7 P1): an UNREADABLE state file (exists, OSError
        # on read — chmod 000 as non-root) is the SAME corruption class as
        # malformed JSON: held, never silently treated as 'never seen'.
        if os.geteuid() != 0:
            marker20i = Path(tmp) / "marker20i"
            (state / "state" / "r20i.json").write_text('{"id":"r20i","status":"executed"}')
            (state / "state" / "r20i.json").chmod(0o000)
            enqueue(clone, [{"id": "r20h", "argv": ["touch", str(marker20h)]},
                            {"id": "r20i", "argv": ["touch", str(marker20i)]}])
            rp20i = run_broker(tmp, home)
            (state / "state" / "r20i.json").chmod(0o644)
            check("P0-20h unreadable state file (OSError) -> LEDGER-STATE-CORRUPT held, "
                  "never treated as unseen, nothing executed",
                  "LEDGER-STATE-CORRUPT r20i" in rp20i.stdout and not marker20i.exists(),
                  f"rc={rp20i.returncode} {rp20i.stdout[-220:]}")
        else:
            skip("P0-20h unreadable state file (OSError) hold",
                 "running as root: chmod-000 unreadability is not enforceable — "
                 "suite archive run must be executed as non-root")

        # P0-9e (Claude re-pin-7 non-blocking 1): a signed plan whose BYTES are not
        # valid UTF-8. UnicodeDecodeError is a ValueError; verify_plan must hold
        # every request PENDING, not let the decode error crash the pass. The
        # invalid bytes are signed AS-IS, so the signature itself is valid and the
        # ONLY failure is the decode.
        auth9e = authority_clone(tmp)
        pf9e = auth9e / "workflows/m0-plans/open.json"
        marker9e = Path(tmp) / "marker9e"
        pf9e.write_bytes(b'{"schema":"m0-exec-plan-v1","wave":"0","commands":['
                         b'[["touch","' + str(marker9e).encode() + b'"],[],1]]}\xff\xfe')
        for stale in (pf9e.parent / "open.json.sig", pf9e.parent / "open.sig"):
            if stale.exists():
                stale.unlink()
        sig9e = sh("ssh-keygen", "-Y", "sign", "-f", str(key), "-n", "file", str(pf9e))
        assert sig9e.returncode == 0, sig9e.stderr
        stage_and_push(auth9e, "signed plan with trailing invalid UTF-8 (attack sim)")
        enqueue(clone, [{"id": "r9e", "argv": ["touch", str(marker9e)]}])
        rp9e = run_broker(tmp, home)
        check("P0-9e signed plan with invalid UTF-8 -> pass survives, request PENDING, "
              "no traceback, nothing executed",
              rp9e.returncode == 0 and "Traceback" not in (rp9e.stdout + rp9e.stderr)
              and "PENDING r9e" in rp9e.stdout and not marker9e.exists(),
              f"rc={rp9e.returncode} out={rp9e.stdout[-220:]} err={rp9e.stderr[-120:]}")

        # P0-17e (ChatGPT re-pin-7 P0 BLOCKER): exceptions raised INSIDE the
        # TimeoutExpired handler used to escape before bump_usage and the durable
        # record — a fresh id then got a FREE attempt at the same signed command.
        # rev-9 catches kill()/reap failures at the site: the pass still writes a
        # durable post-spawn outcome AND consumes the budget. In-process mock so
        # the patch actually reaches the broker (P0-17c pattern; argv-scoped trap
        # so the broker's own git calls run untouched).
        argv17e = ["sleep", "60"]
        write_plan(clone, [argv17e])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r17e", "argv": argv17e}])

        class _TimeoutKillFail:
            def communicate(self, timeout=None):
                if timeout is not None:
                    raise subprocess.TimeoutExpired(argv17e, 3600)
                return b"", b""
            def kill(self):
                raise OSError("simulated kill() failure")

        def trap_popen17e(cmd, *a2, **k2):
            if isinstance(cmd, (list, tuple)) and cmd and cmd[0] == "sleep":
                return _TimeoutKillFail()
            return real_popen(cmd, *a2, **k2)   # real_popen bound in P0-17c leg
        a17e = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                      state_dir=str(state), owner_principal=PRINCIPAL)
        L17e = runner_mod.Ledger(str(state), str(MIRRORROOT / "mirror17e"))
        with mock.patch.object(runner_mod.subprocess, "Popen", side_effect=trap_popen17e):
            _rp(a17e, Path(tmp) / "allowed_signers", L17e)
        r17e = next((x for x in all_records(clone) if x.get("id") == "r17e"), None)
        check("P0-17e timeout whose kill() itself raises -> durable POST-SPAWN record "
              "with TIMEOUT + cleanup failure, spawn_succeeded true",
              r17e is not None and "TIMEOUT" in str(r17e.get("error", ""))
              and "simulated kill() failure" in str(r17e.get("error", ""))
              and r17e.get("spawn_succeeded") is True,
              str(r17e)[:260])
        # Budget must be consumed despite the cleanup failure: the SAME signed
        # command is BUDGET-EXHAUSTED for a fresh id afterwards.
        enqueue(clone, [{"id": "r17e2", "argv": argv17e}])
        rp17e2 = run_broker(tmp, home)
        # Same fail-closed read the broker itself uses: earlier legs deliberately
        # planted corrupt usage files ('[]'); the broker skips them (HOLD), so the
        # assertion must read them the same way, not crash on them.
        def _u(f):
            try:
                b = json.loads(f.read_text())
                return b.get("count") if isinstance(b, dict) else None
            except (json.JSONDecodeError, OSError):
                return None
        u17e = {f.stem: _u(f) for f in (state / "usage").glob("*.json")}
        check("P0-17e2 budget consumed despite timeout-cleanup failure; same signed "
              "command BUDGET-EXHAUSTED for a fresh id",
              any((v or 0) >= 1 for v in u17e.values())
              and "BUDGET-EXHAUSTED" in rp17e2.stdout,
              f"usage={u17e} out={rp17e2.stdout[-220:]}")

        # ---- rev-10 (ChatGPT re-pin-8 non-blocking 2) --------------------
        # P0-17e2 inferred bump_usage() from the budget result alone. This leg
        # PROVES the call runs during an actual execution: a clean pass runs
        # under a spy WRAPPING the real bump_usage, and the per-command counter
        # mechanically increments (before -> after == +1) across that execution.
        # Direct evidence of the post-spawn accounting call, not inference from
        # a later budget refusal. (Usage counters live at state/usage/<key>.json
        # keyed by sha256(json.dumps(argv))[:24] — see bump_usage.)
        real_bump = runner_mod.bump_usage
        argv17e2b = ["git", "rev-parse", "HEAD"]      # a planned command
        write_plan(clone, [argv17e, argv17e2b])       # keep the sleep leg planned
        sign_plan_authority(tmp, key)
        use_key17e2b = runner_mod.canonical_sha256([argv17e2b, [], 1])
        use_file17e2b = state / "usage" / f"{use_key17e2b}.json"
        before17e2b = int(json.loads(use_file17e2b.read_text())["count"]) \
            if use_file17e2b.exists() else 0
        enqueue(clone, [{"id": "r17e2b", "argv": argv17e2b}])
        # a17e / L17e from the P0-17e leg: same state dir, same authority
        with mock.patch.object(runner_mod, "bump_usage",
                               side_effect=real_bump) as bumped17e2b:
            _rp(a17e, Path(tmp) / "allowed_signers", L17e)
        after17e2b = int(json.loads(use_file17e2b.read_text())["count"]) \
            if use_file17e2b.exists() else 0
        check("P0-17e2b bump_usage EXECUTES during a real spawn + counter "
              "increments (mechanical delta, not inferred from a budget refusal)",
              bumped17e2b.call_count >= 1 and after17e2b == before17e2b + 1,
              f"calls={bumped17e2b.call_count} {before17e2b}->{after17e2b}")

        # ---- rev-10 (ChatGPT re-pin-8 BLOCKING P0; Claude re-pin-8 blocking 2) ----
        # The spawn -> durability window is fail-closed at THREE layers, each
        # injected here (P0-22 family). Injecting the accounting writes is done
        # in-process by patching Ledger.save / bump_usage side effects, mirroring
        # the exec()-env trick only where a subprocess is unavoidable; in-process
        # run_pass with trap Popen is the P0-17e mechanism.
        #
        # P0-22a/22b: budget-COUNTER write fails after a real spawn ->
        #   (a) the completion record STILL lands (surviving second ledger), the
        #       pass halts (exit 4, rev-12), publication is withheld;
        #   (b) a durable accounting-halt marker now blocks ALL dispatch on EVERY
        #       later pass — daemon retry / restart included;
        #   (c) owner removes the marker and the counter file is repaired: the
        #       execution-history record STILL exhausts the budget for a FRESH id
        #       — a completed run can never purchase a free retry.
        mk22 = Path(tmp) / "marker22"
        argv22 = ["touch", str(mk22)]
        write_plan(clone, [argv22])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22", "argv": argv22}])
        state22 = Path(tmp) / "state22"
        a22 = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                     state_dir=str(state22), owner_principal=PRINCIPAL)
        L22 = runner_mod.Ledger(str(state22), str(MIRRORROOT / "mirror22"))
        real_save = runner_mod.Ledger.save
        # Inject the failure at the accounting call itself: run_pass resolves
        # bump_usage as a module global at call time, so patching the module
        # attribute makes the REAL post-spawn code path raise at exactly the
        # counter write (OSError, like ENOSPC on the durable volume).
        with mock.patch.object(runner_mod, "bump_usage",
                               side_effect=OSError("ENOSPC simulated: usage "
                                                   "counter write failed")):
            exit22 = _rp(a22, Path(tmp) / "allowed_signers", L22)
        # (a) halted, publication withheld — BUT child ran and the LOCAL record
        # landed. Read the local durable ledger directly: publication is exactly
        # what rev-10 withholds, so the published clone must NOT contain r22 yet.
        local_rec22 = state22 / "records" / "r22.json"
        rec22 = json.loads(local_rec22.read_text()) if local_rec22.exists() else None
        check("P0-22a budget-counter write failure post-spawn -> pass halts (exit 4), "
              "publication withheld, completion record STILL durable (second ledger)",
              exit22 == 4 and rec22 is not None
              and rec22.get("spawn_succeeded") is True and "exit" in rec22
              and "BUDGET-COUNTER-WRITE-FAILED" in str(rec22.get("error", ""))
              and mk22.exists()
              and not (clone / "workflows/m0-evidence/records/r22.json").exists(),
              f"exit={exit22} rec={str(rec22)[:200]}")
        # (b) the durable marker blocks a WHOLE LATER PASS (daemon retry): a
        # fresh request with a valid plan dispatches NOTHING while it stands.
        mk22b = Path(tmp) / "marker22b"
        enqueue(clone, [{"id": "r22b", "argv": ["touch", str(mk22b)]}])
        exit22b = _rp(a22, Path(tmp) / "allowed_signers", L22)
        check("P0-22b durable accounting-halt marker blocks ALL dispatch on a LATER "
              "pass (daemon retry cannot walk past the halt)",
              exit22b == 4 and not mk22b.exists()
              and (state22 / runner_mod.ACCOUNTING_HALT_PATH).exists(),
              f"exit={exit22b} marker22b={mk22b.exists()}")
        # (c) owner removes the marker (disk repaired); counter file was never
        # written (the failed write). The record still proves one execution:
        # a FRESH id with the same argv is BUDGET-EXHAUSTED, not re-executed.
        (state22 / runner_mod.ACCOUNTING_HALT_PATH).unlink()
        (MIRRORROOT / "mirror22" / runner_mod.ACCOUNTING_HALT_PATH).unlink(
            missing_ok=True)   # rev-13: the owner clears BOTH durable copies
        mk22c = Path(tmp) / "marker22c"
        argv22c = ["touch", str(mk22c)]   # fresh path, SAME-budget-class: use
        write_plan(clone, [argv22, argv22c])   # original argv still planned
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22c", "argv": argv22}])   # SAME argv, fresh id
        exit22c = _rp(a22, Path(tmp) / "allowed_signers", L22)
        rec22c = next((x for x in all_records(clone) if x.get("id") == "r22c"), None)
        check("P0-22c after owner clears the marker + repairs the counter, the "
              "surviving record exhausts budget for a FRESH id (no free retry)",
              rec22c is not None
              and "BUDGET-EXHAUSTED" in str(rec22c.get("reason", "")
                                            + rec22c.get("error", "")),
              str(rec22c)[:220])

        # P0-22d: completion-RECORD write fails after a real spawn -> same halt +
        # marker + no publication (state save is NOT attempted past the record).
        mk22d = Path(tmp) / "marker22d"
        argv22d = ["touch", str(mk22d)]
        write_plan(clone, [argv22d])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22d", "argv": argv22d}])
        state22d = Path(tmp) / "state22d"
        a22d = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                      state_dir=str(state22d), owner_principal=PRINCIPAL)
        L22d = runner_mod.Ledger(str(state22d), str(MIRRORROOT / "mirror22d"))
        real_durable = runner_mod.durable_write
        trip22d = {"on": False}
        def durable22d(path, text):
            if trip22d["on"] and "/records/" in str(path):
                raise OSError("EROFS simulated: record write failed")
            return real_durable(path, text)
        # trip only for the r22d completion record (started save happens first)
        with mock.patch.object(runner_mod, "durable_write", side_effect=durable22d):
            trip22d["on"] = False
            # one-shot: arm once the child has spawned — arm via save spy on 'executed'
            with mock.patch.object(runner_mod.Ledger, "save", autospec=True,
                                   side_effect=lambda ledger, rid, status, note=None,
                                   req_hash=None: (
                                       trip22d.__setitem__("on", True),
                                       real_save(ledger, rid, status, note=note,
                                                 req_hash=req_hash))[-1]):
                exit22d = _rp(a22d, Path(tmp) / "allowed_signers", L22d)
        check("P0-22d completion-record write failure post-spawn -> same halt, marker "
              "written, publication withheld (no executed-without-record state)",
              exit22d == 4 and (state22d / runner_mod.ACCOUNTING_HALT_PATH).exists()
              and mk22d.exists()
              and next((x for x in all_records(clone) if x.get("id") == "r22d"),
                       None) is None,
              f"exit={exit22d}")

        # P0-22e (started-branch bad-byte RECORD): rev-9's started-branch record
        # read caught ONLY json.JSONDecodeError — a bad-byte or unreadable record
        # file CRASHED the pass mid-loop (ChatGPT re-pin-8 P0-2: worse than the
        # council described). rev-10 folds UnicodeDecodeError/OSError into
        # rec=None: a None record over a real 'started' state lands on the
        # conservative UNPROVEN refusal, never a re-execution.
        mk22e = Path(tmp) / "marker22e"
        argv22e = ["touch", str(mk22e)]
        state22e = Path(tmp) / "state22e"
        (state22e / "state").mkdir(parents=True, exist_ok=True)
        line22e = json.dumps({"id": "r22e", "argv": argv22e})
        h22e = hashlib.sha256(line22e.encode()).hexdigest()
        (state22e / "state" / "r22e.json").write_text(json.dumps(
            {"id": "r22e", "status": "started", "updated": runner_mod.now(),
             "note": "pre-rev10 crash", "request_line_sha256": h22e}))
        (state22e / "records").mkdir(parents=True, exist_ok=True)
        (state22e / "records" / "r22e.json").write_bytes(b"\xff\xfe{\x80bad")
        write_plan(clone, [argv22e])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22e", "argv": argv22e}])
        a22e = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                      state_dir=str(state22e), owner_principal=PRINCIPAL)
        L22e = runner_mod.Ledger(str(state22e), str(MIRRORROOT / "mirror22e"))
        exit22e = _rp(a22e, Path(tmp) / "allowed_signers", L22e)
        unf22e = state22e / "refusals" / "r22e.json"
        rec_un22e = json.loads(unf22e.read_text()) if unf22e.exists() else {}
        check("P0-22e bad-byte completion record over a valid 'started' state -> no "
              "crash; conservative UNPROVEN refusal, child NOT re-executed",
              exit22e == 0 and "UNPROVEN" in str(rec_un22e.get("reason", ""))
              and rec_un22e.get("unproven") is True and not mk22e.exists(),
              f"exit={exit22e} refusal={str(rec_un22e)[:160]}")
        # OWNER RECOVERY (per §3.3: restore or remove the corrupt history file).
        # The runner now copies evidence BYTE-EXACT, so the bad-byte record is
        # legitimately still in the shared ledger + published clone; remove both
        # so the remaining legs run on a recovered ledger (P0-22e proved the
        # hold; a crash-looping ledger was never the contract).
        (state / "records" / "r22e.json").unlink(missing_ok=True)
        (clone / "records" / "r22e.json").unlink(missing_ok=True)
        for d22e in ("records", "refusals"):
            (clone / "workflows/m0-evidence" / d22e / "r22e.json").unlink(missing_ok=True)

        # P0-23 (ChatGPT re-pin-8 P0-2 + non-blocking 2; Claude re-pin-8 nb 2):
        # UNDECODABLE ledger FILES — valid files, invalid UTF-8 — fold into the
        # SAME integrity holds as malformed JSON at all three ledger reads, never
        # a crash loop: (a) state file -> LEDGER-STATE-CORRUPT hold (load);
        # (b) usage file -> BUDGET-STATE-CORRUPT hold (usage_count); (c) any
        # record file -> corrupt AUDIT HISTORY hold (record_history_count scans
        # every file before argv filtering — a corrupt history can never grant).
        # Nothing executes; the corrupt bytes stay exactly as found for the owner.
        (state / "state" / "r23a.json").write_bytes(b"\xff\xfe{\x80 not utf8")
        mk23a, mk23b, mk23c = (Path(tmp) / f"marker23{c}" for c in "abc")
        argv23a, argv23b, argv23c = (["touch", str(m)] for m in (mk23a, mk23b, mk23c))
        (state / "usage" / f"{runner_mod.canonical_sha256([argv23b, [], 1])}.json").write_bytes(
            b"\x00\x81\x82 not utf8")
        (state / "records" / "corrupt23.json").write_bytes(b"\xc3\x28 not utf8")
        write_plan(clone, [argv23a, argv23b, argv23c])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r23a", "argv": argv23a},
                        {"id": "r23b", "argv": argv23b},
                        {"id": "r23c", "argv": argv23c}])
        rp23 = run_broker(tmp, home)
        check("P0-23 undecodable (non-UTF-8) state/usage/record FILES -> same "
              "integrity HOLDS as corrupt JSON at every read site, pass completes, "
              "corrupt bytes untouched, nothing executed",
              rp23.returncode == 0
              and "LEDGER-STATE-CORRUPT r23a" in rp23.stdout
              and "BUDGET-STATE-CORRUPT r23b" in rp23.stdout
              and "BUDGET-STATE-CORRUPT r23c" in rp23.stdout
              and not mk23a.exists() and not mk23b.exists() and not mk23c.exists()
              and not (state / "state" / "r23b.json").exists()
              and not (state / "state" / "r23c.json").exists()
              and (state / "state" / "r23a.json").read_bytes() == b"\xff\xfe{\x80 not utf8"
              and (state / "records" / "corrupt23.json").read_bytes() == b"\xc3\x28 not utf8",
              f"rc={rp23.returncode} out={rp23.stdout[-300:]}")

        # P0-24 (ChatGPT re-pin-8 non-blocking 3): the GENERIC post-spawn handler
        # kills AND reaps the child — a simulated communicate() blow-up on a LIVE
        # sleep child must leave no orphan: the trapped process object records
        # kill called and the reaped flag set.
        # Owner-recover the P0-23 corrupt history record FIRST so the shared
        # ledger is clean for the remaining legs (the runner requires this too).
        (state / "records" / "corrupt23.json").unlink()
        mk24 = Path(tmp) / "marker24"   # child NOT expected (killed pre-touch... race-free: sleep)
        argv24 = ["sleep", "30"]
        write_plan(clone, [argv24])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r24", "argv": argv24}])
        state24 = Path(tmp) / "state24"
        a24 = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                     state_dir=str(state24), owner_principal=PRINCIPAL)
        L24 = runner_mod.Ledger(str(state24), str(MIRRORROOT / "mirror24"))
        live24 = {}
        class _ExplodeAfterSpawn:
            def __init__(self, real):
                self._real = real
                live24["proc"] = self
                self.pid = real.pid   # rev-11 (Claude re-pin-9 nb 4): real pid
                self.killed = False
                self.reaped = False
                self._boom = True
            def communicate(self, timeout=None):
                if self._boom:
                    self._boom = False   # one-shot: the handler's cleanup call
                    raise RuntimeError("simulated pipe failure post-spawn")
                out = self._real.communicate()   # real reap
                self.reaped = True
                return out
            def kill(self):
                self.killed = True
                self._real.kill()
            def __getattr__(self, name):
                return getattr(self._real, name)
        def trap_popen24(cmd, *a2, **k2):
            if isinstance(cmd, (list, tuple)) and cmd and cmd[0] == "sleep":
                return _ExplodeAfterSpawn(real_popen(cmd, *a2, **k2))
            return real_popen(cmd, *a2, **k2)
        with mock.patch.object(runner_mod.subprocess, "Popen", side_effect=trap_popen24):
            exit24 = _rp(a24, Path(tmp) / "allowed_signers", L24)
        proc24 = live24.get("proc")
        rec24 = next((x for x in all_records(clone) if x.get("id") == "r24"), None)
        # rev-11 (Claude re-pin-9 non-blocking 4): PROVE the child is actually
        # gone — signal 0 on the real pid must raise ESRCH (already reaped),
        # not merely trust the spy's flags.
        pid_gone24 = False
        if proc24 is not None:
            try:
                os.kill(proc24.pid, 0)
            except ProcessLookupError:
                pid_gone24 = True
            except PermissionError:
                pid_gone24 = True   # exists but not ours — never happens here
        check("P0-24 generic post-spawn failure KILLS and REAPS the child (no live "
              "orphan — pid verified GONE via signal 0/ESRCH) and records "
              "POST-SPAWN-UNCERTAIN with budget consumed",
              proc24 is not None and proc24.killed and proc24.reaped is not False
              and pid_gone24
              and rec24 is not None and rec24.get("spawn_succeeded") is True
              and "POST-SPAWN-UNCERTAIN" in str(rec24.get("error", "")),
              f"killed={getattr(proc24,'killed',None)} pid_gone={pid_gone24} "
              f"rec={str(rec24)[:180]}")

        # ==================================================================
        # rev-11 (ChatGPT re-pin-9 P0 + Claude re-pin-9 BLOCKING): the marker
        # is no longer the ONLY cross-pass latch. Three layers, each injected:
        #   P0-22f  marker WRITE fails -> in-process ACCOUNTING_LATCH: a SECOND
        #           run_pass in the SAME process with a fresh id dispatches
        #           nothing (Claude's exact required test).
        #   P0-22g  marker write fails, MIRROR (independent durable path) lands
        #           -> a FRESH PROCESS refuses at the mirror (ChatGPT's exact
        #           required test); owner clears it -> the request runs once.
        #   P0-22g2 the PHYSICAL residual, proven not hidden: counter + record +
        #           marker + mirror ALL fail -> nothing durable exists -> a
        #           fresh id CAN re-dispatch. §3.3 rev-11 states exactly this;
        #           the marker/log carry use_key+argv for owner accounting.
        #   P0-22h  the THIRD accounting site (state-save failure) has its own
        #           leg (ChatGPT re-pin-9 non-blocking 4).
        #   P0-22i  pre-spawn started-save failure skips the dispatch loudly
        #           (zero side effects, no crash loop) and the pass continues
        #           (Claude re-pin-9 non-blocking 3).
        #   P0-22j  publish copy is guarded: an unreadable evidence file leaves
        #           the record pending and the NEXT pass retries the copy
        #           (Claude re-pin-9 non-blocking 2).
        #   P0-22k  ChatGPT re-pin-10 P0 CLOSED end-to-end: whole-state-root
        #           unwritable + provisioned cross-fs mirror -> a FRESH runner
        #           process (latch reset, real subprocess) refuses ALL dispatch
        #           rc 4 on the mirror alone; owner clears -> dispatches again;
        #           setup unit pins RestartPreventExitStatus=4.
        #   P0-22l  --verify ENFORCES an independent mirror WHEN CONFIGURED
        #           (equal / same-st_dev FAIL verification); UNSET verifies OK
        #           with a loud note — rev-27 owner ruling, single-device host.
        #   P0-22m  unreadable mirror (Path.exists -> OSError) is a halt, not a
        #           miss: fail closed (Claude re-pin-10 non-blocking).
        # ==================================================================
        # ---- P0-22f: in-process latch (marker write fails) ---------------
        mk22f1, mk22f2 = (Path(tmp) / f"marker22f{i}" for i in (1, 2))
        argv22f1, argv22f2 = (["touch", str(m)] for m in (mk22f1, mk22f2))
        state22f = Path(tmp) / "state22f"
        a22f = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                      state_dir=str(state22f), owner_principal=PRINCIPAL)
        L22f = runner_mod.Ledger(str(state22f), str(MIRRORROOT / "mirror22f"))
        write_plan(clone, [argv22f1, argv22f2])
        sign_plan_authority(tmp, key)
        latch0 = runner_mod.ACCOUNTING_LATCH   # snapshot: every leg below
        def durable22f(path, text):            # restores module state
            if trip22f["on"] and runner_mod.ACCOUNTING_HALT_PATH in str(path):
                raise OSError("ENOSPC simulated: halt-marker write failed")
            return real_durable(path, text)
        trip22f = {"on": True}
        # the latch only fires when write_accounting_halt IS reached (record or
        # counter site) AND the marker write then fails; r22f1 exercises the
        # counter-failure site (record durable) with the marker tripped.
        enqueue(clone, [{"id": "r22f1", "argv": argv22f1}])
        with mock.patch.object(runner_mod, "bump_usage",
                               side_effect=OSError("ENOSPC: counter")), \
             mock.patch.object(runner_mod, "durable_write", side_effect=durable22f):
            exit22f1 = _rp(a22f, Path(tmp) / "allowed_signers", L22f)
        latched_f = runner_mod.ACCOUNTING_LATCH
        with mock.patch.object(runner_mod, "durable_write", side_effect=durable22f):
            trip22f["on"] = True
            enqueue(clone, [{"id": "r22f2", "argv": argv22f2}])
            exit22f2 = _rp(a22f, Path(tmp) / "allowed_signers", L22f)
        check("P0-22f counter-write failure + halt-marker WRITE failure (record write succeeds, no mirror configured for THIS leg) sets the in-process latch: a SECOND "
              "pass in the SAME process, fresh request id, dispatches NOTHING "
              "(no durable record of the first run exists)",
              exit22f1 == 4 and latched_f is True and mk22f1.exists()
              and not (state22f / runner_mod.ACCOUNTING_HALT_PATH).exists()
              and exit22f2 == 4 and not mk22f2.exists()
              and not (state22f / "records" / "r22f2.json").exists(),
              f"e1={exit22f1} latch={latched_f} e2={exit22f2}")
        runner_mod.ACCOUNTING_LATCH = latch0   # fresh-process semantics below

        # ---- P0-22g: correlated failure, MIRROR lands -> fresh process -----
        # Counter + completion-record + PRIMARY marker writes all fail (one
        # correlated storage failure); the independent mirror path (different
        # dir, stands in for a different filesystem) SUCCEEDS. A fresh runner
        # process — with a fresh request id — must refuse at the mirror.
        mk22g, mk22g2 = (Path(tmp) / f"marker22g{i}" for i in ("", 2))
        argv22g = ["touch", str(mk22g)]
        state22g = Path(tmp) / "state22g"
        mirror22g = MIRRORROOT / "mirror22g"
        a22g = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                      state_dir=str(state22g), owner_principal=PRINCIPAL)
        L22g = runner_mod.Ledger(str(state22g), str(mirror22g))
        trip22g = {"on": True}
        def durable22g(path, text):
            p = str(path)
            if trip22g["on"] and (("/records/" in p)
                                  or (runner_mod.ACCOUNTING_HALT_PATH in p
                                      and str(mirror22g) not in p)):
                raise OSError("ENOSPC simulated: correlated state-root failure")
            return real_durable(path, text)
        write_plan(clone, [argv22g, ["touch", str(mk22g2)]])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22g", "argv": argv22g}])
        with mock.patch.object(runner_mod, "bump_usage",
                               side_effect=OSError("ENOSPC: counter")), \
             mock.patch.object(runner_mod, "durable_write", side_effect=durable22g):
            exit22g = _rp(a22g, Path(tmp) / "allowed_signers", L22g)
        mirror_marker_landed = (mirror22g / runner_mod.ACCOUNTING_HALT_PATH).exists()
        mrec = mirror_marker_landed and json.loads(
            (mirror22g / runner_mod.ACCOUNTING_HALT_PATH).read_text())
        check("P0-22g correlated counter+record+PRIMARY-marker failure: the "
              "independent MIRROR marker lands (recording use_key/argv of the "
              "command that RAN) and a FRESH process with a fresh request id "
              "refuses dispatch at the mirror",
              exit22g == 4 and mk22g.exists()
              and not (state22g / "records" / "r22g.json").exists()
              and not (state22g / runner_mod.ACCOUNTING_HALT_PATH).exists()
              and mirror_marker_landed
              and mrec.get("request_id") == "r22g" and mrec.get("argv") == argv22g
              and isinstance(mrec.get("use_key"), str) and len(mrec["use_key"]) >= 16,
              f"e={exit22g} mirror={mirror_marker_landed} rec={str(mrec)[:180]}")
        # fresh PROCESS: no in-process latch there; refuses purely on the
        # durable mirror marker (fresh id). --daemon exercises the daemon
        # decision: rc 3 + accounting halt => immediate DAEMON-EXIT, no retry.
        enqueue(clone, [{"id": "r22g2", "argv": ["touch", str(mk22g2)]}])
        rp22g = run_broker(tmp, home, "--daemon", "--state-dir", str(state22g),
                           "--halt-mirror-dir", str(mirror22g))
        check("P0-22g FRESH runner process refuses ALL dispatch on the mirror "
              "marker alone (state root has NO marker), daemon exits rc 4 "
              "(RestartPreventExitStatus — NO auto-restart), nothing executes",
              rp22g.returncode == 4 and "ACCOUNTING-HALT" in rp22g.stdout
              and "DAEMON-EXIT" in rp22g.stdout
              and not (state22g / runner_mod.ACCOUNTING_HALT_PATH).exists()
              and not mk22g2.exists(),
              f"rc={rp22g.returncode} out={rp22g.stdout[-240:]}")
        # owner recovery: clear the mirror marker -> the request runs once.
        (mirror22g / runner_mod.ACCOUNTING_HALT_PATH).unlink()
        rp22gc = run_broker(tmp, home, "--state-dir", str(state22g),
                            "--halt-mirror-dir", str(mirror22g))
        check("P0-22g owner clears the mirror marker -> daemon resumes and the "
              "queued fresh-id request executes exactly once",
              mk22g2.exists() and "EXECUTED r22g2" in rp22gc.stdout
              and rp22gc.stdout.count("EXECUTED r22g2") == 1,
              f"ran={mk22g2.exists()} out={rp22gc.stdout[-200:]}")
        runner_mod.ACCOUNTING_LATCH = latch0

        # ---- P0-22g2: the physical residual, proven (not hidden) ----------
        # If EVERY durable store fails (counter, record, primary marker AND
        # mirror), NO mechanism can make a fresh process refuse: nothing
        # durable records the run. The in-process latch still stops THIS
        # process; §3.3 rev-11 states the residual and the marker/FAILED-log
        # carry use_key+argv so the owner can account for what RAN.
        mk22r = Path(tmp) / "marker22residual"
        argv22r = ["touch", str(mk22r)]
        state22r = Path(tmp) / "state22r"
        mirror22r = MIRRORROOT / "mirror22r"
        a22r = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                      state_dir=str(state22r), owner_principal=PRINCIPAL)
        L22r = runner_mod.Ledger(str(state22r), str(mirror22r))
        trip22r = {"on": True}
        def durable22r(path, text):
            p = str(path)
            if trip22r["on"] and (("/records/" in p)
                                  or (runner_mod.ACCOUNTING_HALT_PATH in p)) \
                    and runner_mod.MIRROR_SENTINEL_NAME not in p:
                # rev-14: the gate's ONE-TIME independence sentinel is NOT an
                # accounting write; the all-durable-stores-failing leg keeps
                # proving the accounting residual, not the gate's provisioning.
                raise OSError("ENOSPC simulated: ALL durable stores failing")
            return real_durable(path, text)
        write_plan(clone, [argv22r])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22r", "argv": argv22r}])
        with mock.patch.object(runner_mod, "bump_usage",
                               side_effect=OSError("ENOSPC: counter")), \
             mock.patch.object(runner_mod, "durable_write", side_effect=durable22r):
            exit22r = _rp(a22r, Path(tmp) / "allowed_signers", L22r)
        residual_latched = runner_mod.ACCOUNTING_LATCH
        # same-process proof: the latch DOES stop the next pass despite zero
        # durable evidence anywhere.
        mk22r2 = Path(tmp) / "marker22residual2"
        write_plan(clone, [argv22r, ["touch", str(mk22r2)]])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22r2", "argv": ["touch", str(mk22r2)]}])
        exit22r2 = _rp(a22r, Path(tmp) / "allowed_signers", L22r)
        runner_mod.ACCOUNTING_LATCH = latch0   # simulate a RESTART (no latch)
        check("P0-22g2 total-durable-failure residual: with counter+record+"
              "marker+mirror ALL failing, nothing durable survives — the latch "
              "still blocks every later pass IN THIS PROCESS (fresh id refused, "
              "exit 4). THIS leg is the same-process latch only: the fresh-"
              "process cross-restart case is P0-22k (rc-4 no auto-restart + "
              "mirror-provisioned stop). §3.3 rev-12 states the residual "
              "precisely and the loud log names use_key/argv for accounting",
              exit22r == 4 and mk22r.exists() and residual_latched is True
              and exit22r2 == 4 and not mk22r2.exists()
              and not (state22r / runner_mod.ACCOUNTING_HALT_PATH).exists()
              and not (mirror22r / runner_mod.ACCOUNTING_HALT_PATH).exists()
              and not (state22r / "records" / "r22r.json").exists(),
              f"e1={exit22r} latched={residual_latched} e2={exit22r2}")

        # ---- P0-22h: the THIRD accounting site — state-save failure --------
        mk22h = Path(tmp) / "marker22h"
        argv22h = ["touch", str(mk22h)]
        state22h = Path(tmp) / "state22h"
        a22h = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                      state_dir=str(state22h), owner_principal=PRINCIPAL)
        L22h = runner_mod.Ledger(str(state22h), str(MIRRORROOT / "mirror22h"))
        write_plan(clone, [argv22h])
        sign_plan_authority(tmp, key)
        trip22h = {"on": False}
        def save22h(ledger, rid, status, note=None, req_hash=None):
            # arm only for the post-record 'executed' save; 'started' passes.
            if trip22h["on"] and status == "executed":
                raise OSError("ENOSPC simulated: state save failed")
            return real_save(ledger, rid, status, note=note, req_hash=req_hash)
        enqueue(clone, [{"id": "r22h", "argv": argv22h}])
        with mock.patch.object(runner_mod.Ledger, "save", autospec=True,
                               side_effect=save22h) as _:
            trip22h["on"] = True
            exit22h = _rp(a22h, Path(tmp) / "allowed_signers", L22h)
        check("P0-22h state-SAVE failure after a durable record -> same halt: "
              "exit 4 (rev-12 rc split), marker durable, publication withheld, record kept "
              "(third accounting site covered — ChatGPT re-pin-9 nb 4)",
              exit22h == 4 and (state22h / runner_mod.ACCOUNTING_HALT_PATH).exists()
              and (state22h / "records" / "r22h.json").exists()
              and mk22h.exists()
              and next((x for x in all_records(clone) if x.get("id") == "r22h"),
                       None) is None,
              f"e={exit22h}")
        runner_mod.ACCOUNTING_LATCH = latch0

        # ---- P0-22i: started-save failure = skip, not crash loop ----------
        mk22i1, mk22i2 = (Path(tmp) / f"marker22i{i}" for i in (1, 2))
        argv22i1, argv22i2 = (["touch", str(m)] for m in (mk22i1, mk22i2))
        state22i = Path(tmp) / "state22i"
        a22i = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                      state_dir=str(state22i), owner_principal=PRINCIPAL)
        L22i = runner_mod.Ledger(str(state22i), str(MIRRORROOT / "mirror22i"))
        write_plan(clone, [argv22i1, argv22i2])
        sign_plan_authority(tmp, key)
        def save22i(ledger, rid, status, note=None, req_hash=None):
            # PRE-spawn started-save of r22i1 fails (full disk); everything
            # else on this ledger works.
            if rid == "r22i1" and status == "started":
                raise OSError("ENOSPC simulated: started save failed")
            return real_save(ledger, rid, status, note=note, req_hash=req_hash)
        enqueue(clone, [{"id": "r22i1", "argv": argv22i1},
                        {"id": "r22i2", "argv": argv22i2}])
        import io as _io22i
        _buf22i = _io22i.StringIO()
        _real_log22i = runner_mod.log
        def _cap22i(msg):
            _buf22i.write(str(msg) + "\n")
        with mock.patch.object(runner_mod.Ledger, "save", autospec=True,
                               side_effect=save22i), \
             mock.patch.object(runner_mod, "log", side_effect=_cap22i):
            exit22i = _rp(a22i, Path(tmp) / "allowed_signers", L22i)
        check("P0-22i pre-spawn started-save failure: NO dispatch for that "
              "request (child never created, zero side effects), pass CONTINUES "
              "and executes the next request — no crash loop (Claude nb 3)",
              exit22i == 0 and "STARTED-SAVE-FAILED r22i1" in _buf22i.getvalue()
              and not mk22i1.exists()
              and not (state22i / "state" / "r22i1.json").exists()
              and mk22i2.exists() and "EXECUTED r22i2" in _buf22i.getvalue(),
              f"e={exit22i} log={_buf22i.getvalue()[-200:]}")

        # ---- P0-22j: publish copy guarded, retried next pass --------------
        mk22j = Path(tmp) / "marker22j"
        argv22j = ["touch", str(mk22j)]
        state22j = Path(tmp) / "state22j"
        a22j = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                      state_dir=str(state22j), owner_principal=PRINCIPAL)
        L22j = runner_mod.Ledger(str(state22j), str(MIRRORROOT / "mirror22j"))
        write_plan(clone, [argv22j])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22j", "argv": argv22j}])
        real_read_bytes = Path.read_bytes
        trip22j = {"on": True}
        def rb22j(self):
            if trip22j["on"] and str(self).endswith("state22j/records/r22j.json"):
                raise OSError("EIO simulated: evidence file unreadable")
            return real_read_bytes(self)
        _buf22j = _io22i.StringIO()
        def _cap22j(msg):
            _buf22j.write(str(msg) + "\n")
        with mock.patch.object(Path, "read_bytes", new=rb22j), \
             mock.patch.object(runner_mod, "log", side_effect=_cap22j):
            exit22j1 = _rp(a22j, Path(tmp) / "allowed_signers", L22j)
        trip22j["on"] = False
        status_after_p1 = json.loads((state22j / "state" / "r22j.json").read_text())\
                          .get("status")
        exit22j2 = _rp(a22j, Path(tmp) / "allowed_signers", L22j)
        check("P0-22j unreadable evidence file in the publish loop: pass does NOT "
              "crash, record stays NOT-published with a loud PUBLISH-COPY-FAILED "
              "line and exit 3 = publication pending, the NEXT pass completes the "
              "copy and publishes (Claude nb 2)",
              exit22j1 == 3 and "PUBLISH-COPY-FAILED" in _buf22j.getvalue()
              and (state22j / "records" / "r22j.json").exists()
              and status_after_p1 != "published"
              and exit22j2 == 0
              and json.loads((state22j / "state" / "r22j.json").read_text())
                     .get("status") == "published"
              and (clone / "workflows/m0-evidence/records/r22j.json").exists(),
              f"e1={exit22j1} e2={exit22j2} "
              f"status_after_p2={json.loads((state22j / 'state' / 'r22j.json').read_text()).get('status')} "
              f"clone_file={(clone / 'workflows/m0-evidence/records/r22j.json').exists()} "
              f"log={_buf22j.getvalue()[-200:]}")

        # ---- P0-22k: the fresh-PROCESS stop ChatGPT re-pin-10 demanded ------
        # ChatGPT's scenario verbatim: counter, completion record AND primary
        # halt marker all fail; the mirror IS provisioned (rev-12 --verify
        # requires it on a DIFFERENT filesystem, mirrored here via
        # tempfile.mkdtemp on /dev/shm). Prove: (1) the mirror holds the halt
        # while the state root has no marker; (2) an in-process pass is blocked
        # rc 4; (3) the latch is RESET to simulate a real restart and a
        # GENUINELY FRESH runner PROCESS (subprocess; no inherited state)
        # refuses a fresh id rc 4, dispatches nothing, on the mirror alone;
        # (4) the owner clears the mirror -> the same fresh-process invocation
        # now dispatches normally (the stop is the mirror, not a permanent
        # brick); (5) the provisioned systemd unit carries
        # RestartPreventExitStatus=4, so a real supervisor does not
        # auto-restart past the rc-4 halt at all (ChatGPT re-pin-10 P0 closed
        # at BOTH layers: exit status + independent durable stop).
        import tempfile as _tf22
        crossfs = Path(_tf22.mkdtemp(prefix="m0-crossfs-", dir="/dev/shm"))
        mirror22k = crossfs / "mirror"
        mirror22k.mkdir()
        mk22k = Path(tmp) / "marker22k"
        mk22k2 = Path(tmp) / "marker22k2"
        argv22k = ["touch", str(mk22k)]
        state22k = Path(tmp) / "state22k"
        a22k = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                      state_dir=str(state22k), owner_principal=PRINCIPAL)
        L22k = runner_mod.Ledger(str(state22k), str(mirror22k))
        trip22k = {"on": False}
        def durable22k(path, text):
            # the disk fills DURING execution: the pre-spawn started-save and
            # the final completion record land; only counter-time writes (used
            # by the bump_usage patch) and the halt marker's primary write
            # fail — the exact ChatGPT scenario minus the child's own output.
            q = str(path)
            if trip22k["on"] and str(mirror22k) not in q and (
                    (str(state22k) + os.sep) in q
                    or runner_mod.ACCOUNTING_HALT_PATH in q):
                raise OSError("ENOSPC simulated: state root full")
            return real_durable(path, text)
        write_plan(clone, [argv22k, ["touch", str(mk22k2)]])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22k", "argv": argv22k}])
        def bump22k(*argl, **kw):
            trip22k["on"] = True
            raise OSError("ENOSPC: counter")
        with mock.patch.object(runner_mod, "bump_usage", side_effect=bump22k), \
             mock.patch.object(runner_mod, "durable_write", side_effect=durable22k):
            exit22k1 = _rp(a22k, Path(tmp) / "allowed_signers", L22k)
        latch_after22k = runner_mod.ACCOUNTING_LATCH
        runner_mod.ACCOUNTING_LATCH = False          # simulate the restart
        mirror_only_stop = ((mirror22k / runner_mod.ACCOUNTING_HALT_PATH).exists()
                            and not (state22k / runner_mod.ACCOUNTING_HALT_PATH).exists())
        exit22k2 = _rp(a22k, Path(tmp) / "allowed_signers", L22k)
        # a queue line added AFTER the halted pass: only a fresh process would
        # ever see it — exactly ChatGPT's "a fresh request id after restart".
        enqueue(clone, [{"id": "r22k2", "argv": ["touch", str(mk22k2)]}])
        fresh22k = run_broker(tmp, home, "--once", "--state-dir", str(state22k),
                              "--halt-mirror-dir", str(mirror22k))
        r22k_before_clear = mk22k2.exists()   # nothing dispatched while stopped
        (mirror22k / runner_mod.ACCOUNTING_HALT_PATH).unlink()   # owner clears
        fresh22k2 = run_broker(tmp, home, "--once", "--state-dir", str(state22k),
                               "--halt-mirror-dir", str(mirror22k))
        unit22k = (ROOT / "scripts" / "m0-broker-setup.sh").read_text()
        check("P0-22k fresh-process cross-restart stop (ChatGPT re-pin-10 P0): "
              "state-root-unwritable scenario — counter+record+primary marker all "
              "fail, mirror (provisioned, separate fs) lands; same-process pass "
              "blocked rc 4; latch reset (restart simulated) and a FRESH runner "
              "PROCESS refuses the queue rc 4 with zero dispatch on the mirror "
              "alone; owner clears mirror -> fresh process dispatches normally "
              "(exit 0, fresh child ran); setup unit sets "
              "RestartPreventExitStatus=4 so systemd does not auto-restart past rc 4",
              exit22k1 == 4 and mk22k.exists() and latch_after22k is True
              and mirror_only_stop and exit22k2 == 4
              and fresh22k.returncode == 4 and fresh22k.cycles == 0
              and not r22k_before_clear
              and fresh22k2.returncode == 0 and fresh22k2.cycles == 1
              and mk22k2.exists()
              and "RestartPreventExitStatus=4" in unit22k
              and "Restart=on-failure" in unit22k
              # rev-13 (ChatGPT re-pin-11 repair 2 + Claude blocking): the unit
              # must not merely restart-suppress — systemd must refuse to even
              # START with an invalid mirror (ExecStartPre --verify carrying the
              # SAME state+mirror paths), and phase 1 must abort when the
              # mirror merely points at the same filesystem (st_dev check), and
              # phase 2's verify must carry the provisioned mirror (repair 1).
              and "ExecStartPre=/usr/bin/python3 /opt/m0-broker/runner.py " \
                  "--verify --state-dir $STATE_DIR --halt-mirror-dir $HALT_MIRROR" \
                  in unit22k
              and "stat -c %d" in unit22k and "SAME filesystem" in unit22k
              and '--halt-mirror-dir "$UNIT_MIRROR"' in unit22k
              # rev-14 (ChatGPT re-pin-12 ask + Claude NB1): setup must
              # PROVISION the per-pass gate sentinel (so a running service
              # never dispatches into an unverified mirror) and the unit gains
              # the mount-dependency belt — deliberately NOT a substitute for
              # the runner's own per-pass st_dev gate (P0-22q).
              and "RequiresMountsFor=$HALT_MIRROR" in unit22k
              and ".m0-mirror-independent" in unit22k,
              f"e1={exit22k1} mo={mirror_only_stop} e2={exit22k2} "
              f"fresh={fresh22k.returncode}/{fresh22k.cycles} r2={mk22k2.exists()} "
              f"cleared={fresh22k2.returncode}/{fresh22k2.cycles}")

        # ---- P0-22l: --verify gate, rev-27 owner-ruling semantics -----------
        # §3.3's bounded-residual claim describes only what setup provisions.
        # OWNER RULING 2026-12-31 (rev-27, single-device host): an UNSET mirror
        # is a LEGAL DEGRADED MODE — --verify passes it with a loud named note.
        # A CONFIGURED mirror must still be independent: equal to the state dir
        # or same-st_dev FAILs verification (a correlated storage failure would
        # kill both stores); a separate-filesystem mirror verifies OK.
        fresh22l0 = run_broker(tmp, home, "--verify", "--state-dir", str(state22k),
                               "--halt-mirror-dir", str(mirror22k))
        fresh22l1 = run_broker(tmp, home, "--verify", "--state-dir", str(state22k),
                               "--halt-mirror-dir", "")
        fresh22l2 = run_broker(tmp, home, "--verify", "--state-dir", str(state22k),
                               "--halt-mirror-dir", str(state22k))
        fresh22l3 = run_broker(tmp, home, "--verify", "--state-dir", str(state22k),
                               "--halt-mirror-dir", str(Path(tmp) / "state22k-samefs"))
        check("P0-22l --verify enforces an INDEPENDENT halt mirror WHEN one is "
              "configured (rev-27 owner ruling 2026-12-31: an UNSET mirror is a "
              "legal degraded mode on single-device hosts — verifies OK with a "
              "loud MIRROR-OPTIONAL-UNCONFIGURED note); equal-to-state-dir and "
              "same-st_dev mirrors each still FAIL verification (exit 1, loud "
              "named reason); a separate-filesystem mirror verifies OK (exit 0) "
              "— an independent mirror is optional, a fake one is not",
              fresh22l0.returncode == 0 and "VERIFY OK" in fresh22l0.stdout
              and fresh22l1.returncode == 0
              and "VERIFY NOTE (MIRROR-OPTIONAL-UNCONFIGURED)" in fresh22l1.stdout
              and "VERIFY OK" in fresh22l1.stdout
              and fresh22l2.returncode == 1 and "not independent" in fresh22l2.stdout
              and fresh22l3.returncode == 1 and "shares filesystem" in fresh22l3.stdout,
              f"v0={fresh22l0.returncode} v1={fresh22l1.returncode} "
              f"v2={fresh22l2.returncode} v3={fresh22l3.returncode} "
              f"o1={fresh22l1.stdout[-160:]} o3={fresh22l3.stdout[-160:]}")

        # ---- P0-22m: mirror unreadable => fail CLOSED (Claude re-pin-10 nb) --
        # Path.exists() itself raises OSError on a stale/unmounted mount. An
        # unreadable mirror is treated as a halt (stop), never as 'no marker'.
        state22m = Path(tmp) / "state22m"
        mirror22m = MIRRORROOT / "mirror22m"
        mirror22m.mkdir()
        # rev-15: pre-provision the sentinel (legacy first-contact bootstrap)
        # so the per-pass gate passes and this leg exercises the MIRROR MARKER
        # READ ESTALE path — the trap below fires at Path.exists, and the gate
        # now fail-closes on its own probe instead.
        runner_mod.mirror_token_write(
            mirror22m / runner_mod.MIRROR_SENTINEL_NAME, "")
        mk22m = Path(tmp) / "marker22m"
        argv22m = ["touch", str(mk22m)]
        a22m = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                      state_dir=str(state22m), owner_principal=PRINCIPAL)
        L22m = runner_mod.Ledger(str(state22m), str(mirror22m))
        write_plan(clone, [argv22m])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22m", "argv": argv22m}])
        real_exists = Path.exists
        def exists22m(self, **kw):
            if str(self).startswith(str(mirror22m)):
                raise OSError("ESTALE simulated: stale mount on halt mirror")
            return real_exists(self, **kw)
        _buf22m = _io22i.StringIO()
        def _cap22m(msg):
            _buf22m.write(str(msg) + "\n")
        with mock.patch.object(Path, "exists", new=exists22m), \
             mock.patch.object(runner_mod, "log", side_effect=_cap22m):
            exit22m = _rp(a22m, Path(tmp) / "allowed_signers", L22m)
        check("P0-22m halt-mirror read failure (Path.exists raising OSError on a "
              "stale mount) is treated as a halt: loud MIRROR-READ-FAILED line, "
              "rc 4, nothing dispatched, no crash (Claude nb: fail closed)",
              exit22m == 4 and "MIRROR-READ-FAILED" in _buf22m.getvalue()
              and "ACCOUNTING-HALT" in _buf22m.getvalue()
              and not mk22m.exists(),
              f"e={exit22m} log={_buf22m.getvalue()[-220:]}")

        # ---- P0-22n: START-TIME mirror gate (rev-27 owner-ruling semantics) -
        # OWNER RULING 2026-12-31: the host carries ONE storage device, so an
        # UNSET mirror is legal degraded mode — the pass PROCEEDS (dispatches,
        # loud MIRROR-OPTIONAL-UNCONFIGURED line). A mirror EQUAL to the state
        # root still halts fail-closed rc 4 before any dispatch (MIRROR-CONFIG-
        # INVALID): an independent mirror is optional, a fake one is not. A
        # distinct configured mirror passes the gate and keeps the full
        # rev-13..rev-17 machinery unchanged.
        state22n = Path(tmp) / "state22n"
        argv22n = ["touch", str(Path(tmp) / "marker22n")]
        write_plan(clone, [argv22n])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22n", "argv": argv22n}])
        gate_n1 = run_broker(tmp, home, "--once", "--state-dir", str(state22n),
                             "--halt-mirror-dir", "")
        gate_n2 = run_broker(tmp, home, "--once", "--state-dir", str(state22n),
                             "--halt-mirror-dir", str(state22n))
        marker_after_gate = (Path(tmp) / "marker22n").exists()  # capture BEFORE the restore run
        gate_n3 = run_broker(tmp, home, "--once", "--state-dir", str(state22n),
                             "--halt-mirror-dir", str(MIRRORROOT / "mirror22n"))
        check("P0-22n rev-27 start-time gate: an UNCONFIGURED mirror is legal "
              "degraded mode — dispatch proceeds (rc 0, cycles 1, child ran, "
              "loud MIRROR-OPTIONAL-UNCONFIGURED line); a mirror EQUAL to the "
              "state root still refuses the pass rc 4 (MIRROR-CONFIG-INVALID, "
              "zero decision lines); a distinct mirror passes the gate (owner "
              "ruling 2026-12-31 supersedes the rev-13 unset-mirror halt)",
              gate_n1.returncode == 0 and gate_n1.cycles == 1
              and "MIRROR-OPTIONAL-UNCONFIGURED" in gate_n1.stdout
              and marker_after_gate
              and gate_n2.returncode == 4 and gate_n2.cycles == 0
              and "MIRROR-CONFIG-INVALID" in gate_n2.stdout
              and gate_n3.returncode == 0 and gate_n3.cycles == 0,
              f"n1={gate_n1.returncode}/{gate_n1.cycles} mk={marker_after_gate} "
              f"n2={gate_n2.returncode}/{gate_n2.cycles} "
              f"n3={gate_n3.returncode}/{gate_n3.cycles}")

        # ---- P0-22o: PRIMARY marker unreadable => fail CLOSED (rev-13 #4) ---
        # The 22m leg covers the MIRROR read; this covers the PRIMARY: a pass
        # that cannot read its own halt file treats the unknown as a halt (rc
        # 4), records the read-error condition on the mirror (the only durable
        # copy of this stop), names 'primary marker unreadable' in the halt
        # line, and dispatches nothing.
        mk22o = Path(tmp) / "marker22o"
        argv22o = ["touch", str(mk22o)]
        state22o = Path(tmp) / "state22o"
        mirror22o = MIRRORROOT / "mirror22o"
        mirror22o.mkdir()
        mk22o_pre = state22o / runner_mod.ACCOUNTING_HALT_PATH
        mk22o_pre.parent.mkdir(parents=True, exist_ok=True)
        mk22o_pre.write_text('{"accounting_halt": true}\n')  # content irrelevant: read FAILS
        a22o = _types.SimpleNamespace(repo=str(clone), branch="m0-evidence", poll=1,
                                      state_dir=str(state22o), owner_principal=PRINCIPAL)
        L22o = runner_mod.Ledger(str(state22o), str(mirror22o))
        write_plan(clone, [argv22o])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22o", "argv": argv22o}])
        real_exists22o = Path.exists
        def exists22o(self, **kw):
            if str(self) == str(mk22o_pre):
                raise OSError("EACCES simulated: primary halt file unreadable")
            return real_exists22o(self, **kw)
        _buf22o = _io22i.StringIO()
        with mock.patch.object(Path, "exists", new=exists22o), \
             mock.patch.object(runner_mod, "log",
                               side_effect=lambda m: _buf22o.write(str(m) + "\n")):
            exit22o = _rp(a22o, Path(tmp) / "allowed_signers", L22o)
        ann22o = None
        try:
            ann22o = json.loads((mirror22o / runner_mod.ACCOUNTING_HALT_PATH).read_text())
        except (OSError, json.JSONDecodeError):
            pass
        log22o = _buf22o.getvalue()
        check("P0-22o rev-13 repair 4: primary halt-marker read raising OSError is "
              "fail-closed — loud PRIMARY-MARKER-READ-FAILED, ACCOUNTING-HALT names "
              "'primary marker unreadable', rc 4, nothing dispatched, and the "
              "read-error condition is RECORDED on the mirror "
              "(primary_marker_read_failed=true — the unknown primary cannot be "
              "annotated, the mirror is this stop's only durable copy)",
              exit22o == 4 and "PRIMARY-MARKER-READ-FAILED" in log22o
              and "primary marker unreadable" in log22o
              and not mk22o.exists()
              and ann22o is not None and ann22o.get("primary_marker_read_failed") is True,
              f"e={exit22o} ann={ann22o} log={log22o[-200:]}")

        # ---- P0-22p: mirror-write FAILURE after primary success is RECORDED --
        # rev-13 repair 3 (ChatGPT re-pin-11 durability P1): the residual
        # sequence is single-point (primary durable -> mirror write fails ->
        # later state-root loss loses everything). The mirror failure must
        # therefore be VISIBLE: the primary marker is re-written with
        # mirror_write_failed=true + the error, log line stays loud.
        state22p = Path(tmp) / "state22p"
        mirror22p = MIRRORROOT / "mirror22p"
        mirror22p.mkdir()
        L22p = runner_mod.Ledger(str(state22p), str(mirror22p))
        def dw22p(path, obj):
            if str(mirror22p) in str(path):
                raise OSError("EROFS simulated: mirror volume gone")
            return real_durable(path, obj)
        _buf22p = _io22i.StringIO()
        with mock.patch.object(runner_mod, "durable_write", side_effect=dw22p), \
             mock.patch.object(runner_mod, "log",
                               side_effect=lambda m: _buf22p.write(str(m) + "\n")):
            runner_mod.write_accounting_halt(L22p, "r22p", "counter write lost",
                                             use_key="uk22p", argv=["true"])
        try:
            ann22p = json.loads((state22p / runner_mod.ACCOUNTING_HALT_PATH).read_text())
        except (OSError, json.JSONDecodeError):
            ann22p = None
        # Honest bounding (ChatGPT re-pin-11 repair 3, menu item 2): the
        # recorded condition lives in the PRIMARY marker. Simulate the later
        # state-root loss: wipe the root, prove the mirror holds nothing (its
        # write failed), and show a fresh process DOES dispatch — the residual
        # is exactly the named single-point sequence, not an overclaim. §3.3
        # rev-13 names this sequence; this leg proves the bound is real.
        argv22p2 = ["touch", str(Path(tmp) / "marker22p2")]
        write_plan(clone, [argv22n, argv22p2])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22p2", "argv": argv22p2}])
        import shutil as _sh22p
        _sh22p.rmtree(state22p)
        mirror_empty22p = not (mirror22p / runner_mod.ACCOUNTING_HALT_PATH).exists()
        fresh22p = run_broker(tmp, home, "--once", "--state-dir", str(state22p),
                              "--halt-mirror-dir", str(mirror22p))
        check("P0-22p rev-13 repair 3: accounting-halt MIRROR-write failure after a "
              "primary success is an explicitly RECORDED recovery condition — the "
              "primary marker carries mirror_write_failed=true + mirror_write_error, "
              "ACCOUNTING-HALT-MIRROR-FAILED is logged loud; and the residual is "
              "HONESTLY BOUNDED (proven, not asserted): the record lives in the "
              "primary marker, so after a LATER state-root loss with an empty "
              "mirror a fresh process DOES dispatch — exactly the single-point "
              "sequence §3.3 rev-13 names, and nothing broader",
              ann22p is not None and ann22p.get("mirror_write_failed") is True
              and "EROFS simulated" in str(ann22p.get("mirror_write_error"))
              and "ACCOUNTING-HALT-MIRROR-FAILED" in _buf22p.getvalue()
              and ann22p.get("request_id") == "r22p"
              and mirror_empty22p
              and fresh22p.returncode == 0 and fresh22p.cycles == 1
              and (Path(tmp) / "marker22p2").exists(),
              f"ann={ann22p} me={mirror_empty22p} "
              f"fresh={fresh22p.returncode}/{fresh22p.cycles} "
              f"log={_buf22p.getvalue()[-160:]}")

        # ---- P0-22y: MARKER-ONLY MODE STILL FAILS CLOSED (rev-27 owner ------
        # ruling). With NO independent mirror configured (the legal degraded
        # mode on the single-device host), the state-root accounting-halt
        # marker ALONE must stop a FRESH process: rc 4, zero dispatch, child
        # never runs — removing the mirror removes a COPY of the stop, never
        # the stop itself. Second leg: after the owner deletes the marker
        # (repair), the same no-mirror command dispatches normally, proving the
        # halt was marker-driven and OPTIONAL-mode dispatch never depended on
        # the mirror existing.
        state22y = Path(tmp) / "state22y"
        state22y.mkdir(parents=True)
        (state22y / "accounting-halt.json").write_text(
            '{"reason": "fixture: rev-27 P0-22y marker-only durability"}')
        marker22y = Path(tmp) / "marker22y"
        argv22y = ["touch", str(marker22y)]
        write_plan(clone, [argv22y]); sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22y", "argv": argv22y}])
        y1 = run_broker(tmp, home, "--once", "--state-dir", str(state22y),
                        "--halt-mirror-dir", "")   # EXPLICIT unset
        mk_after_y1 = marker22y.exists()   # snapshot BEFORE any repair run
        y2 = None
        if y1.returncode == 4:
            (state22y / "accounting-halt.json").unlink()   # owner repair
            y2 = run_broker(tmp, home, "--once", "--state-dir", str(state22y),
                           "--halt-mirror-dir", "")   # EXPLICIT unset
        check("P0-22y rev-27 marker-only mode: with no mirror configured, a "
              "durable state-root accounting halt stops a fresh process rc 4 "
              "with zero dispatch (MIRROR-OPTIONAL-UNCONFIGURED named, child "
              "never runs); after the owner removes the marker the same "
              "no-mirror pass dispatches normally (rc 0, cycles 1) — the stop "
              "never depended on the mirror",
              y1.returncode == 4 and y1.cycles == 0 and not mk_after_y1
              and "ACCOUNTING-HALT" in y1.stdout
              and "MIRROR-OPTIONAL-UNCONFIGURED" in y1.stdout
              and y2 is not None and y2.returncode == 0 and y2.cycles == 1
              and marker22y.exists(),
              f"y1={y1.returncode}/{y1.cycles} mk1={mk_after_y1} "
              f"y2={y2} mk2={marker22y.exists()}")

        # ---- P0-22q: PER-PASS mirror independence (rev-14, ChatGPT
        # re-pin-12 new P1). Every run below is a FRESH PROCESS via
        # run_broker --once: direct invocation, systemd ExecStartPre never
        # ran (case (d)). No mount namespace exists here, so the lost-mount
        # sequence is proven at BOTH landing positions the runner can
        # observe on the configured path — an EMPTY same-fs directory
        # (sentinel absent: the provisioning write SUCCEEDS and the
        # post-provision st_dev compare must still halt, Claude NB1; that is
        # also case (a): same fs, different directory, config check passes)
        # and a same-fs STALE SENTINEL (sentinel present, stat catches it
        # before any trust — cases (b)+(c)). The unreadable-mirror landing
        # is P0-22m. Fresh-process-per-case covers (c).
        state22q = Path(tmp) / "state22q"
        good22q = MIRRORROOT / "mirror22q"
        exposed22q = Path(tmp) / "mirror-exposed22q"   # SAME fs as state22q
        stale22q = Path(tmp) / "mirror-stale22q"       # same fs, seeded sentinel
        argvq1 = ["touch", str(Path(tmp) / "marker22q1")]
        argvq2 = ["touch", str(Path(tmp) / "marker22q2")]
        argvq3 = ["touch", str(Path(tmp) / "marker22q3")]
        write_plan(clone, [argvq1, argvq2, argvq3])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22q1", "argv": argvq1}])
        q1 = run_broker(tmp, home, "--once", "--state-dir", str(state22q),
                        "--halt-mirror-dir", str(good22q))
        check("P0-22q rev-14 control: a fresh process provisions the "
              "independence sentinel ON THE INDEPENDENT filesystem and "
              "dispatches normally — the per-pass gate is not a permanent "
              "stop and provisioning persists across processes",
              q1.returncode == 0 and q1.cycles == 1
              and (good22q / runner_mod.MIRROR_SENTINEL_NAME).exists()
              and (Path(tmp) / "marker22q1").exists(),
              f"q1={q1.returncode}/{q1.cycles} out={q1.stdout[-160:]}")
        # case (a) + (d): direct --once (no ExecStartPre ran) with a mirror
        # path the CONFIG check accepts (set, != root) that sits on the state
        # fs — a lost mount re-exposing its empty underlying directory.
        enqueue(clone, [{"id": "r22q2", "argv": argvq2},
                        {"id": "r22q3", "argv": argvq3}])
        exposed22q.mkdir(parents=True, exist_ok=True)  # exposed mountpoint
        q2 = run_broker(tmp, home, "--once", "--state-dir", str(state22q),
                        "--halt-mirror-dir", str(exposed22q))
        # rev-15 (Claude re-pin-13): the gate NEVER creates a missing mirror
        # path — a fresh process whose configured mirror does not exist halts
        # rc 4 and provisions no directory.
        q2b = run_broker(tmp, home, "--once", "--state-dir", str(state22q),
                         "--halt-mirror-dir", str(Path(tmp) / "mirror-absent22q"))
        check("P0-22q cases (a)+(d): direct --once bypassing systemd with a "
              "SAME-FILESYSTEM mirror in a different directory halts rc 4 "
              "(MIRROR-NOT-INDEPENDENT), zero decision lines, child never "
              "runs — provision-then-compare catches the first-contact write",
              q2.returncode == 4 and q2.cycles == 0
              and "MIRROR-NOT-INDEPENDENT" in q2.stdout
              and not (Path(tmp) / "marker22q2").exists()
              and q2b.returncode == 4 and q2b.cycles == 0
              and "does not exist" in q2b.stdout
              and not (Path(tmp) / "mirror-absent22q").exists(),
              f"q2={q2.returncode}/{q2.cycles} q2b={q2b.returncode} "
              f"out={q2.stdout[-200:]}")
        # cases (b)+(c): sentinel RESOLVING on the state fs (the state a lost
        # mount leaves when a durable trace survives in the exposed dir) hits
        # the sentinel-stat path directly in a FRESH process — no
        # provisioning trust before the compare.
        stale22q.mkdir(parents=True, exist_ok=True)
        (stale22q / runner_mod.MIRROR_SENTINEL_NAME).write_text("stale\n")
        q3 = run_broker(tmp, home, "--once", "--state-dir", str(state22q),
                        "--halt-mirror-dir", str(stale22q))
        check("P0-22q cases (b)+(c): a fresh process whose mirror sentinel "
              "resolves on the STATE filesystem (lost mount / stale "
              "sentinel) halts rc 4 on the sentinel stat itself — MIRROR-NOT-"
              "INDEPENDENT, zero dispatch",
              q3.returncode == 4 and q3.cycles == 0
              and "MIRROR-NOT-INDEPENDENT" in q3.stdout
              and not (Path(tmp) / "marker22q3").exists(),
              f"q3={q3.returncode}/{q3.cycles} out={q3.stdout[-200:]}")
        # config-conditional, not sticky: the SAME pending queue dispatches
        # once each the moment the independent mirror is back (P0-22n shape).
        q4 = run_broker(tmp, home, "--once", "--state-dir", str(state22q),
                        "--halt-mirror-dir", str(good22q))
        check("P0-22q restore: with the independent mirror configured again "
              "the SAME pending queue (r22q2, r22q3) dispatches exactly once "
              "each — the per-pass halt is a fail-closed gate, not a "
              "permanent stop",
              q4.returncode == 0 and q4.cycles == 2
              and (Path(tmp) / "marker22q2").exists()
              and (Path(tmp) / "marker22q3").exists(),
              f"q4={q4.returncode}/{q4.cycles} out={q4.stdout[-200:]}")

        # ---- P0-22r: EXPECTED mirror IDENTITY (rev-15; ChatGPT re-pin-13 P1
        # + Claude re-pin-13 blocking). st_dev INEQUALITY is not identity: a
        # substituted filesystem that differs from the state root passes the
        # rev-14 gate. The runtime must compare the sentinel's recorded token
        # against the expected identity kept OUTSIDE the mirror, and must
        # never silently re-provision. Substitution here is a genuine
        # third filesystem (independently asserted st_dev).
        import shutil as _sh22r
        state22s = Path(tmp) / "state22s"
        real22s = MIRRORROOT / "mirror22s"       # the provisioned volume (/dev/shm)
        subst22s = Path("/tmp") / "m0subst22s"   # 3rd fs: /tmp (asserted below)
        tok22s = "A1" * 32
        tok22s_env = {"M0_MIRROR_IDENTITY": tok22s}
        argv22s = ["touch", str(Path(tmp) / "marker22s")]
        write_plan(clone, [argv22s])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22s", "argv": argv22s}])
        real22s.mkdir(parents=True, exist_ok=True)
        runner_mod.mirror_token_write(real22s / runner_mod.MIRROR_SENTINEL_NAME,
                                      tok22s)
        s1 = run_broker(tmp, home, "--once", "--state-dir", str(state22s),
                        "--halt-mirror-dir", str(real22s), extra_env=tok22s_env)
        # lost volume + substitution: provisioned dir removed; a fresh EMPTY
        # dir on a DIFFERENT fs answers at a different path.
        _sh22r.rmtree(real22s, ignore_errors=True)
        subst22s.mkdir(parents=True, exist_ok=True)
        subst22s.chmod(0o777)
        _sub_dev = subst22s.stat().st_dev
        _mir_dev = MIRRORROOT.stat().st_dev
        s2 = run_broker(tmp, home, "--once", "--state-dir", str(state22s),
                        "--halt-mirror-dir", str(subst22s), extra_env=tok22s_env)
        s2v = run_broker(tmp, home, "--verify", "--state-dir", str(state22s),
                         "--halt-mirror-dir", str(subst22s), extra_env=tok22s_env)
        runner_mod.mirror_token_write(subst22s / runner_mod.MIRROR_SENTINEL_NAME,
                                      "B2" * 32)   # foreign sentinel
        s3 = run_broker(tmp, home, "--once", "--state-dir", str(state22s),
                        "--halt-mirror-dir", str(subst22s), extra_env=tok22s_env)
        _sh22r.rmtree(subst22s, ignore_errors=True)
        real22s.mkdir(parents=True, exist_ok=True)
        runner_mod.mirror_token_write(real22s / runner_mod.MIRROR_SENTINEL_NAME,
                                      tok22s)
        s4 = run_broker(tmp, home, "--once", "--state-dir", str(state22s),
                        "--halt-mirror-dir", str(real22s), extra_env=tok22s_env)
        _root_dev = int(os.popen(f"stat -c %d '{state22s}'").read().strip())
        _sh22r.rmtree(subst22s, ignore_errors=True)
        check("P0-22r rev-15 expected identity: token-matched mirror dispatches "
              "(s1); the provisioned volume replaced by an EMPTY dir on a "
              "different fs (st_dev asserted != state root) halts rc 4 with NO "
              "re-provisioning on it (s2), --verify fails on the same state "
              "(s2v); a substituted fs with a FOREIGN-token sentinel halts rc 4 "
              "(s3); restoring the provisioned mirror lets a fresh pass "
              "complete rc 0 with the executed request idempotently never "
              "re-run (s4)",
              _sub_dev != _root_dev and _sub_dev != _mir_dev
              and s1.returncode == 0 and s1.cycles == 1
              and s2.returncode == 4 and s2.cycles == 0
              and "MIRROR-NOT-INDEPENDENT" in s2.stdout
              and not (subst22s / runner_mod.MIRROR_SENTINEL_NAME).exists()
              and s2v.returncode != 0 and "identity" in s2v.stdout
              and s3.returncode == 4 and s3.cycles == 0
              and "does NOT" in s3.stdout
              and s4.returncode == 0 and s4.cycles == 0
              and (Path(tmp) / "marker22s").exists(),
              f"sub_dev={_sub_dev} s1={s1.returncode}/{s1.cycles} "
              f"s2={s2.returncode}/{s2.cycles} s2v={s2v.returncode} "
              f"s3={s3.returncode}/{s3.cycles} s4={s4.returncode}/{s4.cycles} "
              f"out2={s2.stdout[-160:]} out2v={s2v.stdout[-160:]}")

        # ---- P0-22u: PRODUCTION-MODE preservation (rev-16; ChatGPT re-pin-14 --
        # blocking P1 + P2, Claude blocking). No dev opt-in and NO identity
        # anywhere (default identity file absent - asserted) must halt
        # fail-closed on a direct --once/--verify: the first-contact bootstrap
        # write is reachable ONLY behind the explicit hidden dev flag, so no
        # sentinel is created, nothing fetches, nothing dispatches. And an
        # invalid-UTF-8 sentinel is a NAMED rc-4 halt, never an uncaught
        # UnicodeDecodeError crash (Restart=on-failure would loop the unit).
        # rev-17 (ChatGPT re-pin-15 P2, claim-hygiene): ALL SIX legs are
        # flagless production-mode subprocesses (no_dev=True). u1-u3 carry NO
        # identity at all (M0_MIRROR_IDENTITY stripped); u4-u6 carry the
        # expected identity via the honored env fallback and exercise the
        # token-compare / decode paths.
        assert not Path(runner_mod.IDENTITY_FILE_DEFAULT).exists(), (
            "P0-22u needs the default identity file ABSENT (paper/container "
            "environment) - refusing to run against a provisioned host")
        # HOME must stay the fixture home (make_env's .m0-broker.json points
        # at the clone) — run_broker does env.update(extra_env), so a dict
        # copy of os.environ would clobber it.
        _no_tok_env = {k: v for k, v in os.environ.items()
                         if k not in ("M0_MIRROR_IDENTITY", "HOME")}
        prod22u = Path(tmp) / "state22u"
        t22u_a = MIRRORROOT / "p22u-a"      # substituted, EMPTY third fs
        t22u_b = MIRRORROOT / "p22u-b"      # substituted, FOREIGN sentinel
        t22u_a.mkdir(parents=True, exist_ok=True)
        t22u_b.mkdir(parents=True, exist_ok=True)
        runner_mod.mirror_token_write(t22u_b / runner_mod.MIRROR_SENTINEL_NAME,
                                      "B2" * 32)   # foreign sentinel

        u1 = run_broker(tmp, home, "--once", "--state-dir", str(prod22u),
                        "--halt-mirror-dir", str(t22u_a), no_dev=True,
                        extra_env=_no_tok_env)
        check("P0-22u rev-16 production-mode: flagless --once with NO identity "
              "anywhere halts rc 4 MIRROR-IDENTITY-UNPROVISIONED with zero "
              "dispatch and NO sentinel created (the rev-15 legacy fallback "
              "is closed; the bootstrap write is dev-opt-in only)",
              u1.returncode == 4 and "MIRROR-IDENTITY-UNPROVISIONED" in u1.stdout
              and u1.cycles == 0
              and not (t22u_a / runner_mod.MIRROR_SENTINEL_NAME).exists(),
              f"u1={u1.returncode}/{u1.cycles} out={u1.stdout[-200:]}")

        u2 = run_broker(tmp, home, "--once", "--state-dir", str(prod22u),
                        "--halt-mirror-dir", str(t22u_b), no_dev=True,
                        extra_env=_no_tok_env)
        check("P0-22u rev-16 production-mode: flagless --once against a "
              "substituted fs carrying a FOREIGN sentinel with no identity "
              "halts rc 4, zero dispatch (rev-15 fell through to legacy "
              "dispatch here)",
              u2.returncode == 4 and "MIRROR-IDENTITY-UNPROVISIONED" in u2.stdout
              and u2.cycles == 0,
              f"u2={u2.returncode}/{u2.cycles} out={u2.stdout[-200:]}")

        u3 = run_broker(tmp, home, "--verify", "--state-dir", str(prod22u),
                        "--halt-mirror-dir", str(t22u_a), no_dev=True,
                        extra_env=_no_tok_env)
        check("P0-22u rev-16 production-mode: flagless --verify with no "
              "identity FAILS with a named identity reason (VERIFY FAIL "
              "line, no more silent skip)",
              u3.returncode != 0 and "VERIFY FAIL" in u3.stdout
              and "identity" in u3.stdout.lower(),
              f"u3={u3.returncode} out={u3.stdout[-200:]}")

        u4 = run_broker(tmp, home, "--once", "--state-dir", str(prod22u),
                        "--halt-mirror-dir", str(t22u_b), no_dev=True,
                        extra_env={"M0_MIRROR_IDENTITY": "A1" * 32})
        check("P0-22u rev-16 control: the SAME foreign sentinel WITH an "
              "expected identity still halts rc 4 on the rev-15 token "
              "mismatch (identity compare, not the identity-required branch)",
              u4.returncode == 4 and u4.cycles == 0
              and "MIRROR-NOT-INDEPENDENT" in u4.stdout
              and "does NOT" in u4.stdout,
              f"u4={u4.returncode}/{u4.cycles} out={u4.stdout[-200:]}")

        (t22u_b / runner_mod.MIRROR_SENTINEL_NAME).write_bytes(
            b"\xff\xfe not valid utf-8")
        u5 = run_broker(tmp, home, "--once", "--state-dir", str(prod22u),
                        "--halt-mirror-dir", str(t22u_b), no_dev=True,
                        extra_env={"M0_MIRROR_IDENTITY": "A1" * 32})
        check("P0-22u rev-16 malformed sentinel: invalid UTF-8 raises no "
              "UnicodeDecodeError crash - named rc-4 halt (uncaught it "
              "would enter the Restart=on-failure loop)",
              u5.returncode == 4 and u5.cycles == 0
              and "MIRROR-NOT-INDEPENDENT" in u5.stdout
              and "Traceback" not in u5.stderr,
              f"u5={u5.returncode}/{u5.cycles} err={u5.stderr[-200:]}")

        u6 = run_broker(tmp, home, "--verify", "--state-dir", str(prod22u),
                        "--halt-mirror-dir", str(t22u_b), no_dev=True,
                        extra_env={"M0_MIRROR_IDENTITY": "A1" * 32})
        check("P0-22u rev-16 malformed sentinel + --verify: fails cleanly "
              "(VERIFY FAIL names the identity problem), no crash",
              u6.returncode != 0 and "VERIFY FAIL" in u6.stdout
              and "identity" in u6.stdout.lower()
              and "Traceback" not in u6.stderr,
              f"u6={u6.returncode} out={u6.stdout[-200:]} "
              f"err={u6.stderr[-120:]}")

        import shutil as _sh22u
        _sh22u.rmtree(t22u_a, ignore_errors=True)
        _sh22u.rmtree(t22u_b, ignore_errors=True)

        # ---- P0-22v: IDENTITY-FILE LOADING with a CLEAN ENVIRONMENT (rev-17;
        # SCOPE (rev-18, ChatGPT re-pin-16 P1): v1/v2 route the fixture
        # through the harness's DEFAULT dev opt-in +
        # M0_RUNNER_DEV_IDENTITY_FILE = the DEVELOPMENT path-selection
        # branch. Flagless PRODUCTION fixed-path positive evidence is the
        # P0-22x block below.
        # ChatGPT re-pin-15 P1-2 required tests). P0-22u proves the production
        # fixed path REFUSES without an identity; these legs prove the loader
        # actually READS the provisioned identity file (dispatch happens with
        # M0_MIRROR_IDENTITY stripped — identity came from the FILE), that a
        # file with no token halts fail-closed, and that the path override is
        # honored ONLY with the explicit hidden dev opt-in — a flagless
        # production invocation IGNORES a caller-supplied identity file and the
        # dev env var entirely. The alternate-path leg uses the hidden dev
        # override (non-root CI cannot provision /etc/m0-broker.env itself;
        # same read/parse/compare code, only the path differs — disclosed).
        state22v = Path(tmp) / "state22v"
        mirror22v = MIRRORROOT / "mirror22v"
        tok22v = "C3" * 32
        mirror22v.mkdir(parents=True, exist_ok=True)
        runner_mod.mirror_token_write(mirror22v / runner_mod.MIRROR_SENTINEL_NAME,
                                      tok22v)
        fp22v = Path(tmp) / "envfile22v"
        fp22v.write_text(f"M0_MIRROR_IDENTITY={tok22v}\n", encoding="utf-8")
        fp22v_x = Path(tmp) / "envfile22v-foreign"
        fp22v_x.write_text(f"M0_MIRROR_IDENTITY={'D9' * 32}\n", encoding="utf-8")
        argv22v = ["touch", str(Path(tmp) / "marker22v")]
        write_plan(clone, [argv22v])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22v", "argv": argv22v}])
        _clean_filen_env = {k: v for k, v in os.environ.items()
                            if k not in ("M0_MIRROR_IDENTITY", "HOME")}
        _env_fileonly = dict(_clean_filen_env,
                             M0_RUNNER_DEV_IDENTITY_FILE=str(fp22v))
        v1 = run_broker(tmp, home, "--once", "--state-dir", str(state22v),
                        "--halt-mirror-dir", str(mirror22v),
                        extra_env=_env_fileonly)
        check("P0-22v rev-17 positive identity-FILE --once: clean env (no "
              "M0_MIRROR_IDENTITY) + provisioned identity FILE => dispatch "
              "rc 0 (identity came from the file read, not the environment)",
              v1.returncode == 0 and v1.cycles == 1
              and (Path(tmp) / "marker22v").exists(),
              f"v1={v1.returncode}/{v1.cycles} out={v1.stdout[-200:]}")
        v2 = run_broker(tmp, home, "--verify", "--state-dir", str(state22v),
                        "--halt-mirror-dir", str(mirror22v),
                        extra_env=_env_fileonly)
        check("P0-22v rev-17 positive identity-FILE --verify: clean env + "
              "token-matched file+sentinel => VERIFY passes (rc 0, no "
              "VERIFY FAIL line)",
              v2.returncode == 0 and "VERIFY FAIL" not in v2.stdout,
              f"v2={v2.returncode} out={v2.stdout[-200:]}")
        fp22v_empty = Path(tmp) / "envfile22v-empty"
        fp22v_empty.write_text("OTHER=1\n", encoding="utf-8")
        v3 = run_broker(tmp, home, "--once", "--state-dir", str(state22v),
                        "--halt-mirror-dir", str(mirror22v),
                        extra_env=dict(_clean_filen_env,
                                       M0_RUNNER_DEV_IDENTITY_FILE=str(fp22v_empty)))
        check("P0-22v rev-17 unprovable file: identity file EXISTS but "
              "records no token => rc 4 MIRROR-IDENTITY-UNPROVABLE, zero "
              "dispatch (fail-closed, never falls through)",
              v3.returncode == 4 and v3.cycles == 0
              and "MIRROR-IDENTITY-UNPROVABLE" in v3.stdout,
              f"v3={v3.returncode}/{v3.cycles} out={v3.stdout[-200:]}")
        v4 = run_broker(tmp, home, "--once", "--state-dir", str(state22v),
                        "--halt-mirror-dir", str(mirror22v), no_dev=True,
                        extra_env=dict(_clean_filen_env,
                                       M0_RUNNER_DEV_IDENTITY_FILE=str(fp22v_x)))
        check("P0-22v rev-17 override NOT production-selectable: flagless "
              "invocation with a caller-supplied identity file + dev env var "
              "and NO production identity => halts rc 4 UNPROVISIONED; the "
              "foreign file is never consulted (rev-16 read it via the public "
              "--identity-file seam)",
              v4.returncode == 4 and v4.cycles == 0
              and "MIRROR-IDENTITY-UNPROV" in v4.stdout,
              f"v4={v4.returncode}/{v4.cycles} out={v4.stdout[-200:]}")
        v5 = run_broker(tmp, home, "--dev-identity-file", str(fp22v_x),
                        "--once", "--state-dir", str(state22v),
                        "--halt-mirror-dir", str(mirror22v), no_dev=True,
                        extra_env=dict(_clean_filen_env,
                                       M0_MIRROR_IDENTITY=tok22v))
        check("P0-22v rev-17 flagless IGNORES --dev-identity-file: with the "
              "dev opt-in ABSENT the foreign file is inert (an obeyed "
              "override would halt rc 4 on the token mismatch); identity "
              "resolves from the honored env fallback and the pass completes "
              "rc 0 (r22v already executed -> zero new dispatches)",
              v5.returncode == 0 and v5.cycles == 0
              and "does NOT" not in v5.stdout,
              f"v5={v5.returncode}/{v5.cycles} out={v5.stdout[-200:]}")
        _sh22u.rmtree(mirror22v, ignore_errors=True)

        # ---- P0-22w: setup.sh permission-normalization ACTUALLY RUNS (rev-17;
        # ChatGPT re-pin-15 P1-1 required regression). The rev-16 setup script
        # applied chown/chmod ONLY in the create branch, so a rev-15-era
        # install (root 0600, group-unreadable) kept the old mode and the
        # broker could not read the identity file — ExecStartPre --verify
        # would fail the upgrade. The rev-17 script normalizes the mode
        # UNCONDITIONALLY after create-or-preserve. This leg EXTRACTS the real
        # block from scripts/m0-broker-setup.sh and EXECUTES it against a
        # rev-15-style file (non-root: BROKER is set to the current user so
        # chown to self:self is legal; the mode assertions are the point).
        _setup_txt = (ROOT / "scripts" / "m0-broker-setup.sh").read_text()
        # plain string search (no regex): block = create-or-preserve branch
        # through the ABORT guard, exactly as committed.
        _st22w = _setup_txt.index('if [[ ! -s "$ENV_FILE" ]]; then')
        _en22w = _setup_txt.index('exit 1; }', _st22w) + len('exit 1; }')
        _body22w = _setup_txt[_st22w:_en22w]
        check("P0-22w rev-17 setup identity block extractable for execution "
              "test (chown + chmod present in the extracted block)",
              'chown' in _body22w and 'chmod 0640' in _body22w,
              f"block={_body22w[:120]}")
        # POSITIONAL structural proof: the chmod AND chown must appear AFTER
        # the create/else branch closes (\nfi\n), not inside it — i.e. they
        # run on the existing-file path too.
        _fi22w = _body22w.rindex("\nfi\n")
        _tail22w = _body22w[_fi22w:]
        _runs22w = _tail22w.count("chmod 0640")
        _chown22w = _tail22w.count('chown root:"$BROKER" "$ENV_FILE"')
        ef22w = Path(tmp) / "envfile22w"
        ef22w.write_text("M0_MIRROR_IDENTITY=" + "E5" * 32 + "\n",
                         encoding="utf-8")
        ef22w.chmod(0o600)   # the rev-15-era install state
        # NON-ROOT CI cannot chown root: — that ONE token is swapped to a
        # legal self:self (owner-group chown by the owner succeeds and the
        # command still RUNS); chmod/mode regression + create-or-preserve
        # logic execute unmodified, verbatim from the real script.
        script22w = Path(tmp) / "setup-identity-block.sh"
        script22w.write_text(
            "#!/usr/bin/env bash\nset -euo pipefail\n"
            f"BROKER=$(id -un)\nENV_FILE='{ef22w}'\n"
            + _body22w.replace('chown root:"$BROKER"', "chown \"$BROKER\""),
              encoding="utf-8")
        w1 = subprocess.run(["bash", str(script22w)], capture_output=True,
                            text=True, timeout=60)
        _mode_after = (ef22w.stat().st_mode & 0o777)
        w2 = subprocess.run(["bash", str(script22w)], capture_output=True,
                            text=True, timeout=60)   # idempotent re-run
        check("P0-22w rev-17 existing rev-15-style identity file (0600) is "
              "NORMALIZED by running the extracted real setup block: exit 0, "
              "token preserved, mode 0640 after BOTH runs (unconditional "
              f"chmod x{_runs22w} + chown x{_chown22w} in the block, not "
              "create-branch-only), still never world-readable",
              _runs22w >= 1 and _chown22w >= 1
              and w1.returncode == 0 and w2.returncode == 0
              and _mode_after == 0o640
              and ("M0_MIRROR_IDENTITY=" + "E5" * 32) in ef22w.read_text()
              and "existing token kept" in w1.stdout
              and "ABORT" not in w1.stdout,
              f"w1={w1.returncode} w2={w2.returncode} "
              f"mode=0o{_mode_after:o} out={w1.stdout[-200:]} err={w1.stderr[-160:]}")



        # ---- P0-22x: FLAGLESS PRODUCTION fixed-path identity read,
        # IN-PROCESS (rev-18; ChatGPT re-pin-16 P1 required repair) ------
        # ChatGPT re-pin-16 P1 (verified correct): P0-22v's POSITIVE legs
        # v1/v2 go through run_broker WITHOUT no_dev, so the harness injects
        # --dev-allow-unprovisioned-identity and the fixture is routed by
        # M0_RUNNER_DEV_IDENTITY_FILE = the DEVELOPMENT path-selection branch
        # (runner mirror_identity_load, rev-17 block). They prove the loader
        # reads a provisioned FILE, not that a FLAGLESS production --once/
        # --verify reads the fixed production source. This block closes that
        # evidence gap: real main() driven in-process, NO dev flag anywhere,
        # NO M0_RUNNER_DEV_IDENTITY_FILE, NO M0_MIRROR_IDENTITY. DISCLOSED
        # SUBSTITUTIONS: (1) unprivileged CI cannot create /etc/m0-broker.env,
        # so the module constant IDENTITY_FILE_DEFAULT is patched to a tmp
        # fixture — the PATH VALUE is substituted, the read/parse/compare
        # code path is production's (same discipline as P0-22w's chown
        # substitution); (2) root:broker ownership of the REAL /etc file
        # remains unverifiable in non-root CI — disclosed, not faked.
        import contextlib as _ctx22x, io as _io22x
        assert not Path("/etc/m0-broker.env").exists(), (
            "P0-22x needs the REAL production identity path ABSENT "
            "(paper/container environment) — refusing to run against a "
            "provisioned host")
        latch0x = runner_mod.ACCOUNTING_LATCH
        mirror22x = MIRRORROOT / "mirror22x"
        tok22x = "A7" * 32
        state22x = Path(tmp) / "state22x"
        state22x2 = Path(tmp) / "state22x2"
        fp22x = Path(tmp) / "envfile22x"
        fp22x.write_text(f"M0_MIRROR_IDENTITY={tok22x}\n", encoding="utf-8")
        runner_mod.mirror_token_write(
            mirror22x / runner_mod.MIRROR_SENTINEL_NAME, tok22x)
        argv22x = ["touch", str(Path(tmp) / "marker22x")]
        argv22x2 = ["touch", str(Path(tmp) / "marker22x2")]
        write_plan(clone, [argv22x])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22x", "argv": argv22x}])

        def main22x(*flags):
            """In-process main() with CLEAN production env: no dev flag on
            argv, no M0_MIRROR_IDENTITY in the environment (restored after).
            Returns (exit-code-or-None, captured stdout)."""
            buf = _io22x.StringIO()
            code = "MAIN-RETURNED-NOT-NONE"   # --verify returns normally
            old_argv = sys.argv
            with mock.patch.dict(os.environ), \
                 mock.patch.object(runner_mod, "IDENTITY_FILE_DEFAULT",
                                   str(fp22x)):
                os.environ.pop("M0_MIRROR_IDENTITY", None)
                try:
                    sys.argv = ["m0-broker-runner.py", *flags]
                    with _ctx22x.redirect_stdout(buf), \
                         _ctx22x.redirect_stderr(buf):
                        try:
                            _ret22x = runner_mod.main()
                        except SystemExit as e:
                            code = e.code
                        else:
                            code = _ret22x
                finally:
                    sys.argv = old_argv
            return code, buf.getvalue()

        _common22x = ["--repo", str(clone), "--branch", "m0-evidence",
                      "--allowed-signers", str(Path(tmp) / "allowed_signers"),
                      "--owner-principal", PRINCIPAL]
        x1_code, x1_out = main22x("--once", *_common22x,
                                  "--state-dir", str(state22x),
                                  "--halt-mirror-dir", str(mirror22x))
        check("P0-22x rev-18 flagless production --once: identity read from "
              "the FIXED production source (IDENTITY_FILE_DEFAULT, patched "
              "path VALUE only), no dev flag, no env token => rc 0, "
              "EXECUTED r22x, marker present",
              x1_code == 0 and "EXECUTED r22x" in x1_out
              and (Path(tmp) / "marker22x").exists()
              and "DEV-MODE" not in x1_out
              and "M0_RUNNER_DEV_IDENTITY_FILE" not in x1_out,
              f"code={x1_code} out={x1_out[-300:]}")
        x2_code, x2_out = main22x("--verify", *_common22x,
                                  "--state-dir", str(state22x),
                                  "--halt-mirror-dir", str(mirror22x))
        check("P0-22x rev-18 flagless production --verify: same fixed-path "
              "identity + matching sentinel => VERIFY OK (no VERIFY FAIL "
              "line; --verify exits 1 on problems, returns otherwise)",
              x2_code is None and "VERIFY OK" in x2_out
              and "VERIFY FAIL" not in x2_out,
              f"code={x2_code} out={x2_out[-300:]}")
        # discriminator: the read is REAL. Foreign sentinel under an intact
        # fixed-path identity => production path halts on the MISMATCH,
        # which an ignored/inert file read could not produce.
        runner_mod.mirror_token_write(
            mirror22x / runner_mod.MIRROR_SENTINEL_NAME, "5C" * 32)
        write_plan(clone, [argv22x2])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r22x2", "argv": argv22x2}])
        x3_code, x3_out = main22x("--once", *_common22x,
                                  "--state-dir", str(state22x2),
                                  "--halt-mirror-dir", str(mirror22x))
        check("P0-22x rev-18 mismatch discriminator: flagless --once with "
              "fixed-path identity + FOREIGN sentinel halts rc 4 "
              "MIRROR-NOT-INDEPENDENT (does NOT match), dispatches NOTHING "
              "(proves the file token was actually compared, not ignored)",
              x3_code == runner_mod.EXIT_ACCOUNTING_HALT
              and "MIRROR-NOT-INDEPENDENT" in x3_out
              and "does NOT" in x3_out and "EXECUTED" not in x3_out
              and not (Path(tmp) / "marker22x2").exists(),
              f"code={x3_code} out={x3_out[-300:]}")
        runner_mod.ACCOUNTING_LATCH = latch0x   # fresh-process semantics
        _sh22u.rmtree(mirror22x, ignore_errors=True)


        # ---- P0-17e2c: EXACT usage-file isolation (ChatGPT re-pin-9 nb 1) --
        # The prompt promised, and rev-10 did not deliver: (1) the timeout
        # command's EXACT canonical_sha256([argv, [], 1]) usage file equals 1;
        # (2) strip every OTHER counter and every OTHER spawn-succeeded record,
        # so the fresh-id refusal can only come from THAT file plus THAT
        # command's record — isolation proven, not inferred from 'any file >= 1'.
        use17c = state / "usage" / f"{runner_mod.canonical_sha256([argv17e, [], 1])}.json"
        cnt17c = json.loads(use17c.read_text())["count"] if use17c.exists() else None
        kept_records = []
        for f in (state / "records").glob("*.json"):
            try:
                recx = json.loads(f.read_text())
            except (json.JSONDecodeError, UnicodeDecodeError, OSError):
                kept_records.append(f); continue
            if recx.get("id") != "r17e" and recx.get("spawn_succeeded") is True:
                f.unlink()
        removed_usage = 0
        for f in (state / "usage").glob("*.json"):
            if f != use17c:
                f.unlink(); removed_usage += 1
        write_plan(clone, [argv17e])
        sign_plan_authority(tmp, key)
        enqueue(clone, [{"id": "r17e3", "argv": argv17e}])
        rp17c = run_broker(tmp, home, "--state-dir", str(state))
        recs17c = all_records(clone)
        r17e3 = next((x for x in recs17c if x.get("id") == "r17e3"), None)
        check("P0-17e2c EXACT isolation leg: timeout use file == 1 "
              "canonically, and with every OTHER usage file + every OTHER "
              "spawn-succeeded record removed, a fresh-id re-request is still "
              "BUDGET-EXHAUSTED — refusal proven to come from THAT evidence "
              "alone (ChatGPT re-pin-9 nb 1)",
              cnt17c == 1 and removed_usage >= 1
              and r17e3 is not None
              and "BUDGET-EXHAUSTED" in r17e3.get("reason", "")
              and "status" not in r17e3,   # rev-12 (Claude re-pin-10): a refusal
              # record carries NO status key — the old
              # 'refused' in (get("status") or "refused") was vacuous.
              f"cnt={cnt17c} removed_usage={removed_usage} "
              f"r17e3={str(r17e3)[:200]} "
              f"state={(state / 'state' / 'r17e3.json').read_text() if (state / 'state' / 'r17e3.json').exists() else None}")

    scenario_export_wave(check)
    shutil.rmtree(MIRRORROOT, ignore_errors=True)
    print("FAILS:", FAILS or "none", "| SKIPS:", SKIPS or "none")
    # rev-10: skips count against a clean run — council evidence requires every
    # scenario EXECUTED (ChatGPT re-pin-8 P1: SKIP must not masquerade as PASS).
    sys.exit(1 if (FAILS or SKIPS) else 0)


if __name__ == "__main__":
    main()
