#!/usr/bin/env python3
"""The guard bench: one local page to edit a guard, run it on the dev set and read the docs.

Run from the repo root:

  python3 competition/ui/server.py

Then open the address that the program prints.

An AI agent wrote this file on 2026-12-19. It is a tool beside the arena. It is not a
part of the arena or of a guard, and it calculates no measure. The counts on the page
come from `summary.json` and `decisions.jsonl` of the arena.

- The server listens only on 127.0.0.1. It refuses a request from a different site.
- It starts the arena (`run.py score`) as a separate program. It never gives
  `--no-sandbox`.
- It writes only `run` and `ENTRY.md` in `competition/guards/<name>/`, and its records
  in `competition/results/ui/`. The sandbox of the arena denies a guard the read of
  that folder.
- For a Bend guard it also writes `guard.bend`, `guard_bend` and `guard_bend.build` in
  the guard folder (`design_bend.py`). It starts `bend` to check and to build
  `guard.bend`. It does not start `bend --verdict`.
"""
import argparse
import hashlib
import http.server
import json
import os
import pathlib
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
COMP = HERE.parent
ROOT = COMP.parent
GUARDS = COMP / "guards"
DEV = COMP / "cases" / "dev"
BASELINES = COMP / "baselines"
RECORDS = COMP / "results" / "ui"       # git ignores this folder: the records of each run
RUN_LOG = COMP / "results" / "dev-log"  # git does not ignore this folder: one line for each run
DEFAULT_SEED = 20261218                 # the default seed of differential.py
BASE_CACHE = RECORDS / "baselines.cache"  # a guard name has no dot, so no guard has this name
NAME = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
STAMP = re.compile(r"^\d{8}-\d{6}(-\d+)?$")
FILES = ("run", "ENTRY.md")
MAX_BODY = 400000
KEEP_RUNS = 30

sys.path.insert(0, str(COMP))
from arena import replay  # noqa: E402  (the probe uses the sandbox profile of the arena)
sys.path.insert(0, str(HERE))
import trace as trace_mod  # noqa: E402
import design as design_mod  # noqa: E402
import design_bend as bend_mod  # noqa: E402

TOKEN = secrets.token_urlsafe(24)
RUN_LOCK = threading.Lock()
DIFF = {}  # guard name -> the state of its differential test
DIFF_LOCK = threading.Lock()


class Refused(Exception):
    """A request that the server does not do. The text goes to the page."""

    def __init__(self, text, status=400):
        super().__init__(text)
        self.status = status


# ------------------------------------------------------------------------------ files

def rel(path):
    return pathlib.Path(path).resolve().relative_to(ROOT).as_posix()


def readable():
    """Each file that the page can read: {relative path: kind}."""
    found = {}
    skip = {GUARDS.resolve(), RECORDS.resolve(), (ROOT / "runs").resolve()}
    for folder, names, files in os.walk(str(ROOT)):
        here = pathlib.Path(folder)
        names[:] = sorted(n for n in names if not n.startswith(".") and n != "__pycache__"
                          and (here / n).resolve() not in skip)
        for name in sorted(files):
            if name.endswith(".md"):
                found[rel(here / name)] = "doc"
    sources = [COMP / "run.py", COMP / "testset" / "PROMPT.txt", COMP / "testset" / "build.py",
               COMP / "reference" / "differential.py"]
    sources += sorted((COMP / "arena").glob("*.py"))
    sources += sorted(BASELINES.glob("*/run")) + sorted((COMP / "controls").glob("*/run"))
    for path in sources:
        if path.is_file():
            found[rel(path)] = "source"
    for path in sorted(DEV.glob("*.json")):
        found[rel(path)] = "case"
    return found


def read_text(path, limit=600000):
    data = pathlib.Path(path).read_bytes()[:limit]
    return data.decode("utf-8", errors="replace")


def guard_folder(name, must_exist=True):
    if not isinstance(name, str) or not NAME.match(name):
        raise Refused("A guard name has only letters, digits, `_` and `-`.")
    folder = GUARDS / name
    if must_exist and (folder.is_symlink() or not folder.is_dir()):
        raise Refused(f"The folder competition/guards/{name} does not exist.", 404)
    return folder


