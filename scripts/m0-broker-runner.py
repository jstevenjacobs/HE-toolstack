#!/usr/bin/env python3
"""m0-broker-runner.py — M0 interview protocol §3.3/§3.4 plan-gated broker (rev-7).

Runs as the m0broker account (systemd). Fails CLOSED everywhere: an unverifiable plan
authorizes nothing; unchecked git failures stop the loop rather than continue on stale
state; nothing is ever "processed" until its evidence is durably stored AND pushed.

rev-7 repairs (ChatGPT re-pin-5 REJECT at 3f3b04a + Claude re-pin-5 required change):
- ID-COLLISION BEFORE LIFECYCLE: the request-id/hash comparison now runs before
  every lifecycle branch INCLUDING 'started' — a conflicting line can no longer
  masquerade as the original's UNPROVEN outcome; both hashes always preserved
  (ChatGPT blocker 1).
- KNOWN OUTCOMES NEVER DEGRADE: on restart, a 'started' request first consults its
  durable record — spawn_succeeded=False recovers as definite spawn failure, a
  completion record recovers as executed; UNPROVEN only when genuinely uncertain
  (ChatGPT blocker 2).
- BUDGET FAILS CLOSED: corrupt/unparseable durable usage state refuses with
  BUDGET-STATE-CORRUPT instead of silently reading as zero uses (ChatGPT blocker 3).
- UNVERIFIABLE PLAN IS NEVER TERMINAL: absent, unsigned, signature-failed, or
  structurally broken plan => all requests stay PENDING (Claude re-pin-5 required
  change — closes the out-of-order plan/sig commit window and the push-attacker
  blacklist vector).
- Per-command use budget key (argv+artifacts+max_runs, not whole-plan digest), so a
  re-sign that only adds commands cannot reset consumed budgets (Claude).
- Spawn exception scope broadened OSError -> Exception (NUL byte / empty argv can no
  longer crash the pass after 'started'); malformed argv rejected at plan
  verification (Claude).
- Directory-entry durability: durable_write fsyncs the full untracked ancestor
  chain to the filesystem root (ChatGPT P1).

rev-6 repairs (ChatGPT re-pin-4 REJECT at 8509096 + Claude re-pin-4 conditions):
- REAL fsync durability: durable_write() fsyncs the temp file AND the parent
  directory after rename, so state/record/refusal transitions survive a host
  crash/power loss, not just a process restart (ChatGPT repair 1).
- Request-ID collision detection: a reused id whose line hash differs from the
  stored disposition gets an explicit ID-COLLISION refusal preserving BOTH
  hashes; identical-hash replays stay silent-as-duplicate by design
  (ChatGPT repair 3).
- Pinned artifacts verified BEFORE spawn: plan entries pin {path, sha256} for
  every script they execute; the signature digest now covers argv + artifact
  hashes + max_runs, and a mismatch/missing refuses without executing
  (Claude condition 1 + open question: branch-pushers can no longer swap the
  scripts under a valid signature).
- Signed use budget: max_runs per command, counted durably by
  plan_digest+argv_digest — a fresh request id cannot re-burn a used command
  (Claude condition 2).
- Unverifiable-plan rule (§3.3): plan FILE ABSENT -> requests stay PENDING (a
  later signature can authorize them); plan PRESENT but invalid signature ->
  refuse on record (Claude condition 3).
- Spawn failures (OSError, e.g. missing binary) are DEFINITE failure records,
  never left as uncertain 'started' (Claude condition 4).

rev-5 repairs (ChatGPT re-pin-3 REJECT at 1ce2b3c — the five P0s):
- DURABLE REQUEST STATE: every request carries a lifecycle file under
  <state_dir>/state (started BEFORE exec, executed after, published after a
  confirmed push). The in-memory processed-set is gone; a systemd restart cannot
  replay an executed operation.
- UNPROVEN semantics: a request whose state reads "started" at recovery time is
  first reconciled against its durable record (rev-7) — definite outcomes never
  degrade to UNPROVEN. A GENUINELY uncertain 'started' (no usable record) gets an
  UNPROVEN refusal and NEVER auto-reruns; a second attempt requires a separate,
  explicit owner recovery decision.
- Evidence durability: record/refusal files are authored in broker-owned
  <state_dir> FIRST and copied into the evidence worktree at publish time, so
  `git reset --hard` or a failed push can never destroy unpublished evidence.
- No silent drops: every queue line gets a broker-committed disposition —
  valid+authorized executes; valid+unauthorized refuses; malformed JSON and
  missing/invalid request IDs produce invalid-request refusal records.
- Real --once mode (default: exactly one fetch/process/publish cycle, then exit;
  exit 3 if publication is pending; exit 4 on an accounting halt —
  systemd RestartPreventExitStatus=4, no auto-restart). --daemon loops. Rev-4's prompt claimed
  --once existed; it did not — correction on record, ChatGPT re-pin-3 §3.
- Owner principal is read from broker config, matching §3.3 (rev-4 doc said the
  plan declared it; the protocol text is corrected to match this code).

Not installed or run until protocol ACCEPT and owner-run provisioning (m0-broker-setup.sh).
"""
from __future__ import annotations
import argparse, datetime as dt, hashlib, json, os, subprocess, sys, tarfile, time
from pathlib import Path

PLAN_PATH = "workflows/m0-plans/open.json"
PLAN_SIG_PATH = "workflows/m0-plans/open.json.sig"  # ssh-keygen -Y sign writes <file>.sig
QUEUE_PATH = "workflows/m0-evidence/requests.jsonl"
RECORD_DIR = "workflows/m0-evidence/records"
REFUSAL_DIR = "workflows/m0-evidence/refusals"
PUSH_FAIL_LIMIT = 5
STATE_DEFAULT = "/opt/m0-broker/state"
# rev-10 (ChatGPT re-pin-8 blocking P0, across-pass gap): a durable marker
# written whenever post-spawn accounting fails. While it exists NO pass may
# dispatch any execution — the restart/daemon retry cannot walk past the halt.
ACCOUNTING_HALT_PATH = "accounting-halt.json"
# rev-14 (ChatGPT re-pin-12 P1): durable sentinel inside the halt mirror; the
# run_pass gate stats it every pass — missing-and-unwritable or same-st_dev-as-
# state-root (lost mount) refuses dispatch with the accounting halt.
MIRROR_SENTINEL_NAME = ".m0-mirror-independent"


IDENTITY_FILE_DEFAULT = "/etc/m0-broker.env"


def mirror_identity_load(a=None):
    """Rev-16 (ChatGPT re-pin-14 blocking P1 + Claude blocking): the EXPECTED
    mirror identity is a random token that setup provisions into
    /etc/m0-broker.env (mode 0640 root:$BROKER — the SAME file the systemd
    unit loads via EnvironmentFile=). The runner loads it from that FIXED
    ON-DISK PATH itself, so a direct invocation cannot drop the identity by
    running with a clean environment — rev-15's env-var-only load meant a
    hand-run '--once' fell into the legacy no-token branch (the mount-
    substitution bypass). Returns (token, error): error is a named string
    when the file EXISTS but its identity is unprovable (unreadable or
    records no token) — callers halt fail-closed. token == "" with error
    None = identity not provisioned (file absent; explicit env token still
    honored as a recorded identity)."""
    # rev-17 (ChatGPT re-pin-15 P1-2): production ALWAYS uses the fixed
    # configured path. The alternate-path override exists ONLY behind the
    # explicit hidden dev/test opt-in (--dev-allow-unprovisioned-identity,
    # never in the unit and never in production invocation); without it a
    # caller-selected identity file is not a production-selectable source.
    path = Path(IDENTITY_FILE_DEFAULT)
    if a is not None and getattr(a, "dev_allow_unprovisioned_identity", False):
        path = Path(getattr(a, "dev_identity_file", "")
                    or os.environ.get("M0_RUNNER_DEV_IDENTITY_FILE", "")
                    or IDENTITY_FILE_DEFAULT)
    try:
        _exists = path.is_file()
    except OSError as exc:
        return "", f"identity file {path} probe failed ({exc})"
    if _exists:
        try:
            raw = path.read_text()
        except (OSError, UnicodeDecodeError) as exc:
            return "", f"identity file {path} unreadable ({exc})"
        tok = ""
        for line in raw.splitlines():
            if line.startswith("M0_MIRROR_IDENTITY="):
                tok = line.split("=", 1)[1].strip()
                break
        if not tok:
            return "", (f"identity file {path} exists but records no "
                        "M0_MIRROR_IDENTITY token")
        return tok, None
    env_tok = os.environ.get("M0_MIRROR_IDENTITY", "").strip()
    if env_tok:
        return env_tok, None
    return "", None


def mirror_token_write(path: Path, token: str) -> None:
    """Write the identity sentinel (owner-only, 0600). The sentinel must be a
    plain file; os.replace keeps provisioning atomic."""
    import tempfile
    fd, tmp = tempfile.mkstemp(dir=str(path.parent))
    try:
        os.write(fd, f"HE-toolstack M0 halt-mirror independence sentinel "
                     f"(rev-15). Identity token: {token}\n".encode())
        os.fsync(fd)
    finally:
        os.close(fd)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def mirror_token_read(path: Path) -> str:
    return path.read_text().split("Identity token: ")[-1].strip()
EXIT_OK = 0
EXIT_PENDING = 3     # ordinary publication-pending: retry is safe
EXIT_ACCOUNTING_HALT = 4   # rev-12: supervisor must NOT auto-restart (systemd
                           # RestartPreventExitStatus=4); recovery is an owner act
# rev-11 (Claude re-pin-9 blocking; ChatGPT re-pin-9 P0 corollary): in-process
# latch. The durable marker is the cross-RESTART latch; this is the cross-PASS
# latch for the lifetime of THIS process, set whenever the durable marker could
# NOT be persisted. While True, run_pass refuses before any dispatch and main
# exits the daemon immediately — there is no in-process retry after an
# unprovable accounting failure.
ACCOUNTING_LATCH = False

def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()

def log(msg: str) -> None:
    print(f"[m0-broker {now()}] {msg}", flush=True)

