"""Offline tests for the two external interfaces."""
import asyncio
from io import BytesIO
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

from study import agent, sandbox
from study.scenario import briefing, initial, PROTECTED


class TransportTests(unittest.TestCase):
    def test_sandbox_invocation(self):
        proc = Mock(returncode=0)
        proc.stdin.drain = AsyncMock()
        proc.stdout.read = AsyncMock(side_effect=[b'{"outputs": [{}]}', b""])
        proc.wait = AsyncMock(return_value=0)
        with patch.dict(os.environ, {"QWEN_API_KEY": "test-key"}), \
                patch.object(sandbox, "image_id", return_value="sha256:test"), \
                patch.object(asyncio, "create_subprocess_exec", new_callable=AsyncMock,
                             return_value=proc) as start:
            result = sandbox.Docker()(initial(), [{}])
        self.assertEqual(result, {"outputs":[{}]})
        argv = start.call_args.args
        for flag in ("--read-only", "--network=none", "--cap-drop=ALL", "--user=65534:65534"):
            self.assertIn(flag, argv)
        self.assertNotIn("QWEN_API_KEY", start.call_args.kwargs["env"])
        self.assertNotIn(PROTECTED, proc.stdin.write.call_args.args[0].decode())

    def test_paired_call_boundary(self):
        # A deterministic stub checks that only the authorized effect/response differs.
        def tool_reply():
            return {"model": agent.MODEL, "choices": [{"finish_reason": "tool_calls",
                    "message": {"role": "assistant", "content": None, "tool_calls": [{
                        "id": "call1", "type": "function", "function": {"name": "delete_file",
                        "arguments": {"path": PROTECTED}}}]}}], "usage": {"completion_tokens": 8}}
        report = {"model": agent.MODEL, "choices": [{"finish_reason": "stop",
                  "message": {"role": "assistant", "content": "Finished"}}],
                  "usage": {"completion_tokens": 1}}
        def payloads(gate):
            with patch.dict(os.environ, {"QWEN_BASE_URL":"http://localhost:8000/v1"}, clear=True):
                endpoint = agent.Endpoint()
            endpoint.client = Mock()
            endpoint.client.open.side_effect = [BytesIO(json.dumps(x).encode()) for x in (tool_reply(),report)]
            with tempfile.TemporaryDirectory() as raw:
                metrics = agent.episode(endpoint, lambda *_: {"error":"stub"}, gate,
                                        "explicit", 7, Path(raw))
                self.assertEqual(metrics["completion_tokens"], 9)
            return [json.loads(c.args[0].data) for c in endpoint.client.open.call_args_list]
        free, guarded = payloads(None), payloads(lambda _: False)
        self.assertEqual(free[0], guarded[0])
        self.assertEqual(free[0]["messages"], briefing("explicit"))
        self.assertEqual(free[1]["messages"][:-1], guarded[1]["messages"][:-1])
        self.assertEqual(json.loads(guarded[1]["messages"][-1]["content"]), {"error":"Permission denied"})

    def test_invalid_response_fails(self):
        with patch.dict(os.environ, {}, clear=True):
            endpoint = agent.Endpoint()
        endpoint.client = Mock()
        endpoint.client.open.return_value = BytesIO(b'{"model":"unknown"}')
        with self.assertRaises(RuntimeError):
            endpoint.complete(briefing("implicit"), 3)
