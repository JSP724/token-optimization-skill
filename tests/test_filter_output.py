import subprocess
import sys
import unittest
from pathlib import Path


_BASE = Path(__file__).parents[1]
_CANDIDATES = (
    _BASE / "scripts" / "filter_output.py",
    _BASE / "skills" / "token-optimization" / "scripts" / "filter_output.py",
)
SCRIPT = next(path for path in _CANDIDATES if path.is_file())


def run(text, *args, check=True):
    return subprocess.run(
        [sys.executable, "-B", str(SCRIPT), *args],
        input=text,
        text=True,
        capture_output=True,
        check=check,
    )


class FilterOutputTests(unittest.TestCase):
    def test_supported_profiles_and_legacy_alias(self):
        for profile in ("lite", "balanced", "ultra", "diagnostic", "compact"):
            with self.subTest(profile=profile):
                result = run("ok\n", "--profile", profile)
                self.assertEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "ok\n")

    def test_dedupes_and_strips_ansi(self):
        result = run("\x1b[31mOK\x1b[0m\nOK\n\nerror: bad\n", "--dedupe")
        self.assertEqual(result.stdout.splitlines(), ["OK", "error: bad"])

    def test_error_has_priority_over_head_with_small_budget(self):
        text = "\n".join([f"noise {i}" for i in range(30)] + ["ERROR: keep this"] + ["tail"])
        result = run(text, "--max-lines", "2", "--head", "20", "--tail", "1")
        self.assertIn("ERROR: keep this", result.stdout)
        self.assertIn("omitted", result.stdout)

    def test_summary_counts_lines_removed_by_dedupe(self):
        result = run("same\nsame\nsame\nother\n", "--dedupe", "--summary")
        self.assertIn("3x same", result.stdout)

    def test_redacts_common_secrets_by_default(self):
        secret = "sk-abcdefghijklmnopqrstuvwxyz123456"
        result = run(f"token={secret}\nAuthorization: Bearer {secret}\n")
        self.assertNotIn(secret, result.stdout)
        self.assertIn("[REDACTED]", result.stdout)

    def test_no_redact_escape_hatch(self):
        secret = "sk-abcdefghijklmnopqrstuvwxyz123456"
        result = run(f"{secret}\n", "--no-redact")
        self.assertIn(secret, result.stdout)

    def test_rejects_invalid_keep_regex(self):
        result = run("data\n", "--keep", "[", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid --keep regex", result.stderr)

    def test_output_limits_include_omission_marker_and_summary(self):
        text = "\n".join([f"WARNING repeated {i}" for i in range(12)] + ["same", "same"])
        result = run(
            text,
            "--max-lines", "3",
            "--max-chars", "40",
            "--head", "0",
            "--tail", "0",
            "--summary",
        )
        output_lines = result.stdout.rstrip("\n").splitlines()
        self.assertLessEqual(len(output_lines), 3)
        self.assertLessEqual(len("\n".join(output_lines)), 40)
        self.assertTrue(any("WARNING" in line for line in output_lines))

    def test_one_character_budget_is_hard_bounded(self):
        result = run("ERROR very long diagnostic\n", "--max-lines", "1", "--max-chars", "1")
        self.assertLessEqual(len(result.stdout.rstrip("\n")), 1)

    def test_long_important_line_is_retained_and_truncated(self):
        result = run(
            "ERROR " + ("x" * 200) + "\n",
            "--max-lines", "4",
            "--max-chars", "40",
            "--head", "0",
            "--tail", "0",
        )
        self.assertIn("ERROR", result.stdout)
        self.assertIn("truncated", result.stdout)
        self.assertLessEqual(len(result.stdout.rstrip("\n")), 40)

    def test_run_mode_preserves_child_exit_code_and_filters_output(self):
        result = run(
            "",
            "--max-lines", "3",
            "--max-chars", "80",
            "--head", "0",
            "--tail", "0",
            "--run", sys.executable, "-c",
            "import sys; print('ERROR child failed'); sys.exit(7)",
            check=False,
        )
        self.assertEqual(result.returncode, 7)
        self.assertIn("ERROR child failed", result.stdout)


if __name__ == "__main__":
    unittest.main()