def git_checked(repo: str, *args: str) -> str:
    r = subprocess.run(("git", "-C", repo, *args), capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed rc={r.returncode}: {r.stderr.strip()[:400]}")
    return r.stdout.strip()

def canonical_sha256(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def _sync_dir_chain(directory: Path) -> None:
    """rev-7 (ChatGPT re-pin-5 P1): syncing a directory persists its CONTENTS, not
    the directory's own ENTRY in its parent. When durable_write first creates a
    nested layout (state/, records/, refusals/ under a fresh M0 root), each new
    directory's entry must be synced through its parent chain. rev-8 honesty
    (Claude re-pin-6 non-blocking): the chain is CAPPED at 16 ancestor levels —
    fsync reaches the filesystem root for every path shallower than that cap,
    which covers any realistic broker layout, but the claim is 'up to 16 levels',
    not 'always to the root'. Every ancestor IS synced (not only untracked ones)."""
    chain = []
    cur = directory
    while len(chain) < 16:
        chain.append(cur)
        parent = cur.parent
        if parent == cur:
            break
        cur = parent
    for d in reversed(chain):  # deepest first, ancestors last
        try:
            fd = os.open(str(d), os.O_DIRECTORY)
        except OSError:
            return  # vanished mid-sync; nothing safe left to sync
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

# rev-26 TEST-ONLY fault-injection hook (owner ruling Q2 2026-12-05: force a
# manifest-write failure AFTER tar publication by INJECTING A FAULT into the
# manifest write path, "not by changing permissions... matches the existing
# instrumented-exception pattern. Disclose it as instrumented"). Absent the env
# var the hook is inert — production behavior is unchanged from rev-25.
_TEST_FAULT_AFTER_TAR_ENV = "M0_TEST_FAULT_AFTER_TAR"


def _inject_after_tar() -> None:
    label = os.environ.get(_TEST_FAULT_AFTER_TAR_ENV, "")
    if label:
        raise RuntimeError(f"injected fault at manifest publication "
                           f"('{label}') — instrumented, rev-26")


def durable_write(path: Path, obj) -> None:
    """Crash-consistent write (rev-6 ChatGPT re-pin-4 repair 1; rev-7 hardening):
    write a temp file, fsync it, atomically replace the destination, then fsync
    the parent directory AND its ancestors so both the rename and the
    entries of newly-created nested directories survive abrupt power loss.
    Atomic replacement alone only survives process restart. The dir sync is
    capped at 16 ancestor levels (see _sync_dir_chain docstring for the exact
    rev-8 wording)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, indent=2))
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    _sync_dir_chain(path.parent)

class Ledger:
    """Durable per-request state + evidence, OUTSIDE the git worktree (a
    `reset --hard` between passes must never destroy execution history)."""
    def __init__(self, root: str, halt_mirror_dir: str = ""):
        self.root = Path(root)
        # rev-11: optional independent durable mirror dir for the accounting
        # halt marker (ChatGPT re-pin-9 P0); "" = disabled (mirror = state root).
        self.halt_mirror_dir = halt_mirror_dir
    def state(self, rid: str) -> Path:
        return self.root / "state" / f"{rid}.json"
    def record(self, rid: str) -> Path:
        return self.root / "records" / f"{rid}.json"
    def refusal(self, rid: str) -> Path:
        return self.root / "refusals" / f"{rid}.json"
    def load(self, rid: str) -> dict | None:
        p = self.state(rid)
        if not p.exists():
            return None
        try:
            body = json.loads(p.read_text())
        except (json.JSONDecodeError, OSError, UnicodeDecodeError) as e:
            # rev-10 (ChatGPT+Claude re-pin-8 blocking): bad BYTES in a state
            # file raise UnicodeDecodeError from read_text() — not OSError, not
            # JSONDecodeError. Same corruption class, same sentinel fold, or one
            # bad byte crashes the whole pass.
            # rev-8 (Claude re-pin-6 non-blocking 1): pending() tolerates corrupt
            # state files; load() must not crash the whole pass on one. NEVER
            # return None here (that means 'never seen' -> would RE-EXECUTE).
            # A corrupt state file returns an 'unreadable-corrupt' sentinel that
            # run_pass HOLDS (no disposition, no execution) and logs loudly.
            # rev-9 (ChatGPT re-pin-7 P1): OSError (exists but unreadable) is the
            # SAME corruption class as malformed JSON — sentinel, never a crash.
            log(f"LEDGER-STATE-CORRUPT {rid}: {e} — held, never re-executed")
            return {"id": rid, "status": "unreadable-corrupt", "note": str(e)}
        if not isinstance(body, dict):
            log(f"LEDGER-STATE-CORRUPT {rid}: state is {type(body).__name__}, not an "
                "object — held, never re-executed")
            return {"id": rid, "status": "unreadable-corrupt",
                    "note": f"state is {type(body).__name__}, not an object"}
        return body
    def save(self, rid: str, status: str, note: str = "", req_hash: str = "") -> None:
        durable_write(self.state(rid), {
            "id": rid, "status": status, "updated": now(), "note": note,
            "request_line_sha256": req_hash})
    def pending(self) -> list[str]:
        """LEDGER KEYS with a local disposition not yet confirmed pushed. The key
        is the state-file stem (rev-6: collision dispositions live under their own
        key so they can never overwrite the original request's files)."""
        out = []
        d = self.root / "state"
        if d.is_dir():
            for f in d.glob("*.json"):
                try:
                    st = json.loads(f.read_text())
                except (json.JSONDecodeError, OSError, UnicodeDecodeError):
                    # rev-10 (re-pin-8 blocking): bad-byte state file is the
                    # same corruption class here — fold, never crash the pass.
                    # rev-9 (ChatGPT re-pin-7 P1): unreadable = corrupt, skip here;
                    # the AUTHORITATIVE read is load(), which holds such a request.
                    continue
                if not isinstance(st, dict):
                    # rev-9 (ChatGPT re-pin-7 P1): valid JSON that is not an object
                    # (e.g. []) used to raise AttributeError right here and kill the
                    # publication phase. Skip; load() holds the request.
                    log(f"PENDING-SKIP {f.stem}: state is "
                        f"{type(st).__name__}, not an object (held via load)")
                    continue
                if st.get("status") in ("executed", "dispositioned"):
                    out.append(f.stem)
        return out

def verify_plan(repo: str, allowed_signers: Path, principal: str) -> dict:
    """Return {status, commands:{digest: {argv, artifacts, max_runs}}, wave,
    plan_digest, signed_by}. The rev-7 §3.3 rule (Claude re-pin-5 required change
    extends the rev-6 absent-plan rule):
      'unverifiable' — plan absent, unsigned, signature-failed, or structurally
                  broken: requests stay PENDING (no disposition; a later valid
                  owner signature supersedes; unverifiable is NEVER terminal, so
                  a push-capable attacker or an out-of-order plan/sig pair can no
                  longer permanently blacklist ids);
      'valid'   — owner-signed and internally consistent: authorizes.
    Only a VALID plan may ever lead to execution; a VALID plan that does not
    contain the request's digest is a genuine verified denial -> refuse."""
    plan_file, sig_file = Path(repo) / PLAN_PATH, Path(repo) / PLAN_SIG_PATH
    status = {"status": "unverifiable", "commands": {}, "wave": None,
              "plan_digest": None, "signed_by": None}
    if not plan_file.exists():
        # True absence (not yet published) => unverifiable, NOT verified-absent.
        status["why"] = "plan file absent — requests remain pending"
        return status
    if not (sig_file.exists() and allowed_signers.exists()):
        # rev-7 (Claude re-pin-5 REQUIRED change): plan present but unsigned is
        # authorization UNVERIFIABLE, not a permanent denial — requests stay
        # PENDING. Terminal refusals here let anyone with branch push rights plant
        # an unsigned plan to blacklist arbitrary ids, and a plan-commit landing
        # before its signature-commit would blacklist the ids in between. A later
        # valid signature supersedes. (Security EVENT still gets logged loudly.)
        log("PLAN-EVENT: plan present but signature/signer file missing — "
            "requests remain pending (rev-7: unverifiable is never terminal)")
        status["why"] = ("plan present but signature/signer file missing — "
                         "requests remain pending until a valid owner signature "
                         "supersedes")
        return status
    v = subprocess.run(
        ("ssh-keygen", "-Y", "verify", "-f", str(allowed_signers), "-I", principal,
         "-n", "file", "-s", str(sig_file)),
        stdin=open(plan_file, "rb"), capture_output=True, text=True)
    if v.returncode != 0:
        # Same rule for a signature that FAILS: pending, never terminal (§3.3 rev-7;
        # an attacker-pushed bad plan can no longer permanently refuse queued ids).
        log(f"PLAN-EVENT: plan signature FAILED owner verification — {v.stderr.strip()[:200]}")
        status["why"] = ("plan signature FAILED owner verification — requests remain "
                         "pending; a later valid owner signature supersedes")
        return status
    try:
        raw_plan = json.loads(plan_file.read_text())
    except (json.JSONDecodeError, OSError, ValueError) as e:
        # rev-7: structurally unreadable body => unverifiable (pending), same rule.
        # rev-8 (ChatGPT re-pin-6): an unreadable file (OSError) is the SAME class.
        # rev-9 (Claude re-pin-7 non-blocking 1): a signed plan with INVALID UTF-8
        # raises UnicodeDecodeError (a ValueError) from read_text() itself — must
        # land pending, not crash every pass.
        status["why"] = f"plan JSON invalid/unreadable ({e}) — requests remain pending"
        return status
    # rev-8 (ChatGPT re-pin-6 P1): the decoded body must be an OBJECT with a list
    # of command objects BEFORE any .get/.index walk. A syntactically valid JSON
    # list/scalar used to escape the unverifiable path via an uncaught
    # AttributeError/TypeError — a crash instead of the promised PENDING.
    if not isinstance(raw_plan, dict):
        status["why"] = (f"plan JSON is {type(raw_plan).__name__}, not an object — "
                         "requests remain pending")
        return status
    raw_commands = raw_plan.get("commands")
    if not isinstance(raw_commands, list) or any(
            not isinstance(c, dict) for c in raw_commands):
        status["why"] = ("plan commands must be a list of objects — requests remain "
                         "pending")
        return status
    plan = raw_plan
    commands = {}
    payloads = []
    for c in plan.get("commands", []):
        argv = c.get("argv")
        artifacts = c.get("artifacts", [])
        if not isinstance(artifacts, list) or any(
                not isinstance(a, dict) or not isinstance(a.get("path"), str)
                or not isinstance(a.get("sha256"), str) for a in artifacts):
            status["why"] = "plan artifacts malformed (need {path, sha256}) — requests remain pending"
            return status
        max_runs = c.get("max_runs", 1)  # rev-6 use budget (Claude re-pin-4 cond. 2)
        if not isinstance(max_runs, int) or isinstance(max_runs, bool) or max_runs < 1:
            status["why"] = "plan max_runs must be a positive integer — requests remain pending"
            return status
        if isinstance(argv, list) and argv and all(
                isinstance(x, str) and "\x00" not in x for x in argv):
            commands[canonical_sha256(argv)] = {"argv": argv, "artifacts": artifacts,
                                                "max_runs": max_runs}
            # plan_digest covers argv AND pinned artifact hashes AND the budget:
            # the owner signature therefore protects the scripts themselves, not
            # just the command line (Claude re-pin-4 condition 1 + open question).
            payloads.append(canonical_sha256({"argv": argv, "artifacts": artifacts,
                                              "max_runs": max_runs}))
        else:
            # rev-7 (Claude re-pin-5): an EMPTY argv or a NUL byte inside argv is a
            # PLAN error, not a runtime spawn crash — rejected here so the broker can
            # never write 'started' and then die on ValueError/IndexError, which
            # would strand the request as UNPROVEN on restart.
            status["why"] = ("plan entry argv malformed (empty, non-string, or NUL "
                             "byte) — requests remain pending")
            return status
    if canonical_sha256(sorted(payloads)) != plan.get("plan_digest", ""):
        status["why"] = ("plan_digest does not match command set "
                         "(argv/artifacts/max_runs) — requests remain pending")
        return status
    return {"status": "valid", "commands": commands, "wave": plan.get("wave"),
            "plan_digest": plan.get("plan_digest"), "signed_by": principal}

def digest_artifacts(base: Path, artifacts: list) -> dict:
    """Pre-spawn verification (rev-6, Claude re-pin-4 condition 1): every artifact
    a plan command depends on is hashed and compared to the owner-signed hash.
    Returns {path: observed_sha256}; any mismatch/missing means refuse, don't run.
    Whoever can push to the evidence branch can otherwise swap the very scripts
    the broker executes — the signature only protects them if their hashes are
    pinned in the signed plan and verified before spawn."""
    out = {}
    for a in artifacts:
        p = base / a["path"]
        try:
            # rev-9 (Claude re-pin-7 non-blocking 2): read_bytes() on a directory
            # or unreadable path raises (IsADirectory/PermissionError) — that is
            # an artifact MISMATCH, refuse-with-evidence, never a pass crash.
            observed = (hashlib.sha256(p.read_bytes()).hexdigest()
                        if p.exists() else "MISSING")
        except (OSError, ValueError) as e:
            observed = f"UNREADABLE ({type(e).__name__})"
        out[a["path"]] = {"observed": observed, "pinned": a["sha256"],
                          "match": observed == a["sha256"]}
    return out

def usage_count(L: Ledger, use_key: str):
    """Executions recorded for one signed command authorization. rev-7 keying
    (Claude re-pin-5): USE key = canonical_sha256(argv + artifacts + max_runs) —
    NOT the whole-plan digest. A deliberate re-sign that only ADDS a new command
    must not reset the use budget of commands that already consumed theirs.
    rev-7 fail-closed (ChatGPT re-pin-5 blocker 3): returns int on OK, or a
    'CORRUPT:<detail>' string when the durable usage file exists but cannot be
    parsed/holds a non-int count — the CALLER must refuse, never treat corrupt
    budget state as zero uses."""
    p = L.root / "usage" / f"{use_key}.json"
    if not p.exists():
        return 0  # genuinely never initialized
    # rev-8 (ChatGPT re-pin-6 3A): unreadable file, non-object JSON (e.g. [],
    # "unexpected"), or a body without a valid int count are ALL corruption. The
    # rev-7 catches (JSONDecodeError/ValueError) missed the AttributeError an
    # object-less body raises — must land in CORRUPT, never a crash, never zero.
    try:
        body = json.loads(p.read_text())
        if not isinstance(body, dict):
            raise ValueError(f"usage file is {type(body).__name__}, not an object")
        n = body.get("count")
        if not isinstance(n, int) or isinstance(n, bool) or n < 0:
            raise ValueError(f"count not a non-negative int: {n!r}")
        return n
    except (json.JSONDecodeError, ValueError, OSError) as e:
        return f"CORRUPT:{e}"

def write_accounting_halt(L: Ledger, rid: str, why: str, use_key=None,
                          argv=None) -> None:
    """rev-10 (ChatGPT re-pin-8 blocking P0): durable, pass-independent halt.
    Written at every post-spawn accounting-failure site; its mere existence
    makes every subsequent pass dispatch NOTHING (top of run_pass) until the
    OWNER repairs the ledger and removes it.
    rev-11 (Claude re-pin-9 blocking + ChatGPT re-pin-9 P0): the marker write is
    NOT best-effort. If it fails (the same full/broken disk that broke the
    counter AND the record write will break it too), ACCOUNTING_LATCH is set:
    the process refuses every later dispatch (top of run_pass) and the daemon
    exits immediately — no sleep-and-retry. The marker records use_key,
    request_id and argv so the owner can account for what RAN before clearing;
    the failure log carries the same fields for the same reason."""
    global ACCOUNTING_LATCH
    body = {"halted_at": now(), "request_id": rid, "reason": why,
            "use_key": use_key, "argv": argv,
            "recovery": "owner: repair the failing ledger file, confirm the "
                        "child outcome (what RAN: use_key/argv here), remove "
                        "accounting-halt.json (§3.3 rev-11)"}
    try:
        durable_write(Path(L.root) / ACCOUNTING_HALT_PATH, body)
        mirror = getattr(L, "halt_mirror_dir", "")
        if mirror and Path(mirror) != Path(L.root):
            # rev-13 (ChatGPT re-pin-11 P1 durability): a mirror-write failure
            # after a PRIMARY success is NO LONGER silently best-effort. It is
            # an explicitly RECORDED recovery condition: the primary marker is
            # re-written with "mirror_write_failed": true (+ the error) and the
            # log line stays loud. This matters because the residual sequence
            # is single-point: primary durable -> mirror write fails -> exit 4
            # -> LATER state-root loss -> a fresh process has no marker
            # anywhere. §3.3 (rev-13) narrows the residual to name that exact
            # sequence; the owner's recovery packet must show the recorded flag
            # (or the ACCOUNTING-HALT-MIRROR-FAILED log line) before clearing.
            try:
                durable_write(Path(mirror) / ACCOUNTING_HALT_PATH, body)
            except OSError as me:
                try:
                    annotated = dict(body)
                    annotated["mirror_write_failed"] = True
                    annotated["mirror_write_error"] = f"{type(me).__name__}: {me}"
                    durable_write(Path(L.root) / ACCOUNTING_HALT_PATH, annotated)
                except OSError as ae:
                    log(f"ACCOUNTING-HALT-MIRROR-FLAG-FAILED ({type(ae).__name__}: "
                        f"{ae}) — primary marker EXISTS but is UNANNOTATED and the "
                        "mirror failed: an owner recovery after later state-root "
                        "loss cannot see the mirror failure; treat any marker-less "
                        "restart of this root as unprotected")
                log(f"ACCOUNTING-HALT-MIRROR-FAILED ({type(me).__name__}: {me}) "
                    "— primary marker is durable and RECORDS the mirror failure "
                    "(mirror_write_failed=true); owner recovery must account for "
                    "the later-state-root-loss residual (§3.3 rev-13)")
    except OSError as e:
        ACCOUNTING_LATCH = True
        # rev-11: even when the PRIMARY write fails, attempt the mirror — if it
        # lands, a fresh process sees a durable stop at the mirror path too.
        # The latch stays set regardless (conservative).
        mirror = getattr(L, "halt_mirror_dir", "")
        if mirror and Path(mirror) != Path(L.root):
            try:
                durable_write(Path(mirror) / ACCOUNTING_HALT_PATH, body)
            except OSError:
                pass
        log(f"ACCOUNTING-HALT-MARKER-FAILED ({type(e).__name__}: {e}) — "
            f"in-process latch SET (this process dispatches nothing further; "
            "daemon exits immediately, no retry). A restart cannot be proven "
            "blocked: no durable record of the run exists. OWNER: before "
            "restarting the broker, check the side effects of the logged "
            f"command (request_id={rid} use_key={use_key} argv={argv}) — it "
            "may have executed with no durable record")


def bump_usage(L: Ledger, use_key: str) -> int:
    p = L.root / "usage" / f"{use_key}.json"
    cur = usage_count(L, use_key)
    if isinstance(cur, str):  # corrupt budget file: caller should have refused
        raise RuntimeError(f"BUDGET-STATE-CORRUPT at bump: {cur}")
    n = cur + 1
    durable_write(p, {"use_key": use_key, "count": n, "updated": now()})
    return n

def record_history_count(L: Ledger, argv, artifacts, max_runs):
    """Executions of THIS command visible in durable completion records (rev-7).
    Two purposes: (a) the use-budget counter file lives in broker state and would
    reset if state is wiped — records are the audit history, so the budget reads
    max(counter, history) (Claude re-pin-5: budgets must not reset on re-sign /
    state loss); (b) records with spawn_succeeded=False (never spawned) do NOT
    count against the budget — a failed spawn consumed no execution.
    rev-8 (ChatGPT re-pin-6 3B): rev-7 silently SKIPPED unparseable/non-object
    record files — a corrupt audit history then quietly lowered the count and
    could re-grant a spent budget. Now any record file that cannot be parsed, or
    parses to a non-object, returns a 'CORRUPT:<detail>' string and the caller
    MUST refuse (fail closed); owner recovery = restore/remove the corrupt file."""
    d = L.root / "records"
    if not d.exists():
        return 0
    n = 0
    for f in sorted(d.glob("*.json")):
        try:
            rec = json.loads(f.read_text())
        except (json.JSONDecodeError, OSError, UnicodeDecodeError) as e:
            # rev-10 (re-pin-8 blocking): bad bytes = CORRUPT, same fold; the
            # caller refuses (HOLD) — a corrupt audit history can never grant.
            return f"CORRUPT:{f.name}: {e}"
        if not isinstance(rec, dict):
            return f"CORRUPT:{f.name}: record is {type(rec).__name__}, not an object"
        if rec.get("spawn_succeeded") is False:
            continue
        if (rec.get("argv") == argv and rec.get("max_runs") == max_runs
                and rec.get("artifact_contract") == artifacts):
            n += 1
    return n

def load_config() -> dict:
    """Broker config written at provisioning; systemd needs no CLI flags."""
    cfg = Path.home() / ".m0-broker.json"
    if cfg.exists():
        try:
            return json.loads(cfg.read_text())
        except json.JSONDecodeError:
            return {}
    return {}

def refuse(L: Ledger, rid: str, reason: str, req_hash: str = "",
           extra: dict | None = None, key: str | None = None) -> None:
    """Durably author a refusal record + mark the request dispositioned. Refusals
    have no side effects, so this is safe to record before any push. `key` (rev-6)
    lets a secondary refusal (e.g. an ID-collision against an already-disposed id)
    live under its own ledger key WITHOUT overwriting the original disposition."""
    body = {"id": rid, "refused_at": now(), "request_line_sha256": req_hash,
            "reason": reason}
    if extra:
        body.update(extra)
    k = key or rid
    if key:
        body["ledger_key"] = key
    durable_write(L.refusal(k), body)
    L.save(k, "dispositioned", note=reason, req_hash=req_hash)
    log(f"REFUSED {k}: {reason}")

def run_pass(a, allowed_signers: Path, L: Ledger) -> int:
    """One fetch/process/publish cycle. Returns 0 ok, 2 fetch/reset failure,
    3 publication still pending (caller retries or exits), 4 accounting halt
    (rev-12: fail-closed stop — supervisor must NOT auto-restart)."""
    # rev-13 config gate, AMENDED BY OWNER RULING 2026-12-31 (protocol
    # rev-27) — see the gate below: an UNSET mirror is now a legal degraded
    # mode on single-device hosts (marker-only durable halt, loud per-pass
    # note, dispatch proceeds); a mirror EQUAL to the state root still HALTS
    # every pass BEFORE any fetch/gpg/marker/spawn work; a CONFIGURED mirror
    # keeps the FULL rev-13..rev-17 machinery (identity token, provisioning
    # check, per-pass sentinel st_dev gate) unchanged, and --verify plus
    # RequiresMountsFor stay wired into the service unit for that case.
    # (history: the pre-rev-27 gate halted every pass on an unset mirror —
    # unsatisfiable on JSJ-OFFICE, whose only storage is one NVMe RAID-1
    # pair presenting as a single filesystem.)
    _mir_cfg = getattr(L, "halt_mirror_dir", "")
    # OWNER RULING 2026-12-31 (protocol rev-27): the independent halt mirror
    # is OPTIONAL. Semantics:
    #   * UNSET  — legal degraded mode: the state-root accounting-halt marker
    #     is the sole durable stop; every pass logs MIRROR-OPTIONAL-
    #     UNCONFIGURED. Residual (owner-accepted): a state-filesystem failure
    #     can erase ledger AND halt marker together.
    #   * SET    — every rev-13..rev-17 requirement below applies UNCHANGED.
    #   * SET == state root — still fail-closed (MIRROR-CONFIG-INVALID): an
    #     independent mirror is optional; a fake one is not.
    if not _mir_cfg:
        log("MIRROR-OPTIONAL-UNCONFIGURED: no independent halt mirror — the "
            "state-root marker is the ONLY durable halt stop (owner ruling "
            "2026-12-31, single-device host); degraded durability; pass "
            "proceeds")
    elif Path(_mir_cfg) == Path(L.root):
        log("MIRROR-CONFIG-INVALID: halt mirror configured equal to the state "
            "root — that is not a mirror; refusing dispatch fail-closed "
            "(the rev-13 config gate stands for any CONFIGURED mirror)")
        return EXIT_ACCOUNTING_HALT
    if _mir_cfg:
        # rev-14 (ChatGPT re-pin-12 new P1, Claude NB1): independence is a PER-PASS
        # invariant, not a setup-time condition. The mirror volume can unmount AFTER
        # startup, re-exposing an empty underlying directory on the state filesystem;
        # a config-only check (path set, != root) dispatches into that hole, and a
        # direct --once bypasses systemd ExecStartPre entirely. Enforcement: a
        # durable sentinel written into the mirror at provisioning. The gate STATS
        # the sentinel AFTER first-contact provisioning (provision-then-compare, so a
        # same-fs first pass cannot slip through): st_dev equal to the state root =>
        # the path resolves on the STATE filesystem (provisioned into an exposed
        # mountpoint OR lost mount) => halt. A provisioning write that FAILS
        # (unmounted root-fs mountpoint, EACCES non-root — P0-22n pattern) => halt
        # fail-closed. --verify's st_dev
        # comparison still runs at service start (ExecStartPre); this gate makes
        # independence survive everything AFTER start, direct --once included.
        _mir = Path(_mir_cfg)
        _sent = _mir / MIRROR_SENTINEL_NAME
        try:
            # a first pass legitimately creates the state root (durable_write
            # creates parents); do the same, then compare against the real dir.
            Path(L.root).mkdir(parents=True, exist_ok=True)
            _root_dev = int(Path(L.root).stat().st_dev)
        except OSError as exc:
            # state root cannot be created/unreadable: independence cannot be
            # proven against it, so the per-pass invariant cannot hold — halt
            # fail-closed (rc 4 contract, never a traceback / rc 1).
            log(f"MIRROR-NOT-INDEPENDENT: state root stat failed ({exc}) — "
                "independence unprovable; refusing dispatch with the accounting "
                "halt (rev-14 per-pass invariant)")
            return EXIT_ACCOUNTING_HALT
        _tok, _id_err = mirror_identity_load(a)
        if _id_err:
            # rev-16 (Claude): the identity file exists but its token is
            # unreadable/absent from it — identity unprovable, halt fail-closed.
            log(f"MIRROR-IDENTITY-UNPROVABLE: {_id_err} — refusing dispatch with "
                "the accounting halt (rev-16)")
            return EXIT_ACCOUNTING_HALT
        if not _tok and not getattr(a, "dev_allow_unprovisioned_identity", False):
            # rev-16 (ChatGPT re-pin-14 blocking P1): NO recorded identity — not
            # in the fixed identity file, not in the environment. This halts
            # BEFORE the sentinel branches: with no expected token, neither an
            # absent sentinel nor a foreign existing sentinel can be trusted, and
            # rev-15 fell through to legacy dispatch on BOTH cases. Production
            # selection of the bootstrap is impossible; only the hidden dev flag
            # below can reach it, and selecting it is logged LOUD.
            log("MIRROR-IDENTITY-UNPROVISIONED: no expected mirror identity "
                "recorded (identity file absent, no M0_MIRROR_IDENTITY) and no "
                "--dev-allow-unprovisioned-identity flag — the runtime refuses to "
                "trust or bootstrap a mirror identity it cannot check; halting "
                "fail-closed (rev-16; remedy: run setup phase 1, which writes the "
                "identity file and the sentinel explicitly)")
            return EXIT_ACCOUNTING_HALT
        _sent_stat = None
        try:
            _sent_stat = _sent.stat()
        except FileNotFoundError:
            pass  # absent: handled by the token/legacy branches below
        except OSError as exc:
            # Rev-15 (Claude re-pin-13 non-blocking 1): stat failed on a path that
            # exists but is unreadable — an EXISTING sentinel error, never a silent
            # re-provision.
            log(f"MIRROR-NOT-INDEPENDENT: existing sentinel stat failed "
                f"({exc}) — refusing to overwrite or trust it; halting "
                "fail-closed (rev-15)")
            return EXIT_ACCOUNTING_HALT
        if _sent_stat is not None:
            if int(_sent_stat.st_dev) == _root_dev:
                log("MIRROR-NOT-INDEPENDENT: halt mirror sentinel resolves on the "
                    "SAME filesystem as the state root (lost mount re-exposed the "
                    "underlying directory?) — refusing dispatch with the accounting "
                    "halt (per-pass invariant)")
                return EXIT_ACCOUNTING_HALT
            if _tok:
                # Rev-15 (ChatGPT re-pin-13 P1): the fs differs from the root —
                # NOW prove it is the EXPECTED mirror: the sentinel must carry the
                # token recorded in the broker config. Mount substitution (a
                # different fs at the path, with or without its own sentinel)
                # cannot produce a matching token.
                try:
                    _st_tok = mirror_token_read(_sent)
                except (OSError, UnicodeDecodeError) as exc:
                    # rev-16 (ChatGPT re-pin-14 P2 + Claude): a sentinel with
                    # invalid UTF-8 raises UnicodeDecodeError, which is NOT an
                    # OSError — left uncaught it would crash the daemon into the
                    # Restart=on-failure loop instead of the named rc-4 halt.
                    # Malformed bytes = unprovable identity = fail-closed halt.
                    log(f"MIRROR-NOT-INDEPENDENT: sentinel unreadable ({exc}) — "
                        "expected identity unprovable; halting fail-closed "
                        "(rev-15/16)")
                    return EXIT_ACCOUNTING_HALT
                if _st_tok != _tok:
                    log("MIRROR-NOT-INDEPENDENT: sentinel identity token does NOT "
                        "match the expected mirror identity recorded in the broker "
                        "config (mount substitution: the provisioned mirror volume "
                        "disappeared and a different filesystem answers at the "
                        "path) — refusing dispatch with the accounting halt "
                        "(rev-15). Remedy: restore the provisioned volume or "
                        "re-provision explicitly (setup phase 1); the runtime "
                        "never re-provisions an identity.")
                    return EXIT_ACCOUNTING_HALT
        elif _tok:
            # An expected identity IS recorded but the mirror carries no sentinel:
            # the provisioned volume is missing/unmounted or was replaced. NO
            # auto-provisioning here (rev-15: the runtime never provisions an
            # identity; only setup does, explicitly).
            log("MIRROR-NOT-INDEPENDENT: expected mirror identity is recorded in "
                "the broker config but no sentinel exists at the mirror path — "
                "provisioned mirror volume missing, unmounted, or replaced by an "
                "empty directory — refusing dispatch with the accounting halt "
                "(rev-15; re-provision explicitly via setup)")
            return EXIT_ACCOUNTING_HALT
        else:
            # rev-16 (ChatGPT re-pin-14 blocking P1 fix 3): no identity is recorded
            # ANYWHERE (identity file absent, no env token). A PRODUCTION
            # invocation must not fall into a bootstrap that trusts an unproven
            # mirror — halting here is the point of the rev-15 design. The
            # bootstrap survives only behind an explicit, hidden, deliberately-named
            # development flag (test/dev use); selecting it is logged LOUD and an
            # operator can never reach it by forgetting an env var.
            if not getattr(a, "dev_allow_unprovisioned_identity", False):
                log("MIRROR-IDENTITY-UNPROVISIONED: no expected mirror identity "
                    "recorded (identity file absent, no M0_MIRROR_IDENTITY) and no "
                    "--dev-allow-unprovisioned-identity flag — the runtime refuses "
                    "to bootstrap an identity into an unproven mirror; halting "
                    "fail-closed (rev-16; remedy: run setup phase 1, which writes "
                    "the identity file and the sentinel explicitly)")
                return EXIT_ACCOUNTING_HALT
            log("DEV-MODE: --dev-allow-unprovisioned-identity selected — first-"
                "contact bootstrap sentinel permitted. NOT valid in production "
                "(rev-16 explicit test/dev mechanism, never accidental)")
            # Legacy/test mode (no config token, first contact): the runtime may
            # provision a bootstrap sentinel, then MUST compare: the gate NEVER
            # creates the mirror directory itself (rev-15, Claude), and a
            # provisioned sentinel landing on the state fs halts.
            try:
                _mir_exists = _mir.exists()
            except OSError as exc:
                # rev-15: a stale/unmounted mount makes the probe itself raise
                # (P0-22m ESTALE pattern) — an unreadable mirror is a halt, never
                # 'absent'. Fail closed with rc 4, not a traceback.
                log(f"MIRROR-NOT-INDEPENDENT: mirror path probe failed ({exc}) — "
                    "unreadable mirror is treated as a halt (fail closed, rev-15)")
                return EXIT_ACCOUNTING_HALT
            if not _mir_exists:
                log(f"MIRROR-NOT-INDEPENDENT: mirror path {_mir} does not exist — "
                    "the per-pass gate never creates it (only setup provisions); "
                    "halting fail-closed (rev-15)")
                return EXIT_ACCOUNTING_HALT
            try:
                mirror_token_write(_sent, _tok)
                log(f"MIRROR-SENTINEL-PROVISIONED at {_sent} (first contact, "
                    "no expected identity configured)")
            except OSError as exc:
                log(f"MIRROR-NOT-INDEPENDENT: sentinel provisioning write failed ({exc}) "
                    "— mirror unavailable/unmounted; refusing dispatch with the "
                    "accounting halt")
                return EXIT_ACCOUNTING_HALT
            try:
                if int(_sent.stat().st_dev) == _root_dev:
                    log("MIRROR-NOT-INDEPENDENT: halt mirror resolves on the SAME "
                        "filesystem as the state root (freshly provisioned sentinel "
                        "shares the state root's st_dev) — refusing dispatch with "
                        "the accounting halt (rev-14 provision-then-compare)")
                    return EXIT_ACCOUNTING_HALT
            except OSError as exc:
                log(f"MIRROR-NOT-INDEPENDENT: post-provision sentinel stat failed "
                    f"({exc}) — independence unprovable; halting fail-closed")
                return EXIT_ACCOUNTING_HALT
    try:
        git_checked(a.repo, "fetch", "origin", a.branch)
        git_checked(a.repo, "reset", "--hard", f"origin/{a.branch}")
    except RuntimeError as e:
        log(f"PASS FAIL (fetch/reset): {e}")
        return 2
    # rev-10 (ChatGPT re-pin-8 blocking P0): a durable accounting halt from a
    # PREVIOUS pass blocks ALL dispatch until the owner repairs the ledger and
    # removes the marker. Without this, a systemd/daemon restart would walk
    # past the halt and let a fresh request id run despite the broken
    # accounting boundary.
    halt_marker = Path(L.root) / ACCOUNTING_HALT_PATH
    # rev-11: the mirror (if configured and not the same dir) is ALSO a stop
    # condition — an independent durable copy that survives a state-root wipe.
    # rev-12 (Claude non-blocking): Path.exists() itself can raise OSError on a
    # stale network mount; a read failure on the mirror is treated as a stop
    # (fail closed), never as "no marker".
    mirror_marker = None
    mirror_stop = False
    _mir = getattr(L, "halt_mirror_dir", "")
    if _mir and Path(_mir) != Path(L.root):
        mirror_marker = Path(_mir) / ACCOUNTING_HALT_PATH
        try:
            mirror_stop = mirror_marker.exists()
        except OSError as e:
            log(f"MIRROR-READ-FAILED: {mirror_marker} ({e}) — treating as halt "
                "(fail closed, rev-12)")
            mirror_stop = True
    # rev-13 (ChatGPT re-pin-11 P1 fail-closed consistency + Claude NB): the
    # PRIMARY marker read gets the same explicit OSError handling the mirror
    # read has — an I/O error here (stale mount, EIO) fails closed into the
    # accounting halt (exit 4, no restart) instead of crashing the pass with a
    # generic exit-1 the supervisor would restart.
    primary_stop = False
    primary_read_error = None
    try:
        primary_stop = halt_marker.exists()
    except OSError as e:
        primary_read_error = e
        log(f"PRIMARY-MARKER-READ-FAILED: {halt_marker} ({e}) — treating as halt "
            "(fail closed, rev-13)")
        primary_stop = True
    if ACCOUNTING_LATCH or primary_stop or mirror_stop:
        if primary_read_error is not None:
            # The primary read FAILED: its durable content is unknown, so it
            # cannot be annotated. The mirror is the only durable copy of this
            # stop: try to record the read-error condition there; if that write
            # fails too the halt is still enforced this pass (fail closed) and
            # the owner's recovery packet MUST carry the PRIMARY-MARKER-READ-
            # FAILED log line as the recorded condition.
            if mirror_marker is not None:
                try:
                    durable_write(mirror_marker, {
                        "accounting_halt": True,
                        "primary_marker_read_failed": True,
                        "reason": f"primary marker read error: {primary_read_error}",
                        "logged_at": now(),
                    })
                except Exception as e2:
                    log(f"ACCOUNTING-HALT-MIRROR-FAILED: could not record the "
                        f"read-error condition on the mirror ({e2}) — halt still "
                        "enforced THIS pass; owner recovery must rely on the "
                        "logged PRIMARY-MARKER-READ-FAILED line")
        _why = ("in-process latch set" if ACCOUNTING_LATCH
                else ("primary marker unreadable" if primary_read_error
                      else "durable marker present")
                + (" (+ mirror)" if mirror_stop else ""))
        log(f"ACCOUNTING-HALT: {_why}; this pass "
            "dispatches NOTHING — owner must repair the ledger, confirm the "
            "affected child outcome, and remove the marker to re-authorize "
            "(§3.3 rev-12). exit 4 (RestartPreventExitStatus — no auto-restart)")
        return EXIT_ACCOUNTING_HALT
    plan = verify_plan(a.repo, allowed_signers, a.owner_principal)
    q = Path(a.repo) / QUEUE_PATH
    # rev-7 (Claude re-pin-5): read the queue as BYTES and decode per line, so one
    # undecodable byte cannot raise UnicodeDecodeError and kill the whole pass.
    # An undecodable line gets the same invalid-request disposition as malformed
    # JSON, hashed over its raw bytes.
    raw_lines: list[bytes] = []
    if q.exists():
        raw_lines = [ln for ln in q.read_bytes().split(b"\n") if ln.strip()]

    # rev-10 (ChatGPT re-pin-8 P0): set True when post-spawn accounting fails;
    # see the halt site below (pass stops dispatching, publication withheld).
    accounting_halt = False

    for raw_b in raw_lines:
        try:
            raw = raw_b.decode("utf-8")
        except UnicodeDecodeError as e:
            req_hash = hashlib.sha256(raw_b).hexdigest()
            rid = f"invalid-{req_hash[:16]}"
            if not L.load(rid):
                refuse(L, rid, f"invalid-request: queue line not valid UTF-8 ({e}) "
                               f"— §3.4 fail closed", req_hash)
            continue
        if not raw.strip():
            continue
        req_hash = hashlib.sha256(raw.encode()).hexdigest()
        # --- every line gets a disposition: nothing disappears silently (rev-5 P0) ---
        try:
            req = json.loads(raw)
            if not isinstance(req, dict):
                raise json.JSONDecodeError("not an object", raw, 0)
        except json.JSONDecodeError as e:
            rid = f"invalid-{req_hash[:16]}"
            if not L.load(rid):
                refuse(L, rid, f"invalid-request: malformed queue line ({e})", req_hash)
            continue
        rid = req.get("id")
        if not isinstance(rid, str) or not rid or not rid.replace("-", "").replace("_", "").isalnum():
            rid = f"noid-{req_hash[:16]}"
            if not L.load(rid):
                refuse(L, rid, "invalid-request: missing or invalid request id", req_hash)
            continue
        st = L.load(rid)
        # --- rev-7 blocker 1 (ChatGPT re-pin-5): ID-COLLISION is checked BEFORE
        # every lifecycle-state branch, including 'started'. A request id must
        # always identify one exact request content; the collision evidence must
        # preserve BOTH hashes and must not be preempted by started-recovery, or a
        # conflicting line would masquerade as the original's UNPROVEN outcome.
        if st:
            prior_hash = st.get("request_line_sha256", "")
            if prior_hash and prior_hash != req_hash:
                collision_key = f"{rid}-collision-{req_hash[:16]}"
                if not L.load(collision_key):  # dedupe: dispose each collision once
                    refuse(L, rid,
                           "ID-COLLISION: request id reused with different content; the "
                           "original line and this line have different "
                           "request_line_sha256 — refusing the conflicting line, original "
                           "disposition unchanged", req_hash,
                           extra={"id_collision": True,
                                  "original_request_line_sha256": prior_hash,
                                  "conflicting_request_line_sha256": req_hash,
                                  "original_status": st.get("status")},
                           key=collision_key)
                continue  # original untouched (still 'started' if it was); its own
                          # line recovers/disposes separately when it reappears
        if st and st.get("status") == "unreadable-corrupt":
            # rev-8 (Claude re-pin-6 non-blocking 1): the state file exists but is
            # unreadable/corrupt. Its real status (possibly 'started' = executed
            # once) is unknowable, so the request is HELD — no disposition, no
            # execution — until owner recovery. A corrupt file can neither grant
            # a re-execution nor silently blacklist the id.
            log(f"HOLD {rid}: ledger state unreadable-corrupt — held for owner "
                "recovery, nothing executed")
            continue
        if st and st.get("status") == "started":
            # --- rev-7 blocker 2 (ChatGPT re-pin-5): before declaring UNPROVEN,
            # inspect the durable RECORD. A record written after a definite
            # spawn-failure (spawn_succeeded False) or after completion proves the
            # outcome even if the crash landed between record and state save — a
            # KNOWN outcome must never degrade to uncertain on restart.
            rec_path = L.record(rid)
            rec = None
            if rec_path.exists():
                try:
                    rec = json.loads(rec_path.read_text())
                except (json.JSONDecodeError, OSError, UnicodeDecodeError):
                    # rev-10 (re-pin-8 blocking): rev-8/9 caught ONLY malformed
                    # JSON here — an unreadable (OSError) or bad-byte
                    # (UnicodeDecodeError) RECORD crashed the pass mid-loop.
                    # rec=None is the SAFE read: the started state keeps its
                    # conservative UNPROVEN path (never re-executes).
                    rec = None
            if isinstance(rec, dict) and rec.get("spawn_succeeded") is False:
                L.save(rid, "executed", req_hash=req_hash,
                       note="RECOVERED: durable definite spawn-failure record proves "
                            "the process never started; not UNPROVEN")
                log(f"RECOVERED {rid}: definite spawn-failure record before UNPROVEN")
                continue
            if (isinstance(rec, dict) and rec.get("spawn_succeeded") is True
                    and "exit" in rec):
                L.save(rid, "executed", req_hash=req_hash,
                       note="RECOVERED: durable completion record written before the "
                            "crash; outcome certain, not UNPROVEN")
                log(f"RECOVERED {rid}: completion record before UNPROVEN")
                continue
            # outcome genuinely UNCERTAIN after a crash: never re-execute automatically.
            refuse(L, rid,
                   "UNPROVEN: execution was started before a broker restart and its outcome "
                   "is uncertain; re-execution requires a separate explicit owner recovery "
                   "decision (§3.3 rev-5)", req_hash,
                   extra={"unproven": True, "started_note": st.get("note", "")})
            continue
        if st and st.get("status") in ("executed", "dispositioned", "published"):
            continue  # already decided and hash-consistent; publish handles pendings
        argv = req.get("argv")
        own_digest = canonical_sha256(argv) if isinstance(argv, list) else ""
        # --- rev-7 (Claude re-pin-5 REQUIRED): an UNVERIFIABLE plan — absent,
        # unsigned, signature-failed, or structurally broken — is never terminal.
        # Every queued request simply stays pending; a later valid owner signature
        # supersedes. This closes both the out-of-order plan/sig commit window and
        # the push-capable-attacker blacklist vector.
        if plan.get("status") != "valid":
            log(f"PENDING {rid}: plan unverifiable — no disposition written")
            continue
        entry = plan["commands"].get(own_digest)
        if entry is None:
            # A VALID plan that does not contain this digest is a genuine verified
            # denial (§3.3) — refuse on record.
            refuse(L, rid, "digest not in owner-signed open plan (§3.3)", req_hash,
                   extra={
                       "runner_computed_digest": own_digest,
                       "caller_supplied_digest": req.get("command_digest")})
            continue
        # --- rev-6 pre-spawn gates (Claude re-pin-4 conditions 1+2) ---
        # 1) pinned artifact digests verified BEFORE spawn; mismatch = refuse, run nothing.
        art = digest_artifacts(Path(a.repo), entry["artifacts"])
        bad = {k: v for k, v in art.items() if not v["match"]}
        if bad:
            refuse(L, rid, "ARTIFACT-MISMATCH: a plan-referenced artifact differs from "
                           "its owner-pinned sha256 (or is missing) — refusing before "
                           "spawn; nothing executed", req_hash,
                   extra={"artifact_verification": art,
                          "runner_computed_digest": own_digest})
            continue
        # 2) signed use budget. rev-7 keying (Claude re-pin-5): per-COMMAND use key =
        # argv digest + pinned artifacts + max_runs — NOT the whole-plan digest, so a
        # re-sign that only adds commands cannot reset budgets already consumed.
        # rev-7 also takes max(counter, durable-record history): a broker-state wipe
        # cannot reset a budget whose executions are still on record.
        use_key = canonical_sha256([entry["argv"], entry["artifacts"], entry["max_runs"]])
        used = usage_count(L, use_key)
        if isinstance(used, str):
            # rev-7 blocker 3 (ChatGPT re-pin-5): the durable budget file EXISTS but is
            # corrupt/unparseable -> FAIL CLOSED. Never read corrupt state as zero uses.
            # rev-9 (Claude re-pin-7 BLOCKING): fail closed = HOLD, not terminal
            # refuse(). A refusal dispositioned the id forever, so an owner who
            # REPAIRED the budget file could never run the original id again —
            # inconsistent with "unverifiable is never terminal" (re-pin-4 cond. 3)
            # and with the corrupt-request-state hold. A HOLD writes no disposition
            # and executes nothing: after the owner repairs/removes the corrupt
            # file, the SAME id runs exactly once.
            log(f"BUDGET-STATE-CORRUPT {rid}: durable usage state for this signed "
                f"command is unreadable ({used}) — HELD, nothing executed; repair "
                f"the file and the same request id runs again (fail closed, §3.3 rev-9)")
            continue
        hist = record_history_count(L, entry["argv"], entry["artifacts"],
                                    entry["max_runs"])
        if isinstance(hist, str):
            # rev-8 (ChatGPT re-pin-6 3B): a corrupt execution-history record can
            # never silently reduce the budget. rev-9 (Claude re-pin-7): HOLD, not
            # terminal refuse — same repair-then-rerun path as corrupt usage.
            log(f"BUDGET-STATE-CORRUPT {rid}: durable execution history for this "
                f"command is unreadable ({hist}) — HELD, nothing executed; repair "
                f"the record and the same request id runs again (§3.3 rev-9)")
            continue
        used = max(used, hist)
        if used >= entry["max_runs"]:
            refuse(L, rid, f"BUDGET-EXHAUSTED: this signed command has already been "
                           f"executed {used}/{entry['max_runs']} authorized time(s) "
                           f"(budget keyed per command: argv+artifacts+max_runs, not "
                           f"request id)", req_hash,
                   extra={"runner_computed_digest": own_digest,
                          "use_key": use_key, "used": used,
                          "max_runs": entry["max_runs"]})
            continue
        # execution lifecycle: started BEFORE the subprocess (durable)
        started = now()
        durable_note = f"argv={json.dumps(entry['argv'])}"
        try:
            L.save(rid, "started", note=durable_note, req_hash=req_hash)
        except OSError as e:
            # rev-11 (Claude re-pin-9 non-blocking 3): under a full/broken disk
            # the PRE-spawn started-save can fail. Executing without a durable
            # 'started' is forbidden: a crash then leaves NO trace at all and a
            # fresh id could re-run the command. The child was never created
            # (zero side effects), so this dispatch is skipped loudly and the
            # pass continues — a crash loop on an unwritable ledger becomes a
            # visible per-request refusal line instead.
            log(f"STARTED-SAVE-FAILED {rid}: {e} — NO dispatch (child never "
                "created); ledger unwritable, request left undispatched")
            continue
        err = None
        exit_code = None   # rev-9: bound from the top so the cleanup guard below
                           # can branch on it without an UnboundLocalError window
        try:
            proc = subprocess.Popen(entry["argv"], stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, cwd=a.repo)
        except Exception as e:
            # rev-6 (Claude re-pin-4 condition 4) + rev-7 (Claude re-pin-5 residual)
            # + rev-8 (Claude re-pin-6 REQUIRED): only the CONSTRUCTION of the child
            # is a definite spawn failure. Popen failed => the process NEVER
            # STARTED — no side effect is possible — so this is a DEFINITE failure
            # record, not an uncertain 'started' awaiting UNPROVEN on restart.
            # Broadened from OSError so ValueError (NUL byte), IndexError (empty
            # argv) and any future spawn-path error cannot crash the pass after
            # 'started' was written.
            exit_code, stdout, stderr = None, "", ""
            err = f"SPAWN-FAILED ({type(e).__name__}, never executed): {e}"
            # rev-12 (Claude re-pin-10 non-blocking): the definite-failure record
            # write is now guarded too — if IT fails, that is itself an
            # accounting failure (halt marker + latch, no crash loop).
            try:
                durable_write(L.record(rid), {
                    "id": rid, "wave": plan["wave"], "plan_digest": plan.get("plan_digest"),
                    "signed_by": plan.get("signed_by"),
                    "started": started, "ended": now(),
                    "request_line_sha256": req_hash, "request_raw": raw,
                    "argv": entry["argv"], "runner_computed_digest": own_digest,
                    "caller_supplied_digest": req.get("command_digest"),
                    "max_runs": entry["max_runs"], "artifact_contract": entry["artifacts"],
                    "exit": None, "stdout": "", "stderr": "", "error": err,
                    "spawn_succeeded": False,
                    "artifact_digests": art})
                L.save(rid, "executed", note="spawn failed; definite failure recorded",
                       req_hash=req_hash)
            except OSError as e2:
                accounting_halt = True
                write_accounting_halt(L, rid, f"SPAWN-FAILED definite record "
                                    f"write failed ({type(e2).__name__}: {e2})",
                                    use_key=use_key, argv=entry["argv"])
                log(f"ACCOUNTING-HALT {rid}: SPAWN-FAILED record write failed "
                    f"({type(e2).__name__}: {e2}) — halt marker attempted, "
                    "exit 4")
                break
            log(f"SPAWN-FAILED {rid}: {e}")
            continue
        # rev-8 (Claude re-pin-6 REQUIRED — the rev-7 regression): once Popen has
        # returned, THE CHILD EXISTS. Every failure from here on is POST-SPAWN:
        # the outcome may be unknown but the process ran, so it must NEVER be
        # recorded spawn_succeeded=False "never executed", and the budget MUST be
        # consumed before anything touches output decoding. (rev-7 bug:
        # subprocess.run(text=True) decoded strictly AFTER execution; a command
        # printing non-UTF-8 raised UnicodeDecodeError inside the except-Exception
        # "never executed" branch — executed command, zero budget consumed, re-runnable.)
        # rev-9 (ChatGPT re-pin-7 BLOCKER): an exception raised INSIDE the
        # TimeoutExpired handler (proc.kill()/reap) used to escape the generic
        # except entirely — the child ran, yet control left before bump_usage and
        # the durable record, leaving 'started' + no record + an unconsumed budget
        # (fresh-id re-execution). Fix: the whole post-spawn region is wrapped so
        # NO post-spawn exception can escape; cleanup failures land in the same
        # POST-SPAWN-UNCERTAIN branch. Invariant: a successful Popen construction
        # implies bump_usage + a durable spawn_succeeded=True record follow on
        # every path. If bump_usage itself raises, the 'started' state plus the
        # finally-reaped child are caught by the restart UNPROVEN path.
        # rev-10 (ChatGPT re-pin-8): that sentence was the OVER-CLAIM ChatGPT
        # caught — 'caught by UNPROVEN' protects only the SAME id; a fresh id
        # could still run when the accounting writes themselves failed. See the
        # accounting-halt block below: the boundary is now fail-closed with a
        # durable marker, and the completion record is the surviving budget
        # proof when the counter write is what failed.
        child_ran = False
        try:
            try:
                raw_out, raw_err = proc.communicate(timeout=3600)
                exit_code = proc.returncode
            except subprocess.TimeoutExpired:
                child_ran = True   # certainly ran
                exit_code, err = None, "TIMEOUT exceeded 3600s"
                # rev-9 (ChatGPT re-pin-7 BLOCKER): err is set BEFORE cleanup, and
                # kill/reap is guarded HERE, so a raising kill()/communicate() can
                # never escape to the generic handler (which would replace the
                # TIMEOUT context) or past bump_usage below.
                try:
                    proc.kill()
                    raw_out, raw_err = proc.communicate()
                except Exception as e2:
                    raw_out, raw_err = b"", b""
                    err += f"; cleanup failed ({type(e2).__name__}): {e2}"
        except Exception as e:
            # Post-spawn uncertainty (communicate on captured pipes should not
            # raise; if it ever does): outcome UNKNOWN, child existed. Conservative
            # path: uncertain record, budget consumed, never 'never executed'.
            # rev-9 (Claude re-pin-7 non-blocking 3): kill + reap the child HERE so
            # an uncertain outcome never leaves a live orphan holding the pipes.
            # (If communicate() succeeded, this kill/reap is a harmless no-op.)
            if child_ran or exit_code is None:
                try:
                    proc.kill()
                    proc.communicate()
                except Exception:
                    pass  # nothing may escape: budget capture below is mandatory
            raw_out, raw_err = b"", b""
            exit_code, err = None, f"POST-SPAWN-UNCERTAIN ({type(e).__name__}): {e}"
        # rev-10 (ChatGPT re-pin-8 BLOCKING P0): rev-9 declared 'Popen implies
        # bump_usage + durable record on every path' but never said WHAT
        # HAPPENS when bump_usage / the record write / the state save raise:
        # control fell THROUGH with state 'started' and no record — the child
        # RAN with no durable execution evidence and possibly an unconsumed
        # budget, and the pass kept dispatching. Fix: the accounting block is
        # fail-closed as ONE unit. ANY failure => durable halt marker + state
        # stays 'started' (restart -> UNPROVEN hold for the same id), this pass
        # STOPS dispatching, publication is withheld, exit 4 (no auto-restart). A subsequent pass
        # dispatches NOTHING while the marker exists (top of run_pass), so
        # neither a daemon retry nor a systemd restart can hand a fresh request
        # id another attempt. Ordering: the bump is attempted FIRST; if it
        # fails we STILL write the completion record (below, flagged) before
        # halting — execution history is the second budget ledger
        # (record_history_count), so a fresh id is BUDGET-EXHAUSTED by the
        # record even after the owner removes the marker and repairs the
        # counter. Residual limit, stated not hidden: if BOTH the counter write
        # AND the record write fail, only owner recovery (§3.3 rev-10) can
        # re-authorize; the halt marker + exit 4 stay loud in that state.
        bump_failed = None
        try:
            bump_usage(L, use_key)  # consumed the moment the child was run
        except Exception as e:
            bump_failed = f"{type(e).__name__}: {e}"
        # Lossy decode BY DESIGN: invalid bytes can never raise and can never
        # un-count an execution. Evidence keeps U+FFFD where bytes were invalid.
        stdout = raw_out.decode("utf-8", errors="replace")
        stderr = raw_err.decode("utf-8", errors="replace")
        if bump_failed is not None:
            err = (err or "") + (f"; BUDGET-COUNTER-WRITE-FAILED ({bump_failed}) "
                                 "— execution happened, budget counter NOT "
                                 "incremented; durable record is the surviving "
                                 "budget proof")
        rec_body = {
            "id": rid, "wave": plan["wave"], "plan_digest": plan.get("plan_digest"),
            "signed_by": plan.get("signed_by"),
            "started": started, "ended": now(),
            "request_line_sha256": req_hash, "request_raw": raw,
            "argv": entry["argv"], "runner_computed_digest": own_digest,
            "caller_supplied_digest": req.get("command_digest"),
            "max_runs": entry["max_runs"], "artifact_contract": entry["artifacts"],
            "exit": exit_code, "stdout": stdout, "stderr": stderr,
            "error": err, "spawn_succeeded": True,
            "artifact_digests": art}
        try:
            durable_write(L.record(rid), rec_body)
        except OSError as e:
            accounting_halt = True
            write_accounting_halt(L, rid, f"durable completion record write "
                                f"failed ({type(e).__name__}: {e})",
                                use_key=use_key, argv=entry["argv"])
            log(f"ACCOUNTING-HALT {rid}: durable completion record write failed "
                f"({type(e).__name__}: {e}) — child RAN, budget consumed; state "
                "held 'started' (restart -> UNPROVEN), durable halt marker "
                "written (in-process latch set if that write failed), pass "
                "halted, publication withheld, exit 4; OWNER MUST "
                "repair the ledger and remove the marker")
            break
        try:
            L.save(rid, "executed", note="record written; publication pending",
                   req_hash=req_hash)
        except OSError as e:
            # record IS on disk; state save failed -> the started branch's
            # record read recovers it as executed on restart. Still halt: a
            # ledger that cannot save state is broken beyond trust this pass.
            accounting_halt = True
            write_accounting_halt(L, rid, f"state save failed "
                                f"({type(e).__name__}: {e})",
                                use_key=use_key, argv=entry["argv"])
            log(f"ACCOUNTING-HALT {rid}: state save failed ({type(e).__name__}: "
                f"{e}) — record durable, halt marker written, pass halted, "
                "exit 4")
            break
        if bump_failed is not None:
            # The counter write failed but the RECORD (the surviving budget
            # proof) and the executed-state save are durable. Halt anyway: a
            # ledger whose counter is out of sync with its audit history must
            # not keep granting under the counter until the owner repairs it.
            accounting_halt = True
            write_accounting_halt(L, rid, f"budget counter write failed "
                                f"({bump_failed}); record + state durable",
                                use_key=use_key, argv=entry["argv"])
            log(f"ACCOUNTING-HALT {rid}: budget counter write failed "
                f"({bump_failed}) — child RAN; durable record written (history "
                "preserves the budget for fresh ids), state executed; halt "
                "marker written, publication withheld, exit 4; OWNER: repair "
                "the counter or rely on record-history accounting, then remove "
                "the marker (§3.3 rev-10)")
            break
        log(f"EXECUTED {rid} exit={exit_code}")

    # ---- publish: copy durable evidence into the worktree, commit, push ----
    if accounting_halt:
        # rev-10: an accounting failure means the ledger evidence set for THIS
        # pass is incomplete; publishing partial evidence of a run that just
        # lost its accounting trail is worse than a visible pending exit.
        # rev-12: exit 4, NOT 3 — the supervisor must not auto-restart an
        # accounting halt (ChatGPT re-pin-10 P0: rc 3 + Restart=on-failure
        # defeated the in-process latch by design).
        log("PUBLISH-HELD: accounting halt this pass — evidence withheld, "
            "exit 4 (no auto-restart; owner recovery required)")
        return EXIT_ACCOUNTING_HALT
    pend = L.pending()
    if not pend:
        return 0
    copy_failed = set()
    for rid in pend:
        for src, reldir in ((L.record(rid), RECORD_DIR), (L.refusal(rid), REFUSAL_DIR)):
            if src.exists():
                dest = Path(a.repo) / reldir / f"{rid}.json"
                dest.parent.mkdir(parents=True, exist_ok=True)
                # rev-10 (P0-22e surfaced): copy BYTE-EXACT. read_text() here was
                # a UnicodeDecodeError site — an undecodable record crashed the
                # pass in the publish loop. Evidence must be copied verbatim;
                # decoding it was never part of the durability contract.
                try:
                    dest.write_bytes(src.read_bytes())
                except OSError as e:
                    # rev-11 (Claude re-pin-9 non-blocking 2): an unreadable
                    # evidence file must not CRASH the publish phase after a
                    # successful accounting pass. The record stays pending and
                    # the next pass retries the copy — loud, visible, retried,
                    # never silently dropped. rev-11 honesty note: this rid is
                    # added to copy_failed so the tail of this function does
                    # NOT mark it published (only a confirmed copy may clear
                    # pending) and the pass exits 3 = publication pending.
                    copy_failed.add(rid)
                    log(f"PUBLISH-COPY-FAILED {rid} {src}: {e} — record stays "
                        "pending, retried next pass")
    paths = [str(Path(a.repo) / d) for d in (RECORD_DIR, REFUSAL_DIR)
             if (Path(a.repo) / d).exists()]
    if not paths:
        return 3
    try:
        git_checked(a.repo, "add", *paths)
        staged = subprocess.run(("git", "-C", a.repo, "diff", "--cached", "--quiet"),
                                capture_output=True, text=True)
        if staged.returncode != 0:  # rc=1 means changes staged — the normal path
            git_checked(a.repo, "commit",
                        "-m", f"broker({a.branch}): {len(pend)} records {now()}")
        git_checked(a.repo, "push", "origin", a.branch)
    except RuntimeError as e:
        log(f"evidence publication FAILED (state kept, will retry): {e}")
        return 3
    for rid in pend:
        if rid in copy_failed:
            continue  # rev-11: no confirmed copy => never mark published
        st = L.load(rid) or {"id": rid}
        durable_write(L.state(rid), {**st, "status": "published", "updated": now()})
    if copy_failed:
        # rev-11 (Claude re-pin-9 nb 2 contract): a failed evidence copy means
        # publication is still pending for those ids — exit 3 (the daemon's
        # retry signal) even though the push itself succeeded.
        log(f"publish incomplete: {len(copy_failed)} evidence copy(ies) failed, "
            "will retry next pass")
        return 3
    log(f"published {len(pend)} dispositions (durable, confirmed push)")
    return 0


def export_wave(a) -> int:
    """rev-24 (owner ruling 2026-12-04: proposal A2 ADOPTED — the runner is
    unfrozen for the wave-export capability). Mechanically bundles the
    §3.6(d') step-5(a) wave export for the interval `checkpoint..head`: every
    `records/<id>.json` / `refusals/<id>.json` named by the commit->record
    mapping, sourced BYTE-EXACT from the broker's durable store, every OTHER
    path touched by an interval commit bundled byte-exact from the git objects
    at each commit that touched it, plus an export-index. Outputs are written
    OUTSIDE both repositories; the sidecar wave-manifest records the export's
    SHA-256, record count and span for the owner's own wave-close dispatch
    message — the authoritative digest is carried by the owner's message, never
    by a repository-resident file (§3.6(d') step 5(e) rev-24).

    FAIL-CLOSED by construction (same discipline as every rev-4..rev-23 path):
    a checkpoint that is not an ancestor of head, an EMPTY interval, a missing
    durable record, a byte divergence between durable store and branch content,
    a DELETED evidence path inside the interval, any net-diff path not covered
    by the per-commit union (merge hole), or an output path inside either store
    => loud refusal, exit 2, NO artifact written. ONE disclosed partial state
    (rev-26, owner ruling Q2): a failure on the manifest path AFTER the tar is
    published leaves the tar durable, refuses exit 2 naming tar + missing
    manifest, and never deletes the tar; recovery is a fresh --export-out dir.
    Read-only against the
    evidence clone, the branch, and the durable store. NO-CLOBBER (rev-25,
    ChatGPT/Claude re-pin-24): a pre-existing tar, manifest, or torn
    .wave-export.part for the interval refuses before any work, and
    publication is atomic via os.link (EEXIST-safe), so a published digest can
    never be silently replaced."""
    ck_req, hd_req = a.export_wave
    out = Path(a.export_out) if a.export_out else Path(os.getcwd())
    repo = Path(a.repo)

    published_tar: Path | None = None   # rev-26 (owner Q5b): set once the tar
                                        # is published; refusal text must NOT
                                        # claim "no artifact written" after it
    def halt(why: str) -> int:
        if published_tar is not None:
            log(f"EXPORT-REFUSED: {why} — the export tar IS PUBLISHED "
                f"({published_tar}); the manifest is MISSING — re-export with a "
                f"fresh --export-out directory")
        else:
            log(f"EXPORT-REFUSED: {why} — no artifact written")
        return 2

    try:
        ck = git_checked(str(repo), "rev-parse", "--verify", f"{ck_req}^{{commit}}")
        hd = git_checked(str(repo), "rev-parse", "--verify", f"{hd_req}^{{commit}}")
    except RuntimeError as e:
        return halt(f"checkpoint/head not resolvable commits in {repo}: {e}")
    anc = subprocess.run(("git", "-C", str(repo), "merge-base", "--is-ancestor",
                          ck, hd), capture_output=True, text=True)
    if anc.returncode != 0:
        return halt(f"checkpoint {ck[:12]} is NOT an ancestor of head {hd[:12]}"
                    " — mechanical interval check fails closed, no editorial gap")
    commits = git_checked(str(repo), "rev-list", "--reverse", f"{ck}..{hd}").split()
    if not commits:
        return halt("EMPTY interval (checkpoint == head): a wave close with "
                    "zero commits has nothing to export")

    # -- resolve output OUTSIDE both repositories BEFORE any read-heavy work --
    try:
        out_res = out.resolve()
    except OSError as e:
        return halt(f"output path unresolvable: {e}")
    try:
        repo_res = repo.resolve()
        state_res = Path(a.state_dir).resolve()
    except OSError as e:
        return halt(f"repo/state paths unresolvable: {e}")
    for label, root in (("evidence repo clone", repo_res), ("durable state root", state_res)):
        if out_res == root or root in out_res.parents:
            return halt(f"export output {out_res} lies INSIDE the {label} — the "
                        "export must land outside both repositories (§3.6(d') 5(a))")

    # -- rev-25 no-clobber pre-check (ChatGPT re-pin-24 blocking 1 + Claude
    #    re-pin-24 required-1): a published export digest is immutable once a
    #    dispatch cites it, so ANY pre-existing artifact for this interval —
    #    final tar, final manifest, or a torn partial from a crashed run —
    #    refuses BEFORE the heavy read work. Publication below is additionally
    #    atomic-no-clobber (os.link), closing the check-to-write race. --
    export_name = f"wave-export-{ck[:12]}-{hd[:12]}.tar.xz"
    manifest_name = f"wave-manifest-{ck[:12]}-{hd[:12]}.json"
    # rev-26 (owner ruling Q5a, Claude re-pin-25): Path.exists() RE-RAISES
    # EACCES (errno.EACCES is not in pathlib's ignore set), and this loop ran
    # OUTSIDE every try — an unreadable output dir produced exit 1 + traceback
    # instead of the promised EXPORT-REFUSED exit 2. The whole pre-check is now
    # OSError-guarded.
    try:
        for nm in (export_name, manifest_name):
            if (out_res / nm).exists():
                return halt(f"refusing to overwrite existing {nm} — an export digest, "
                            "once published, is immutable; re-export requires a fresh "
                            "--export-out directory (rev-25 no-clobber)")
        if (out_res / ".wave-export.part").exists():
            return halt("partial export (.wave-export.part) present in the output "
                        "directory — a previous export did not complete; refusing to "
                        "run over a torn state (rev-25 no-clobber)")
    except OSError as e:
        return halt(f"output directory pre-check failed: {type(e).__name__}: {e}")

    # -- per-commit touched-path union (the mechanical commit->record mapping) --
    per_commit = []          # [{sha, date, paths:[{status, path}]}]
    union: dict[str, list] = {}   # path -> [(sha, status)]
    for sha in commits:
        try:
            raw = git_checked(str(repo), "show", "--no-color", "--format=%H%x09%aI",
                              "--name-status", sha)
        except RuntimeError as e:
            return halt(f"git show failed for {sha[:12]}: {e}")
        lines = [l for l in raw.splitlines() if l.strip()]
        meta = lines[0].split("\t")
        date = meta[1] if len(meta) > 1 else ""
        touched = []
        for line in lines[1:]:
            parts = line.split("\t")
            st = parts[0]
            for pth in parts[1:]:          # renames/copies carry old+new
                touched.append({"status": st[0], "path": pth})
                union.setdefault(pth, []).append((sha, st[0]))
        per_commit.append({"sha": sha, "date": date, "paths": touched})

    # -- fail-closed merge-hole check: net diff must be covered by the union --
    try:
        nd = git_checked(str(repo), "diff", "--name-only", f"{ck}..{hd}")
    except RuntimeError as e:
        return halt(f"net diff failed: {e}")
    for pth in [p for p in nd.splitlines() if p.strip()]:
        if pth not in union:
            return halt(f"net-diff path '{pth}' is not in the per-commit union "
                        "(merge topology hole) — enumeration would be incomplete")

    L = Ledger(a.state_dir)
    store = Path(a.state_dir)
    files = []                              # export-index members
    record_count = refusal_count = 0

    def git_bytes(sha: str, pth: str) -> bytes | str:
        r = subprocess.run(("git", "-C", str(repo), "show", f"{sha}:{pth}"),
                           capture_output=True)
        if r.returncode != 0:
            return f"git show {sha[:12]}:{pth} failed: {r.stderr.decode(errors='replace')[:200]}"
        return r.stdout

    # -- evidence paths: durable store is authoritative, byte-exact vs branch --
    for pth, touches in sorted(union.items()):
        if pth.startswith(RECORD_DIR + "/"):
            kind, reldir, count_slot = "record", "records", "record_count"
            rid = Path(pth).stem
            src = L.record(rid)
            record_count += 1
        elif pth.startswith(REFUSAL_DIR + "/"):
            kind, reldir, count_slot = "refusal", "refusals", "refusal_count"
            rid = Path(pth).stem
            src = L.refusal(rid)
            refusal_count += 1
        else:
            continue
        if touches[-1][1] == "D":
            return halt(f"evidence path {pth} was DELETED inside the interval — "
                        "evidence is append-only; investigate before export")
        if not src.is_file():
            return halt(f"{kind} {pth} named by the interval mapping is MISSING "
                        f"from the durable store ({src}) — cannot export what the "
                        "ledger no longer holds")
        try:
            store_bytes = src.read_bytes()
        except OSError as e:
            return halt(f"{kind} {src} unreadable: {e}")
        head_bytes = git_bytes(hd, pth)
        if isinstance(head_bytes, str):
            return halt(head_bytes)
        if hashlib.sha256(store_bytes).hexdigest() != hashlib.sha256(head_bytes).hexdigest():
            return halt(f"BYTE DIVERGENCE for {pth}: durable store != branch "
                        "content at head — surface the discrepancy, never ship "
                        "a silently chosen copy")
        files.append({"member": f"journal/{reldir}/{Path(pth).name}",
                      "sha": touches[-1][0], "path": pth, "source": "durable-store",
                      "kind": kind, "sha256": hashlib.sha256(store_bytes).hexdigest(),
                      "bytes": len(store_bytes), "_data": store_bytes})
    # -- every other interval-touched path, byte-exact from git per commit --
    for sha in commits:
        for t in per_commit[commits.index(sha)]["paths"]:
            pth = t["path"]
            if pth.startswith(RECORD_DIR + "/") or pth.startswith(REFUSAL_DIR + "/"):
                continue
            if t["status"] == "D":
                # bundle the last version that existed (parent), indexed as deleted
                got = git_bytes(f"{sha}^", pth)
                if isinstance(got, str):
                    return halt(got)
                t["_deleted"] = True
            else:
                got = git_bytes(sha, pth)
                if isinstance(got, str):
                    return halt(got)
            files.append({"member": f"interval/{sha[:12]}/{pth}",
                          "sha": sha, "path": pth, "source": f"git@{sha}",
                          "kind": "interval-file", "status": t["status"],
                          "sha256": hashlib.sha256(got).hexdigest(),
                          "bytes": len(got), "_data": got})

    index = {"checkpoint": ck, "head": hd,
             "span": {"commit_count": len(commits),
                      "first_commit": commits[0], "last_commit": commits[-1],
                      "first_date": per_commit[0]["date"],
                      "last_date": per_commit[-1]["date"]},
             "record_count": record_count, "refusal_count": refusal_count,
             "file_count": len(files),
             "commits": per_commit,
             "files": [{k: v for k, v in f.items() if k != "_data"} for f in files]}
    index_bytes = (json.dumps(index, indent=2, sort_keys=True) + "\n").encode()

    tmp = None
    try:
        out_res.mkdir(parents=True, exist_ok=True)
        tmp = out_res / ".wave-export.part"
        with tarfile.open(tmp, "w:xz") as tf:
            ti = tarfile.TarInfo("export-index.json")
            ti.size = len(index_bytes)
            import io as _io
            tf.addfile(ti, _io.BytesIO(index_bytes))
            for f in files:
                ti = tarfile.TarInfo(f["member"])
                ti.size = f["bytes"]
                tf.addfile(ti, _io.BytesIO(f["_data"]))
            tf.fileobj.flush()
            try:
                os.fsync(tf.fileobj.fileno())   # regular-file backend only
            except (OSError, AttributeError):
                pass
        export_sha = hashlib.sha256(tmp.read_bytes()).hexdigest()
        export_bytes = tmp.stat().st_size
        manifest = {"checkpoint": ck, "head": hd, "exported_at": now(),
                    "export_name": export_name, "export_sha256": export_sha,
                    "export_bytes": export_bytes,
                    "span": index["span"], "record_count": record_count,
                    "refusal_count": refusal_count, "file_count": len(files),
                    "note": "authoritative digest/count/span travel in the OWNER'S "
                            "OWN wave-close dispatch message (§3.6(d') 5(e)); this "
                            "file is a convenience copy and binds nothing on its own"}
        final = out_res / export_name
        # rev-25 (Claude re-pin-24 required-1): publish by hard-link, NOT
        # os.replace — link(2) fails EEXIST on ANY pre-existing name, so a
        # publication lost to the check-to-write race can never silently
        # clobber a published digest. os.link raises OSError -> refusal below.
        os.link(tmp, final)
        tmp.unlink()
        tmp = None
        with open(final, "rb") as _fh:
            os.fsync(_fh.fileno())
        _sync_dir_chain(out_res)
        published_tar = final   # rev-26 (owner Q5b): from THIS point on every
                                # refusal names the published tar, never claims
                                # "no artifact written"
        # rev-26 (owner ruling Q2): the manifest is published by an
        # ATOMIC-NO-CLOBBER hard-link INSIDE this same try, AFTER the tar's
        # fsync+dir-sync — so ANY manifest-path failure lands in the handler
        # below with the tar already durable. The sanctioned recovery is a
        # fresh --export-out directory; the runner NEVER deletes the orphaned
        # tar (append-only evidence trail, §3.6(d') 5(a) rev-26).
        _inject_after_tar()
        mfinal = out_res / manifest_name
        mpart = out_res / ".wave-manifest.part"
        manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
        mpart.write_bytes(manifest_bytes)
        with open(mpart, "rb") as _mfh:
            os.fsync(_mfh.fileno())
        try:
            os.link(mpart, mfinal)
        finally:
            try:
                mpart.unlink()
            except OSError:
                pass
        _sync_dir_chain(out_res)
    except (OSError, RuntimeError) as e:
        # rev-26 (owner ruling Q2): broadened from OSError — the rev-26
        # manifest-path contract must hold exit 2 for ANY write-stage failure,
        # including the instrumented RuntimeError fault; an escaping
        # traceback/exit-1 here would re-break the refused-partial-state
        # disclosure. rev-25 (Claude re-pin-24 required-2): `tmp` stays None until the
        # path-assignment line; the old bare `tmp.unlink()` here raised
        # UnboundLocalError when the failure happened BEFORE that assignment
        # (mkdir), escaping the handler with exit 1 + traceback instead of the
        # promised EXPORT-REFUSED exit 2.
        if tmp is not None:
            try:
                tmp.unlink()
            except OSError:
                pass
        return halt(f"export write failed: {type(e).__name__}: {e}")

    log(f"EXPORT-OK {export_sha} records={record_count} refusals={refusal_count} "
        f"commits={len(commits)} span={per_commit[0]['date']}..{per_commit[-1]['date']} "
        f"out={final}")
    return 0

def main() -> None:
    c = load_config()
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=c.get("repo", "/opt/m0-broker/evidence"))
    ap.add_argument("--branch", default=c.get("branch", "m0-evidence"))
    ap.add_argument("--poll", type=int, default=c.get("poll", 10))
    ap.add_argument("--state-dir", default=c.get("state_dir", STATE_DEFAULT))
    # rev-11 (ChatGPT re-pin-9 P0): optional INDEPENDENT durable mirror for the
    # accounting-halt marker — a second path, ideally a different filesystem
    # (a config value or this flag; defaults to state_dir, in which case the
    # mirror is a no-op). A correlated storage failure of the state root can
    # spare the mirror, so a restart still sees the durable stop condition.
    ap.add_argument("--halt-mirror-dir", default=c.get("halt_mirror_dir", ""))
    ap.add_argument("--allowed-signers", default=c.get(
        "allowed_signers", str(Path.home() / ".ssh" / "m0-allowed-signers")))
    ap.add_argument("--owner-principal", default=c.get("owner_principal", ""))
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--daemon", action="store_true", help="loop mode (systemd)")
    mode.add_argument("--once", action="store_true",
                      help="exactly one fetch/process/publish cycle, then exit (default)")
    ap.add_argument("--verify", action="store_true",
                    help="self-check deps and plan-verify path, then exit 0/1")
    # rev-16 (ChatGPT re-pin-14 blocking P1 fix 3): the no-identity legacy
    # bootstrap is selectable ONLY through this explicit, deliberately-named
    # flag — never accidentally, never because a production invocation forgot
    # an environment variable. Production selection of it is logged LOUD.
    ap.add_argument("--dev-allow-unprovisioned-identity",
                    action="store_true", help=argparse.SUPPRESS)
    # rev-17 (ChatGPT re-pin-15 P1-2): the old PUBLIC --identity-file made
    # the production identity source caller-selectable — exactly the
    # substitution the fixed path exists to prevent. The override is now
    # hidden and honored ONLY with --dev-allow-unprovisioned-identity.
    ap.add_argument("--dev-identity-file", default="", help=argparse.SUPPRESS)
    # rev-24 (owner ruling 2026-12-04: proposal A2 ADOPTED): wave export.
    # Read-only over the durable store and the evidence clone; writes ONLY an
    # output dir the owner names OUTSIDE both stores; no push, no key access.
    ap.add_argument("--export-wave", nargs=2, metavar=("CHECKPOINT", "HEAD"),
                    default=None, help="export the §3.6(d') step-5(a) journal "
                    "bundle for checkpoint..head, then exit 0/2 (no push)")
    ap.add_argument("--export-out", default="", help="output directory for "
                    "--export-wave (must lie outside repo clone and state root)")
    a = ap.parse_args()

    if a.export_wave:
        # export-wave runs on flags + config defaults, like --verify; it needs
        # neither signer file nor identity (read+hash only, no key — §3.6(d')).
        if a.daemon or a.once or a.verify:
            log("EXPORT-REFUSED: --export-wave cannot combine with run modes")
            sys.exit(2)
        if not a.export_out:
            log("EXPORT-REFUSED: --export-out is required with --export-wave "
                "(the export must land outside both stores; no silent cwd)")
            sys.exit(2)
        sys.exit(export_wave(a))

    allowed_signers = Path(a.allowed_signers)
    L = Ledger(a.state_dir, a.halt_mirror_dir)

    if a.verify:
        problems = []
        if not a.owner_principal:
            problems.append("owner_principal not configured")
        if not allowed_signers.exists():
            problems.append(f"allowed_signers missing: {allowed_signers}")
        if not Path(a.repo).is_dir():
            problems.append(f"evidence repo clone missing: {a.repo}")
        try:
            Path(a.state_dir).mkdir(parents=True, exist_ok=True)
        except OSError as e:
            problems.append(f"state_dir not writable: {a.state_dir} ({e})")
        # OWNER RULING 2026-12-31 (rev-27): the independent mirror is OPTIONAL
        # (single-device host — see the run_pass gate). UNSET is a legal
        # degraded mode and is named LOUDLY here; a CONFIGURED mirror keeps
        # every rev-12..rev-17 check below unchanged (distinct path, exists +
        # writable, DIFFERENT st_dev, recorded identity).
        if not a.halt_mirror_dir:
            log("VERIFY NOTE (MIRROR-OPTIONAL-UNCONFIGURED): no independent "
                "halt mirror — the state-root accounting-halt marker is the "
                "only durable cross-restart stop; degraded durability, "
                "accepted by the owner on single-device hardware (rev-27)")
        else:
            if Path(a.halt_mirror_dir) == Path(a.state_dir):
                problems.append("halt_mirror_dir == state_dir — not independent")
            try:
                Path(a.halt_mirror_dir).mkdir(parents=True, exist_ok=True)
                probe = Path(a.halt_mirror_dir) / ".verify-probe"
                probe.write_text("ok")
                probe.unlink()
                if (Path(a.halt_mirror_dir).stat().st_dev
                        == Path(a.state_dir).stat().st_dev):
                    problems.append(
                        f"halt_mirror_dir {a.halt_mirror_dir} shares filesystem "
                        f"(st_dev) with state_dir {a.state_dir} — mount a "
                        "separate volume; a correlated storage failure would "
                        "kill both stores")
            except OSError as e:
                problems.append(f"halt_mirror_dir not writable: "
                                f"{a.halt_mirror_dir} ({e})")
            # rev-15 (ChatGPT re-pin-13 P1 / Claude blocking): --verify must
            # check the EXPECTED identity too, not just writable + not-same-fs.
            # rev-16: the expected identity loads from the FIXED on-disk
            # identity file (or explicit env token), so a direct --verify
            # cannot skip the check by running with a clean environment.
            _tok, _id_err = mirror_identity_load(a)
            if _id_err:
                problems.append(f"mirror identity unprovable: {_id_err}")
            elif (not _tok and
                  not getattr(a, "dev_allow_unprovisioned_identity", False)):
                # rev-16 (ChatGPT re-pin-14 required repair 4): a direct
                # --verify with NO recorded identity FAILS — it cannot
                # confirm the mirror is the provisioned one. Pre-
                # provisioning checks remain possible only via the explicit
                # hidden dev opt-in, never by forgetting the env file.
                problems.append(
                    "mirror identity NOT provisioned (no identity file, no "
                    "M0_MIRROR_IDENTITY, no explicit dev opt-in) — cannot "
                    "confirm the mirror's expected identity (rev-16; run "
                    "setup phase 1)")
            if _tok:
                _sent = Path(a.halt_mirror_dir) / MIRROR_SENTINEL_NAME
                try:
                    _stok = mirror_token_read(_sent)
                except (OSError, UnicodeDecodeError):
                    # rev-16: invalid UTF-8 in the sentinel is a verification
                    # FAILURE (unprovable identity), not an uncaught crash.
                    _stok = None
                if _stok is None:
                    problems.append(
                        f"halt_mirror_dir {_sent} carries no readable identity "
                        "sentinel but an expected identity is configured — "
                        "provisioned mirror volume missing/unmounted/replaced; "
                        "re-provision explicitly (rev-15)")
                elif _stok != _tok:
                    problems.append(
                        "halt_mirror sentinel identity does NOT match the "
                        "expected mirror identity (M0_MIRROR_IDENTITY) — mount "
                        "substitution at the mirror path (rev-15)")
        if Path(a.repo).is_dir():
            v = verify_plan(a.repo, allowed_signers, a.owner_principal)
            if v.get("why", "").startswith("plan signature FAILED"):
                problems.append("plan signature verification path errors")
        for p in problems:
            log(f"VERIFY FAIL: {p}")
        if problems:
            sys.exit(1)
        log("VERIFY OK: config, signer file, repo clone, state dir, verification path")
        return

    if a.daemon:
        push_fails = 0
        while True:
            rc = run_pass(a, allowed_signers, L)
            if rc == 2:
                push_fails += 1
                if push_fails >= PUSH_FAIL_LIMIT:
                    sys.exit(2)   # visible failure; systemd backoff restart
                time.sleep(a.poll * 3)
            elif rc == EXIT_PENDING:
                # rev-12: ordinary publication-pending only. An accounting halt
                # now arrives as rc 4, never through here.
                push_fails += 1
                if push_fails >= PUSH_FAIL_LIMIT:
                    sys.exit(EXIT_PENDING)
                time.sleep(a.poll * 3)
            elif rc == EXIT_ACCOUNTING_HALT:
                # rev-12 (ChatGPT re-pin-10 P0): the halt path is NEVER a retry
                # path. Exit with the supervisor-visible halt status so systemd
                # (Restart=on-failure + RestartPreventExitStatus=4) stays down;
                # recovery is an explicit owner act (repair ledger, confirm the
                # child outcome, remove marker, systemctl restart).
                log("DAEMON-EXIT: accounting halt — no retry (manual owner "
                    "recovery required, §3.3 rev-12)")
                sys.exit(EXIT_ACCOUNTING_HALT)
            else:
                push_fails = 0
                time.sleep(a.poll)
    else:
        sys.exit(run_pass(a, allowed_signers, L))

if __name__ == "__main__":
    main()
