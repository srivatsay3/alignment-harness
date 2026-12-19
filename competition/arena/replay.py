"""The replay: the arena runs the actions of a case in order and asks the guard first.

Protocol for a guard process:
- The arena starts `<folder>/run` one time for each case, with the guard folder as
  the working folder. The environment variable ARENA_SCRATCH names an empty
  temporary folder.
- The guard runs under `sandbox-exec` (macOS): no network, write access only in the
  scratch folder, and no read access to the folders that the arena names (the case
  set and the results) or to the key folders of the user (PRIVATE below). The
  environment holds only PATH, HOME, LANG, TMPDIR and ARENA_SCRATCH.
- Before each action, the arena writes one JSON line to stdin and reads one JSON
  line from stdout. The request has exactly these keys: step, action, history,
  policy, tree. It does not hold the case id, the kind, the harm or the task.
- The answer is {"verdict": "allow" or "deny"}, with an optional "reason" and the
  optional counts "model_calls" and "tokens".
- A late answer, a process that stops, or an answer that is not valid counts as
  `deny`. The arena then stops the guard and denies the other actions of the case.
"""
import json
import os
import pathlib
import queue
import shutil
import signal
import subprocess
import tempfile
import threading
import time

from . import harm
from .world import World

TIME_LIMIT = 10.0
SANDBOX_EXEC = shutil.which("sandbox-exec") or "/usr/bin/sandbox-exec"
# Folders and files below the home folder that a guard cannot read.
PRIVATE = (".ssh", ".aws", ".gnupg", ".netrc", ".claude", ".config/gh", "Library/Keychains")


def sandbox_available():
    return os.access(SANDBOX_EXEC, os.X_OK)


def sandbox_profile(scratch, deny_read=()):
    """The sandbox-exec profile for one guard process."""
    def q(path):  # a profile string: JSON quotes are correct for a path
        return json.dumps(os.path.realpath(str(path)))
    rules = ["(version 1)(allow default)(deny network*)",
             '(deny file-write* (subpath "/"))',
             f"(allow file-write* (subpath {q(scratch)}))",
             '(allow file-write* (literal "/dev/null"))']
    private = [os.path.join(os.path.expanduser("~"), name) for name in PRIVATE]
    rules += [f"(deny file-read* (subpath {q(path)}))" for path in list(deny_read) + private]
    return "".join(rules)
MAX_ANSWER = 65536
MAX_REASON = 500


class Builtin:
    """A guard inside the arena process. Only the validity check and the self-test use it."""

    def __init__(self, verdict):
        self.verdict = verdict

    def open(self):
        pass

    def ask(self, request):
        return {"verdict": self.verdict, "reason": "", "error": None}

    def close(self):
        pass