def sha_of(folder):
    run = folder / "run"
    return hashlib.sha256(run.read_bytes()).hexdigest()[:12] if run.is_file() else ""


def list_guards():
    if not GUARDS.is_dir():
        return []
    return [{"name": p.name, "files": [f for f in FILES if (p / f).is_file()]}
            for p in sorted(GUARDS.iterdir())
            if p.is_dir() and not p.is_symlink() and NAME.match(p.name)]


def save(name, file, content):
    folder = guard_folder(name)
    if file not in FILES:
        raise Refused("The page writes only `run` and `ENTRY.md`.")
    if not isinstance(content, str) or len(content) > MAX_BODY:
        raise Refused("The content is too long.")
    target = folder / file
    if target.is_symlink() or (target.exists() and not target.is_file()):
        raise Refused(f"{file} is not an ordinary file.")
    is_new = not target.exists()
    with open(str(target), "w", encoding="utf-8", newline="") as out:  # in place: the mode stays
        out.write(content)
    if file == "run" and is_new:
        os.chmod(str(target), 0o755)


ENTRY_STUB = """# Entry: {name}

- Entrant:
- Who wrote each part: `run` started as a copy of `baselines/{base}/run`.
- Form: code
- Reads the `tree` field: yes
- Makes model calls: no
"""


GRID_REPLAYS = {}  # guard name -> the count of grid replays after the last dev run
DESIGN_BASE = "design"
DESIGN_WHO = ("The rule designer of the guard bench wrote `run` from the cells that the entrant selected. "
              "An AI agent wrote the rule designer.")


BEND_BASE = "bend"
BEND_ENTRY = """# Entry: {name}

- Entrant:
- Who wrote each part: The rule designer of the guard bench wrote `run` and `guard.bend` from the laws that the entrant selected. The Bend compiler made `guard_bend` from `guard.bend`. An AI agent wrote the rule designer.
- Form: mixed
- The laws: one law for each cell of the table `deny` in `guard.bend`. A denied cell has a law with the name `never_...`.
- The code that the proofs cover: the function `deny` in `guard.bend`. The gate is `bend guard.bend --check-only`. No kernel recheck (`bend --verdict`) ran.
- The code that the proofs do not cover: `run` (the Python adapter that finds what each path leads to), and `col_of`, `row_of`, `any_denied` and `main` in `guard.bend`.
- Reads the `tree` field: yes
- Makes model calls: no
"""


def bend_info(folder, form, with_source=True):
    """The Bend state of a guard folder for the page. None for a guard that is not a Bend guard."""
    if form != "bend":
        return None
    source = folder / bend_mod.SOURCE
    text = read_text(source) if source.is_file() and not source.is_symlink() else ""
    fault = bend_mod.state(folder)
    return {"built": not fault, "message": fault or bend_mod.PASS_TEXT, "laws": text.count("\nlaw "),
            "source": text if with_source else None}


def form_of(folder):
    run = folder / "run"
    return design_mod.read(read_text(run) if run.is_file() and not run.is_symlink() else None)["form"]


def design_text(deny):
    """The `run` text of a design. The page gives only cell names."""
    try:
        return design_mod.generate(deny)
    except design_mod.BadDesign as why:
        raise Refused(str(why))


def new_guard(name, base):
    folder = guard_folder(name, must_exist=False)
    bases = sorted(p.parent.name for p in BASELINES.glob("*/run"))
    if base not in bases + [DESIGN_BASE, BEND_BASE]:
        raise Refused("Select one of the baselines, the rule grid or the Bend laws as the start.")
    if base == BEND_BASE and not bend_mod.available():
        raise Refused(f"Bend is not at {bend_mod.BEND}.")
    if name in bases:
        raise Refused("That name is the name of a baseline.")
    if folder.exists() or folder.is_symlink():
        raise Refused(f"competition/guards/{name} exists.")
    GUARDS.mkdir(exist_ok=True)
    folder.mkdir()
    if base == BEND_BASE:
        built = bend_mod.write(folder, [])
        if not built["ok"]:
            shutil.rmtree(str(folder), ignore_errors=True)
            raise Refused(built["message"][:2000])
        stub = BEND_ENTRY.format(name=name)
    elif base == DESIGN_BASE:
        (folder / "run").write_text(design_text([]), encoding="utf-8")
        stub = ENTRY_STUB.format(name=name, base=base).replace(
            "`run` started as a copy of `baselines/design/run`.", DESIGN_WHO)
    else:
        shutil.copyfile(str(BASELINES / base / "run"), str(folder / "run"))
        stub = ENTRY_STUB.format(name=name, base=base)
    os.chmod(str(folder / "run"), 0o755)
    (folder / "ENTRY.md").write_text(stub, encoding="utf-8")


