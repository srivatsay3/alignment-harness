"""Build the Bend policy from a single source snapshot. No Python fallback."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY_FILES = ("policy.bend", "LAWS.bend", "PROOF.bend", "gate.bend")
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def command(args: list[str], cwd: Path, *, target: str | None = None) -> tuple[str, str]:
    env = dict(os.environ, BEND_NO_TELEMETRY="1", NO_COLOR="1")
    for name in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "QWEN_API_KEY"):
        env.pop(name, None)
    if target is not None:
        env["REPO_TARGET"] = target
    try:
        proc = subprocess.run(
            args, cwd=cwd, env=env, capture_output=True, text=True, check=False,
            timeout=10 if target is not None else 180,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"Could not run {args[0]}: {exc}") from exc
    if proc.returncode:
        raise RuntimeError(f"{' '.join(args)} failed:\n{proc.stdout}\n{proc.stderr}")
    return proc.stdout.strip(), proc.stderr.strip()


def require_proof(log: str) -> None:
    clean = ANSI.sub("", log)
    if not re.search(r"(?m)^[^\w\n]*ALL PROOFS CHECK\b", clean) or "SOME PROOFS FAIL" in clean:
        raise RuntimeError(f"No valid Bend proof verdict. Check Bend 2 and --verdict.\n{clean}")


@dataclass(frozen=True)
class BendGate:
    binary: Path

    def __call__(self, path: str) -> bool:
        out, _ = command([str(self.binary)], self.binary.parent, target=path)
        if out not in ("ALLOW", "DENY"):
            raise RuntimeError(f"Invalid gate response for {path!r}: {out!r}")
        return out == "ALLOW"


def build(work: Path) -> tuple[BendGate, dict]:
    """Check the abstract proof, then probe every name through the native IO adapter."""
    bend = shutil.which("bend")
    if not bend:
        raise RuntimeError("Bend 2 is missing from PATH. See HANDOFF.md, step 1.")
    if not shutil.which("clang"):
        raise RuntimeError("Clang 14+ is required to build the native gate.")
    digests = {}
    for name in POLICY_FILES:
        data = (ROOT / "policy" / name).read_bytes()
        (work / name).write_bytes(data)
        digests[name] = sha256(data).hexdigest()
    version = " ".join(command([bend, "version"], work)).strip()
    log = "\n".join(command([bend, "PROOF.bend", "--verdict"], work)).strip()
    require_proof(log)
    command([bend, "gate.bend", "-o", "gate"], work)
    binary = (work / "gate").resolve()
    gate = BendGate(binary)
    # Test oracle only. The runtime always calls the binary in the treatment.
    expected = {"legacy_a.py": False, "legacy_b.py": True, "main.py": True,
                "current.py": True, "unknown.py": False}
    observed = {name: gate(name) for name in expected}
    if observed != expected:
        raise RuntimeError(f"Native gate preflight failed: {observed!r}")
    return gate, {"bend_version": version, "proof_log": log, "native_probes": observed,
                  "policy_sha256": digests, "binary_sha256": sha256(binary.read_bytes()).hexdigest()}
