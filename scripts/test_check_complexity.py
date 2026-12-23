import contextlib
import io
import json
import pathlib
import tempfile
import unittest

from check_complexity import MAX_CYCLOMATIC, main


def space(kind, complexity, *children):
    return {
        "kind": kind,
        "name": kind,
        "start_line": 1,
        "metrics": {"cyclomatic": {"sum": float(complexity)}},
        "spaces": list(children),
    }


class CheckComplexityTest(unittest.TestCase):
    def exit_code(self, *spaces):
        with tempfile.TemporaryDirectory() as root:
            for i, node in enumerate(spaces):
                (pathlib.Path(root) / f"{i}.json").write_text(json.dumps(node))
            with self.assertRaises(SystemExit) as raised, contextlib.redirect_stdout(io.StringIO()):
                main(root)
        return raised.exception.code

    def test_enforces_the_limit(self):
        self.assertEqual(self.exit_code(space("function", MAX_CYCLOMATIC)), 0)
        self.assertEqual(self.exit_code(space("function", MAX_CYCLOMATIC + 1)), 1)

    def test_scores_closures_separately(self):
        nested = space("function", MAX_CYCLOMATIC + 5, space("closure", 10))
        self.assertEqual(self.exit_code(nested), 0)

    def test_an_empty_report_is_not_a_pass(self):
        self.assertTrue(self.exit_code())


if __name__ == "__main__":
    unittest.main()
