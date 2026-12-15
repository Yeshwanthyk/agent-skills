"""The example command returns one parsable section and no renderer code."""
import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "viz.py"


class ExampleTests(unittest.TestCase):
    def test_one_view(self):
        graphs = "flow seq states ranked stack sankey".split()
        charts = "timing gantt hist retries stock waits causes board tree diff".split()
        with tempfile.TemporaryDirectory() as directory:
            src = pathlib.Path(directory) / "one.viz"
            for view in graphs + charts:
                with self.subTest(view=view):
                    output = subprocess.check_output([sys.executable, SCRIPT, "example", view], text=True)
                    self.assertEqual(sum(s.startswith("== ") for s in output.splitlines()), 1)
                    self.assertNotIn("<script", output)
                    src.write_text(output)
                    report = subprocess.check_output([sys.executable, SCRIPT, "check", src], text=True)
                    if view in graphs:
                        self.assertIn(f"({view})", report)
                    else:
                        self.assertTrue(output.startswith("== " + view + " "), output)

    def test_quick_start_stays_compact(self):
        skill = SCRIPT.parents[1] / "SKILL.md"
        data = skill.read_text().split("```text\n", 1)[1].split("```", 1)[0]
        with tempfile.TemporaryDirectory() as directory:
            src = pathlib.Path(directory) / "save.viz"
            src.write_text(data)
            report = subprocess.check_output([sys.executable, SCRIPT, "check", src], text=True)
            self.assertIn("4 nodes, 3 edges, 2 paths", report)
            page = subprocess.check_output([sys.executable, SCRIPT, "t3", src], text=True)
            self.assertIn(data, page)
            self.assertIn('<script src="https://', page)
            self.assertNotIn("<script>", page)

    def test_unknown_view(self):
        p = subprocess.run([sys.executable, SCRIPT, "example", "missing"], capture_output=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertFalse(p.stdout)


if __name__ == "__main__":
    unittest.main()
