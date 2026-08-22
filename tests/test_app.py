import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from policy_assistant.application import Application


class SkeletonTests(unittest.TestCase):
    def test_skeleton_returns_a_not_ready_contract(self):
        application = Application(Path(__file__).parents[1] / "data" / "policies.json")
        self.assertEqual(application.chat({"question": "What is the expense policy?"}, "employee")["action"], "not_ready")


if __name__ == "__main__":
    unittest.main()
