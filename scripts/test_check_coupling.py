import unittest

from check_coupling import gate


class GateTest(unittest.TestCase):
    def test_requires_an_a_as_soon_as_the_tool_can_give_one(self):
        self.assertEqual(gate(10), ["--min-grade=A"])

    def test_small_workspaces_must_have_no_notable_issues(self):
        self.assertEqual(gate(9), ["--min-grade=B", "--fail-on=medium"])


if __name__ == "__main__":
    unittest.main()
