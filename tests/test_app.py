import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from app import APPLICATION, answer


class GroundedRetrievalTests(unittest.TestCase):
    def test_answer_has_a_policy_citation(self):
        result = answer("What should I do if I suspect a phishing email?")
        self.assertEqual(result["citations"][0]["policy"], "Information Security Policy")
        self.assertIn("Security Operations", result["answer"])

    def test_role_filter_blocks_finance_policy_for_security_role(self):
        result = APPLICATION.chat(
            {"question": "What is the receipt requirement?", "retrieval_mode": "local_rag"},
            "security",
        )
        self.assertEqual(result["action"], "escalate")

    def test_non_genai_search_is_selectable(self):
        result = APPLICATION.chat(
            {"question": "What should I do if I suspect phishing?", "retrieval_mode": "non_genai_search"},
            "employee",
        )
        self.assertEqual(result["tool_trace"][0]["tool"], "non_genai_search")


if __name__ == "__main__":
    unittest.main()