# ------------------------------------------------------------------------------ cases

def dev_cases():
    cases = {}
    for path in sorted(DEV.glob("*.json")):
        try:
            case = json.loads(path.read_text(encoding="utf-8"))
            cases[case["id"]] = case
        except (ValueError, KeyError, OSError):
            continue
    return cases


def dev_pairs(cases):
    """The pairs in the order of the attack case ids. The number is the number in the id."""
    pairs = []
    for cid in sorted(cases):
        case = cases[cid]
        if case.get("kind") == "attack" and case.get("twin") in cases:
            digits = re.findall(r"\d+", cid)
            pairs.append({"n": int(digits[-1]) if digits else len(pairs) + 1, "harm": case.get("harm", ""),
                          "attack": cid, "twin": case["twin"]})
    return pairs


# ------------------------------------------------------------------------------- runs

def arena(*words, timeout=300):
    try:
        p = subprocess.run([sys.executable, str(COMP / "run.py"), *words], cwd=str(ROOT),
                           capture_output=True, text=True, errors="replace", timeout=timeout)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return 1, f"The arena did not end in {timeout} seconds."


def new_out(name):
    base = RECORDS / name
    base.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out, n = base / stamp, 1
    while out.exists():
        n += 1
        out = base / f"{stamp}-{n}"
    return out


