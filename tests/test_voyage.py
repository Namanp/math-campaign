import contextlib
import importlib.util
import io
import pathlib
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("voyage", ROOT / "scripts/voyage.py")
voyage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(voyage)


class VoyageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.local = self.root / "campaign-local"

    def run_cli(self, command):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = voyage.main([command], self.root)
        return code, output.getvalue()

    def test_init_is_idempotent_and_preserves_notes(self):
        code, _ = self.run_cli("init")
        self.assertEqual(code, 0)
        self.assertEqual({p.name for p in self.local.iterdir()},
                         set(voyage.STARTER_NOTES))
        route = self.local / "route.md"
        route.write_text("My next proof\n", encoding="utf-8")
        journal = self.local / "training.md"
        journal.write_text("Independent attempt\n", encoding="utf-8")
        code, output = self.run_cli("init")
        self.assertEqual(code, 0)
        self.assertIn("Kept campaign-local/route.md", output)
        self.assertEqual(route.read_text(), "My next proof\n")
        self.assertEqual(journal.read_text(), "Independent attempt\n")

    def test_status_without_save_or_grade_changes(self):
        with patch.object(voyage.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run:
            code, output = self.run_cli("status")
        self.assertEqual(code, 0)
        self.assertIn("Default route", output)
        self.assertIn("Chapter 1", output)
        self.assertFalse(self.local.exists())
        self.assertEqual(run.call_args.args[0][-1], "review")

    def test_status_reads_saved_route_and_propagates_review_failure(self):
        self.run_cli("init")
        (self.local / "route.md").write_text("Current task: compactness")
        with patch.object(voyage.subprocess, "run", return_value=subprocess.CompletedProcess([], 2)):
            code, output = self.run_cli("status")
        self.assertEqual(code, 2)
        self.assertIn("Current task: compactness", output)

    def test_local_directory_symlink_refused(self):
        target = self.root / "elsewhere"
        target.mkdir()
        self.local.symlink_to(target, target_is_directory=True)
        with contextlib.redirect_stderr(io.StringIO()):
            code, _ = self.run_cli("init")
        self.assertEqual(code, 2)
        self.assertEqual(list(target.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
