"""Run with: python3 -m unittest -v test_suggest.py"""
import contextlib
import io
import unittest
import suggest


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = suggest.main(list(argv))
        except SystemExit as e:
            code = e.code
    return code, out.getvalue(), err.getvalue()


class SuggestTests(unittest.TestCase):
    def test_typo_pdw_suggests_pwd(self):
        code, out, _ = run("pdw")
        self.assertEqual(code, 0)
        self.assertIn("pwd", out)
        self.assertIn("print working directory", out)

    def test_swapped_letters_sl(self):
        self.assertEqual(suggest.find_matches("sl")[0], "ls")

    def test_close_spelling(self):
        self.assertEqual(suggest.find_matches("gerp")[0], "grep")

    def test_valid_command_confirmed(self):
        code, out, _ = run("pwd")
        self.assertEqual(code, 0)
        self.assertIn("correct command", out)

    def test_nonsense_returns_1(self):
        code, _, err = run("qqqzzzxxx")
        self.assertEqual(code, 1)
        self.assertIn("nothing is close", err)

    def test_list_shows_definitions(self):
        code, out, _ = run("--list")
        self.assertEqual(code, 0)
        self.assertIn("pwd", out)
        self.assertIn("make directory", out)

    def test_search_by_meaning(self):
        code, out, _ = run("--search", "folder")
        self.assertEqual(code, 0)
        self.assertIn("mkdir", out)

    def test_no_arguments_is_usage_error(self):
        code, _, _ = run()
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
