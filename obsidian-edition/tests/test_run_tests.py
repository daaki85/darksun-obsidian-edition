"""The checks' own test runner (.github/scripts/run_tests.py): no test file left out of the parts, a short run told."""
import contextlib
import importlib.util
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / ".github" / "scripts" / "run_tests.py"


@unittest.skipUnless(SCRIPT.is_file(), "the repository's .github folder isn't here")
class RunTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("run_tests", SCRIPT)
        self.runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.runner)

    def total(self, *found):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            for n, (files, skipped) in enumerate(found):
                Path(folder, f"{n}.json").write_text(json.dumps({"files": files, "ran": 1, "skipped": skipped}))
            return self.runner.total(folder, 2)

    def test_each_file_is_in_one_part(self):
        files = self.runner.test_files()
        self.assertIn(Path(__file__).name, files)
        for count in (1, 3, 7):
            with self.subTest(count=count):
                self.assertEqual(sorted(sum(self.runner.parts(files, count), [])), files)

    def test_the_total_refuses_a_missing_part_a_double_one_and_skipped_games(self):
        one, two = self.runner.parts(self.runner.test_files(), 2)
        self.assertFalse(self.total((one, 1), (two, 1)))
        self.assertTrue(self.total((one, 0)))
        self.assertTrue(self.total((one, 0), (two, 0), (two, 0)))
        self.assertTrue(self.total((one, 2), (two, 1)))
        self.assertTrue(self.total())

    @unittest.skipUnless(shutil.which("Xvfb"), "needs Xvfb")
    def test_each_file_running_has_a_screen_for_itself(self):
        """One window took the keyboard from another file's (test_viewer_settings, test_viewer_large_text)."""
        with self.runner.screens(2) as free:
            one, two = free.get(), free.get()
        self.assertRegex(one["DISPLAY"], r"^:\d+$")
        self.assertRegex(two["DISPLAY"], r"^:\d+$")
        self.assertNotEqual(one["DISPLAY"], two["DISPLAY"])

    def test_a_failing_file_fails_the_run(self):
        results = {"a": ("a", True, 3, 0, 0.0, ""), "b": ("b", False, 1, 0, 0.0, "why")}
        self.runner.run_file = results.get
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            self.assertFalse(self.runner.run(["a"], 1, None))
            self.assertTrue(self.runner.run(["a", "b"], 2, None))
        self.assertIn("FAILED: b", said.getvalue())
        self.assertIn("why", said.getvalue())


if __name__ == "__main__":
    unittest.main()