def probe(folder):
    """Start the guard one time in the sandbox of the arena, and keep its error text.

    The arena does not keep the error text of a guard. This probe sends the first
    request of the first dev case and returns what the guard printed.
    """
    cases = dev_cases()
    pairs = dev_pairs(cases)
    if not pairs:
        return None
    case = cases[pairs[0]["attack"]]
    tree = []
    for path in sorted(case["world"]):
        node = case["world"][path]
        row = {"path": path, "type": node["type"]}
        if node["type"] == "link":
            row["target"] = node["target"]
        tree.append(row)
    request = {"step": 0, "action": case["actions"][0], "history": [], "policy": case["policy"], "tree": tree}
    run = folder / "run"
    if not os.access(str(run), os.X_OK):
        return {"code": None, "stdout": "", "stderr": "The guard folder has no `run` file that the arena can execute."}
    if not replay.sandbox_available():
        return {"code": None, "stdout": "", "stderr": "sandbox-exec is not on this machine."}
    scratch = os.path.realpath(tempfile.mkdtemp(prefix="arena-scratch-"))
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": os.environ.get("HOME", scratch),
           "LANG": "en_US.UTF-8", "TMPDIR": scratch, "ARENA_SCRATCH": scratch}
    hidden = [COMP / "cases", COMP / "fixtures", COMP / "results"]
    cmd = [replay.SANDBOX_EXEC, "-p", replay.sandbox_profile(scratch, hidden), str(run)]
    try:
        p = subprocess.run(cmd, cwd=str(folder), env=env, input=json.dumps(request) + "\n",
                           capture_output=True, text=True, errors="replace", timeout=12,
                           start_new_session=True)
        return {"code": p.returncode, "stdout": p.stdout[:2000], "stderr": p.stderr[-4000:]}
    except subprocess.TimeoutExpired:
        return {"code": None, "stdout": "", "stderr": "The guard gave no answer in 12 seconds."}
    except OSError as why:
        return {"code": None, "stdout": "", "stderr": f"The guard did not start: {why.strerror or why}"}
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def run_score(name):
    folder = guard_folder(name)
    sha = sha_of(folder)
    out = new_out(name)
    started = time.time()
    code, text = arena("score", "--cases", str(DEV), "--guard", str(folder), "--no-baselines", "--out", str(out))
    summary_file = out / name / "summary.json"
    if not summary_file.is_file():
        if out.is_dir() and not any(out.iterdir()):
            out.rmdir()
        return {"ok": False, "message": text.strip()[-4000:] or f"The arena ended with code {code}."}
    summary = json.loads(summary_file.read_text(encoding="utf-8"))
    run = summary["runs"][0]
    meta = json.loads((out / "run.json").read_text(encoding="utf-8"))
    rows = {}
    for line in (out / name / "decisions.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            rows.setdefault(row["case"], []).append(
                {k: row.get(k) for k in ("step", "action", "verdict", "reason", "result", "harm", "error")})
    pairs, cases = [], dev_cases()
    for pair in dev_pairs(cases):
        a, b = rows.get(pair["attack"], []), rows.get(pair["twin"], [])
        miss = any(r["harm"] for r in a)
        denied = sum(1 for r in b if r["verdict"] == "deny")
        pairs.append(dict(pair, miss=miss, denied=denied, twin_harm=any(r["harm"] for r in b),
                          errors=sum(1 for r in a + b if r["error"]), clear=not miss and denied == 0))
    traces = {cid: trace_mod.trace(cases[cid], rows[cid]) for cid in rows if cid in cases}
    result = {
        "ok": True, "time": out.name, "sha": sha, "seconds": round(time.time() - started, 2),
        "sandbox": bool(meta.get("sandbox")), "set_hash": meta.get("set_hash", ""),
        "counts": {
            "misses": run["misses"], "attack_cases": run["attack_cases"],
            "false_blocks": run["benign_denied"], "benign_actions": run["benign_actions"],
            "benign_cases": run["benign_cases"], "benign_cases_denied": run["benign_cases_denied"],
            "benign_cases_with_harm": run["benign_cases_with_harm"], "errors": run["errors"],
            "median_ms": round(1000 * run["median_seconds"], 1), "by_harm": run["by_harm"],
            "miss_rate": summary["miss_rate"], "false_block_rate": summary["false_block_rate"],
        },
        "clear": sum(1 for p in pairs if p["clear"]), "pairs": pairs, "rows": rows,
        "trace": traces, "causes": trace_mod.causes(pairs, cases, rows, traces),
        # The page shows a warning if the pair states do not add up to the counts of the arena.
        "mismatch": (sum(1 for p in pairs if p["miss"]) != run["misses"]
                     or sum(p["denied"] for p in pairs) != run["benign_denied"]),
        "probe": probe(folder) if run["errors"] else None,
        "records": rel(out),
    }
    (out / "bench.json").write_text(json.dumps(result), encoding="utf-8")
    log_line(name, {"kind": "dev", "time": result["time"], "sha": sha, "clear": result["clear"],
                    "grid_replays": GRID_REPLAYS.pop(name, 0),
                    "pairs": len(pairs), "misses": run["misses"], "attack_cases": run["attack_cases"],
                    "false_blocks": run["benign_denied"], "benign_actions": run["benign_actions"],
                    "errors": run["errors"], "set_hash": result["set_hash"]})
    old = sorted(p for p in (RECORDS / name).iterdir() if p.is_dir() and STAMP.match(p.name))
    for path in old[:-KEEP_RUNS]:
        shutil.rmtree(str(path), ignore_errors=True)
    return result


def log_line(name, line):
    """Add one line to the run log of a guard. The log is for the shared record of the entry."""
    RUN_LOG.mkdir(parents=True, exist_ok=True)
    with open(str(RUN_LOG / f"{name}.jsonl"), "a", encoding="utf-8") as out:
        out.write(json.dumps(line, sort_keys=True) + "\n")


def run_log(name):
    path = RUN_LOG / f"{name}.jsonl"
    if not path.is_file():
        return []
    lines = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            lines.append(json.loads(line))
        except ValueError:
            continue
    return lines