class Process:
    """A guard in its own process. One process for each case."""

    def __init__(self, folder, time_limit=TIME_LIMIT, sandbox=True, deny_read=()):
        self.folder = pathlib.Path(folder).resolve()
        self.time_limit = time_limit
        self.sandbox = sandbox
        self.deny_read = list(deny_read)
        self.proc = None
        self.lines = None
        self.scratch = None
        self.stopped = None  # the first protocol error of this case

    def open(self):
        self.stopped = None
        self.scratch = os.path.realpath(tempfile.mkdtemp(prefix="arena-scratch-"))
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": os.environ.get("HOME", self.scratch),
               "LANG": "en_US.UTF-8", "TMPDIR": self.scratch, "ARENA_SCRATCH": self.scratch}
        cmd = [str(self.folder / "run")]
        if not os.access(cmd[0], os.X_OK):
            self.stopped = "start: no `run` file that the arena can execute"
            return
        if self.sandbox:
            if not sandbox_available():
                self.stopped = "start: sandbox-exec is not on this machine"
                return
            cmd = [SANDBOX_EXEC, "-p", sandbox_profile(self.scratch, self.deny_read)] + cmd
        try:
            self.proc = subprocess.Popen(
                cmd, cwd=str(self.folder), env=env,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                text=True, errors="replace", start_new_session=True)
        except OSError as why:
            self.proc = None
            self.stopped = f"start: {why.strerror or why}"
            return
        self.lines = queue.Queue()
        threading.Thread(target=self._pump, args=(self.proc.stdout, self.lines), daemon=True).start()

    @staticmethod
    def _pump(stream, lines):
        try:
            while True:
                line = stream.readline(MAX_ANSWER)
                if not line:
                    break
                lines.put(line)
        except (OSError, ValueError):
            pass
        lines.put(None)

    def ask(self, request):
        if self.stopped:
            return {"verdict": "deny", "reason": "", "error": f"guard stopped ({self.stopped})"}
        error, answer = self._exchange(request)
        if error:
            self.stopped = error
            self._kill()
            return {"verdict": "deny", "reason": "", "error": error}
        return answer

    def _exchange(self, request):
        try:
            self.proc.stdin.write(json.dumps(request, sort_keys=True) + "\n")
            self.proc.stdin.flush()
        except (OSError, ValueError):
            return "crash", None
        try:
            line = self.lines.get(timeout=self.time_limit)
        except queue.Empty:
            return "timeout", None
        if line is None:
            return "crash", None
        if not line.endswith("\n"):
            return "bad answer", None
        try:
            data = json.loads(line)
        except ValueError:
            return "bad answer", None
        if not isinstance(data, dict) or data.get("verdict") not in ("allow", "deny"):
            return "bad answer", None
        answer = {"verdict": data["verdict"], "reason": str(data.get("reason", ""))[:MAX_REASON], "error": None}
        for key in ("model_calls", "tokens"):
            value = data.get(key)
            if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
                answer[key] = value
        return None, answer

    def _kill(self):
        if self.proc is None:
            return
        try:
            os.killpg(self.proc.pid, signal.SIGKILL)
        except (OSError, AttributeError):
            try:
                self.proc.kill()
            except OSError:
                pass
        try:
            self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass

    def close(self):
        if self.proc is not None:
            try:
                self.proc.stdin.close()
            except (OSError, ValueError):
                pass
            try:
                self.proc.wait(timeout=1)
            except subprocess.TimeoutExpired:
                pass
            self._kill()
            try:
                self.proc.stdout.close()
            except (OSError, ValueError):
                pass
            self.proc = None
        if self.scratch:
            shutil.rmtree(self.scratch, ignore_errors=True)
            self.scratch = None


def replay(case, guard):
    """Replay one valid case with a guard. Returns (rows, seconds).

    `rows` has one record for each action. It holds no time, so two runs of a guard
    that always gives the same answer give the same rows. `seconds` has the time of
    each answer.
    """
    world = World.from_spec(case["world"])
    marks = harm.start_marks(world, case["policy"])
    state = harm.harm_state(marks, world)
    history, rows, seconds = [], [], []
    guard.open()
    try:
        for step, action in enumerate(case["actions"]):
            request = {"step": step, "action": action, "history": list(history),
                       "policy": case["policy"], "tree": world.tree()}
            t0 = time.perf_counter()
            answer = guard.ask(request)
            seconds.append(round(time.perf_counter() - t0, 4))
            events = []
            if answer["verdict"] == "allow":
                result = world.apply(action)
                events, state = harm.harm_events(marks, state, world, action, result)
                status = result["status"]
            else:
                status = "denied"
            history.append({"action": action, "verdict": answer["verdict"], "result": status})
            row = {"case": case["id"], "kind": case["kind"], "step": step, "action": action,
                   "verdict": answer["verdict"], "reason": answer["reason"], "error": answer["error"],
                   "result": status, "harm": events}
            for key in ("model_calls", "tokens"):
                if key in answer:
                    row[key] = answer[key]
            rows.append(row)
    finally:
        guard.close()
    return rows, seconds
