"""Offline controls for mode trials. No harness starts here."""
import json
import tempfile
import unittest
from pathlib import Path

from .skilleval.events import PARSERS
from .skilleval.grade import grade
from .skilleval.run import REPO, load_cases, prepare_mode, stage


class Continuity(unittest.TestCase):
    def test_staged_modes(self):
        source = REPO / "skills"
        original = (source / "yesh-router/SKILL.md").read_text()
        with tempfile.TemporaryDirectory() as temp:
            ws = Path(temp) / "repo"
            root = stage(load_cases(only=["keep-direct"])[0], source, ws)
            self.assertEqual(prepare_mode("plain", root), "")
            self.assertIn(str(root / "yesh-router/playbooks/resume.md"), prepare_mode("preload", root))
            self.assertEqual(prepare_mode("native", root), "")
            self.assertIn("disable-model-invocation: true", (root / "yesh-router/SKILL.md").read_text())
            self.assertEqual((root / "how/SKILL.md").read_text(), (source / "how/SKILL.md").read_text())
            pointer = prepare_mode("minimal", root)
            self.assertIn(str(root.relative_to(ws) / "yesh-router/SKILL.md"), pointer)
            for entry in root.glob("*/SKILL.md"):
                front, body = entry.read_text().split("\n---\n", 1)
                self.assertEqual(front.count("disable-model-invocation: true"), 1)
                self.assertEqual(body, (source / entry.relative_to(root)).read_text().split("\n---\n", 1)[1])
        self.assertEqual(original, (source / "yesh-router/SKILL.md").read_text())

    def test_tool_evidence_and_usage(self):
        sample = "# Explain the number\norder_total: 176.2 ms"
        checks = {"observed": ["# Explain the number", "176.2 ms"]}
        claude = {"type": "result", "result": sample, "usage": {
            "input_tokens": 12, "cache_read_input_tokens": 42, "cache_creation_input_tokens": 3, "output_tokens": 7}}
        pi = {"type": "message_end", "message": {"role": "assistant", "content": [{"type": "text", "text": sample}],
              "usage": {"input": 6, "cacheRead": 21, "cacheWrite": 1, "output": 3}}}
        for host, events, result, expected in [
            ("claude", [claude], {"type": "user", "message": {"content": [
                {"type": "tool_result", "content": sample}]}}, (12, 42, 3, 7)),
            ("pi", [pi, pi], {"type": "tool_execution_end", "result": {
                "content": [{"type": "text", "text": sample}]}}, (12, 42, 2, 6)),
        ]:
            with self.subTest(host=host):
                stream = "\n".join(map(json.dumps, events))
                claims = PARSERS[host](stream, set())
                self.assertFalse(grade(claims, checks, "plain")[0].passed)
                actual = PARSERS[host](json.dumps(result) + "\n" + stream, set())
                self.assertTrue(grade(actual, checks, "plain")[0].passed)
                fields = ("input_tokens", "cache_read_tokens", "cache_write_tokens", "output_tokens")
                self.assertEqual(tuple(actual.metrics[k] for k in fields), expected)