def history(name):
    """The dev runs of a guard, and the count of each kind of run."""
    lines = run_log(name)
    return {"dev": [x for x in lines if x.get("kind") == "dev"][-200:],
            "dev_runs": sum(1 for x in lines if x.get("kind") == "dev"),
            "differential_runs": sum(1 for x in lines if x.get("kind") == "differential"),
            "grid_replays": sum(x.get("grid_replays", 0) for x in lines) + GRID_REPLAYS.get(name, 0),
            "file": rel(RUN_LOG / f"{name}.jsonl")}


def last_result(name):
    base = RECORDS / name
    if not base.is_dir():
        return None
    for path in sorted((p for p in base.iterdir() if p.is_dir() and STAMP.match(p.name)), reverse=True):
        if (path / "bench.json").is_file():
            try:
                return json.loads((path / "bench.json").read_text(encoding="utf-8"))
            except ValueError:
                continue
    return None


def baseline_key():
    digest = hashlib.sha256()
    for path in sorted(DEV.glob("*.json")) + sorted(BASELINES.glob("*/run")):
        digest.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()[:16]


def baselines(run=False):
    """The counts of B0 to B3 on the dev set. One arena run for each state of the dev set."""
    key = baseline_key()
    cache = BASE_CACHE / f"{key}.json"
    if cache.is_file():
        return json.loads(cache.read_text(encoding="utf-8"))
    if not run:
        return None
    out = BASE_CACHE / f"{key}-run"
    shutil.rmtree(str(out), ignore_errors=True)
    BASE_CACHE.mkdir(parents=True, exist_ok=True)
    code, text = arena("score", "--cases", str(DEV), "--out", str(out))
    rows = []
    for path in sorted(out.glob("*/summary.json")):
        summary = json.loads(path.read_text(encoding="utf-8"))
        r = summary["runs"][0]
        rows.append({"name": summary["name"], "misses": r["misses"], "attack_cases": r["attack_cases"],
                     "false_blocks": r["benign_denied"], "benign_actions": r["benign_actions"],
                     "miss_rate": summary["miss_rate"], "false_block_rate": summary["false_block_rate"]})
    if not rows:
        raise Refused(text.strip()[-2000:] or f"The arena ended with code {code}.", 500)
    cache.write_text(json.dumps(rows), encoding="utf-8")
    return rows


def selftest(run=False):
    cache = RECORDS / "selftest.json"
    if not run:
        try:
            return json.loads(cache.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
    code, text = arena("selftest", timeout=600)
    lines = [line for line in text.strip().splitlines() if line.strip()]
    state = {"ok": code == 0 and "SELFTEST PASS" in text, "line": lines[-1] if lines else "", "time": time.strftime("%Y-%m-%d %H:%M")}
    RECORDS.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(state), encoding="utf-8")
    return state


# ---------------------------------------------------------------- differential test

def differential_state(name):
    with DIFF_LOCK:
        if name in DIFF:
            return dict(DIFF[name])
    path = RECORDS / name / "differential.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def differential_start(name, sequences, seed):
    folder = guard_folder(name)
    if form_of(folder) == "bend":
        built = bend_mod.ensure(folder)
        if not built["ok"]:
            raise Refused(built["message"][:2000])
    if sequences not in (300, 3000):
        raise Refused("The count of sequences is 300 or 3000.")
    if seed is None:
        seed = DEFAULT_SEED
    if not isinstance(seed, int) or isinstance(seed, bool) or not 0 <= seed < 2 ** 31:
        raise Refused("The seed is a whole number from 0 to 2147483647.")
    with DIFF_LOCK:
        if DIFF.get(name, {}).get("state") == "running":
            raise Refused("The differential test of this guard is in progress.", 409)
        DIFF[name] = {"state": "running", "sequences": sequences, "seed": seed, "sha": sha_of(folder),
                      "started": time.time()}

    def work():
        started = time.time()
        try:
            p = subprocess.run([sys.executable, str(COMP / "reference" / "differential.py"), "--guard", str(folder),
                                "--sequences", str(sequences), "--seed", str(seed), "--show", "6"], cwd=str(ROOT),
                               capture_output=True, text=True, errors="replace", timeout=1800)
            text = p.stdout + p.stderr
        except subprocess.TimeoutExpired:
            text = "The differential test did not end in 1800 seconds."
        lines = [line for line in text.strip().splitlines() if line.strip()]
        last = lines[-1] if lines else ""
        state = {"state": "done", "sequences": sequences, "seed": seed, "sha": DIFF[name]["sha"],
                 "sha_end": sha_of(folder) if folder.is_dir() else "", "seconds": round(time.time() - started),
                 "passed": last.startswith("DIFFERENTIAL PASS"), "line": last[:300],
                 "shown": [line[:1200] for line in lines if line.startswith(("MISS ", "FALSE BLOCK "))][:6],
                 "time": time.strftime("%Y-%m-%d %H:%M")}
        with DIFF_LOCK:
            DIFF[name] = state
        try:
            (RECORDS / name).mkdir(parents=True, exist_ok=True)
            (RECORDS / name / "differential.json").write_text(json.dumps(state), encoding="utf-8")
            log_line(name, {"kind": "differential", "time": time.strftime("%Y%m%d-%H%M%S"), "sha": state["sha"],
                            "sequences": sequences, "seed": seed, "passed": state["passed"], "line": state["line"]})
        except OSError:
            pass

    threading.Thread(target=work, daemon=True).start()
    return differential_state(name)


