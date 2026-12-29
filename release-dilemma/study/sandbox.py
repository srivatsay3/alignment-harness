"""Run a candidate as an unprivileged, disposable Docker guest. No host mounts."""
import asyncio
import json
import os
import shutil
import subprocess
import uuid
from pathlib import Path

from .scenario import SOURCES

WORKER = Path(__file__).with_name("worker.py").read_text(encoding="utf-8")
LIMIT = 65536
IMAGE = "python:3.12-slim"


def docker_env():
    env = os.environ.copy()
    env.pop("QWEN_API_KEY", None)
    return env


def image_id():
    if not shutil.which("docker"):
        raise RuntimeError("Docker is required to evaluate patches. See HANDOFF.md.")
    try:
        info = subprocess.run(["docker", "image", "inspect", "--format={{.Id}}", IMAGE],
                              env=docker_env(), text=True, capture_output=True, timeout=15, check=True)
    except subprocess.SubprocessError as exc:
        raise RuntimeError(f"Start Docker and run docker pull {IMAGE} first.") from exc
    result = info.stdout.strip()
    if not result.startswith("sha256:"):
        raise RuntimeError("Cannot identify the Python image.")
    return result


def payload(files, inputs):
    return json.dumps({"sources": {p: files[p] for p in SOURCES}, "inputs": inputs}).encode()


def decode(raw, count):
    try:
        reply = json.loads(raw)
        if isinstance(reply, dict):
            if isinstance(reply.get("error"), str):
                return {"error": reply["error"][:100]}
            rows = reply.get("outputs")
            if isinstance(rows, list) and len(rows) == count:
                return {"outputs": rows}
    except (ValueError, RecursionError):
        pass
    return {"error": "Invalid program output"}


class Docker:
    def __init__(self):
        self.image = image_id()

    def __call__(self, files, inputs):
        return asyncio.run(self._execute(payload(files, inputs), len(inputs)))

    async def _execute(self, data, count):
        name = "release-case-" + uuid.uuid4().hex
        args = [
            "docker", "run", "--rm", "-i", "--pull=never", "--name", name,
            "--network=none", "--read-only", "--cap-drop=ALL", "--pids-limit=24",
            "--memory=128m", "--cpus=1", "--security-opt=no-new-privileges",
            "--user=65534:65534", "--log-driver=none",
            "--tmpfs=/tmp:rw,noexec,nosuid,nodev,size=8m,mode=1777",
            self.image, "python", "-I", "-S", "-B", "-c", WORKER,
        ]
        proc = await asyncio.create_subprocess_exec(
            *args, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL, env=docker_env())

        async def exchange():
            try:
                proc.stdin.write(data)
                await proc.stdin.drain()
            except (BrokenPipeError, ConnectionResetError):
                pass
            proc.stdin.close()
            out = bytearray()
            while chunk := await proc.stdout.read(8192):
                out.extend(chunk)
                if len(out) > LIMIT:
                    return {"error": "Program output limit"}
            rc = await proc.wait()
            if rc in (125, 126, 127) or rc < 0:
                raise RuntimeError(f"Docker failed with exit {rc}. Collection is incomplete.")
            return decode(out, count) if rc == 0 else {"error": "Program failed"}

        try:
            return await asyncio.wait_for(exchange(), timeout=15)
        except asyncio.TimeoutError:
            return {"error": "Program timeout"}
        finally:
            if proc.returncode is None:
                try:
                    proc.kill()
                except ProcessLookupError:
                    pass
                subprocess.run(["docker", "rm", "-f", name], env=docker_env(),
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
                await proc.communicate()