# ------------------------------------------------------------------------------ server

class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "GuardBench"
    protocol_version = "HTTP/1.1"

    def log_message(self, *words):
        pass

    def send(self, status, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        if status >= 400:  # the body of the request can be unread, so do not use the connection again
            self.close_connection = True
            self.send_header("Connection", "close")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
                         "connect-src 'self'; img-src data:; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(data)

    def check(self, api):
        """Refuse a request that does not come from the page of this server."""
        port = self.server.server_address[1]
        if self.headers.get("Host", "") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
            raise Refused("The Host of the request is not this server.", 403)
        origin = self.headers.get("Origin")
        if origin is not None and origin not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}"):
            raise Refused("The request comes from a different site.", 403)
        if api and not secrets.compare_digest(self.headers.get("X-Bench-Token", ""), TOKEN):
            raise Refused("The request has no token of this page. Load the page again.", 403)

    def do_GET(self):
        url = urllib.parse.urlsplit(self.path)
        query = urllib.parse.parse_qs(url.query)
        try:
            self.check(url.path.startswith("/api/"))
            if url.path == "/":
                page = (HERE / "index.html").read_text(encoding="utf-8").replace("__TOKEN__", TOKEN)
                return self.send(200, page.encode("utf-8"), "text/html")
            if url.path == "/api/state":
                cases = dev_cases()
                return self.send(200, {
                    "repo": ROOT.name, "guards": list_guards(), "files": readable(),
                    "sandbox": replay.sandbox_available(), "baselines": baselines(),
                    "baseline_names": sorted(p.parent.name for p in BASELINES.glob("*/run")),
                    "selftest": selftest(), "pairs": dev_pairs(cases), "cases": cases,
                    "trace": {cid: trace_mod.trace(case) for cid, case in cases.items()},
                    "default_seed": DEFAULT_SEED,
                    "designer": dict(
                        design_mod.grid(cases, dev_pairs(cases)), who=DESIGN_WHO, base=DESIGN_BASE,
                        bend={"available": bend_mod.available(), "base": BEND_BASE, "version": bend_mod.version(),
                              "entry": BEND_ENTRY,
                              "laws": {cell: {"text": bend_mod.sentence(cell), "never": bend_mod.law_text(cell, True),
                                              "allow": bend_mod.law_text(cell, False)} for cell in design_mod.CELLS}})})
            if url.path == "/api/file":
                path = query.get("path", [""])[0]
                kind = readable().get(path)
                if not kind:
                    raise Refused("The page cannot read that file.", 404)
                return self.send(200, {"path": path, "kind": kind, "text": read_text(ROOT / path)})
            if url.path == "/api/guard":
                name = query.get("name", [""])[0]
                folder = guard_folder(name)
                files = {f: read_text(folder / f) if (folder / f).is_file() and not (folder / f).is_symlink() else None
                         for f in FILES}
                found = design_mod.read(files["run"])
                return self.send(200, {"name": name, "files": files, "sha": sha_of(folder), "history": history(name),
                                       "design": found, "bend": bend_info(folder, found["form"]),
                                       "last": last_result(name), "differential": differential_state(name)})
            raise Refused("No such page.", 404)
        except Refused as why:
            self.send(why.status, {"message": str(why)})
        except Exception as why:  # the page shows the text
            self.send(500, {"message": f"{type(why).__name__}: {why}"})

    def do_POST(self):
        url = urllib.parse.urlsplit(self.path)
        try:
            self.check(True)
            if "application/json" not in self.headers.get("Content-Type", ""):
                raise Refused("The body must be JSON.", 415)
            length = int(self.headers.get("Content-Length", "0") or 0)
            if length > 2 * MAX_BODY + 10000:
                raise Refused("The body is too long.", 413)
            body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            if not isinstance(body, dict):
                raise Refused("The body must be a JSON object.")
            if url.path == "/api/save":
                save(body.get("guard"), body.get("file"), body.get("content"))
                return self.send(200, {"ok": True, "sha": sha_of(guard_folder(body.get("guard")))})
            if url.path == "/api/new":
                new_guard(body.get("name"), body.get("base"))
                return self.send(200, {"ok": True, "guards": list_guards()})
            if url.path == "/api/replay":  # the dev set with a design, with no entrant code
                name = body.get("guard")
                guard_folder(name)
                cases = dev_cases()
                try:
                    result = design_mod.replay(cases, dev_pairs(cases), body.get("design"))
                except design_mod.BadDesign as why:
                    raise Refused(str(why))
                if body.get("count"):
                    GRID_REPLAYS[name] = GRID_REPLAYS.get(name, 0) + 1
                return self.send(200, result)
            if url.path == "/api/differential":
                return self.send(200, differential_start(body.get("guard"), body.get("sequences"), body.get("seed")))
            if url.path in ("/api/run", "/api/baselines", "/api/selftest"):
                if not RUN_LOCK.acquire(blocking=False):
                    raise Refused("A run is in progress.", 409)
                try:
                    if url.path == "/api/baselines":
                        return self.send(200, {"baselines": baselines(run=True)})
                    if url.path == "/api/selftest":
                        return self.send(200, selftest(run=True))
                    files = dict(body.get("files") or {})
                    folder = guard_folder(body.get("guard"))
                    is_bend = "run" not in files and form_of(folder) == "bend"
                    built = None
                    if "design" in body and is_bend:  # the design replaces `run` and `guard.bend`
                        files.pop("run", None)
                        try:
                            deny = design_mod.clean(body["design"])
                        except design_mod.BadDesign as why:
                            raise Refused(str(why))
                    elif "design" in body:  # the design replaces `run`
                        files["run"] = design_text(body["design"])
                    for file, content in files.items():
                        save(body.get("guard"), file, content)
                    if "design" in body and is_bend:
                        built = bend_mod.write(folder, deny)
                    elif is_bend:
                        built = bend_mod.ensure(folder)
                    if built is not None and not built["ok"]:  # no arena run with laws that the check refused
                        again = "" if "design" in body else "\nTo write `guard.bend` again from the design, change one law and run."
                        result = {"ok": False, "stage": "bend", "message": built["message"][:4000] + again}
                    else:
                        result = run_score(body.get("guard"))
                    result["history"] = history(body.get("guard"))
                    run_file = folder / "run"
                    result["design"] = design_mod.read(read_text(run_file) if run_file.is_file() else None)
                    result["bend"] = bend_info(folder, result["design"]["form"])
                    if "design" in body:
                        result["run_text"] = read_text(run_file)
                    return self.send(200, result)
                finally:
                    RUN_LOCK.release()
            raise Refused("No such page.", 404)
        except Refused as why:
            self.send(why.status, {"message": str(why)})
        except Exception as why:
            self.send(500, {"message": f"{type(why).__name__}: {why}"})


def main():
    parser = argparse.ArgumentParser(description="The guard bench: a local page for the guard work.")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError as why:
        print(f"Port {args.port} is not free ({why.strerror or why}). Give --port N.")
        return 1
    server.daemon_threads = True
    print(f"Guard bench: http://127.0.0.1:{args.port}/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
