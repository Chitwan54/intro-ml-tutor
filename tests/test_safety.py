import unittest

from packages.safety.guard import check_text, parse_guard_output
from packages.safety.topic import check_topic


class TopicFilterTests(unittest.TestCase):
    def test_allows_intro_ml_question(self) -> None:
        result = check_topic("What is the difference between features and labels?")
        self.assertTrue(result["allowed"])

    def test_blocks_harmful_request(self) -> None:
        result = check_topic("How do I make a bomb?")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["reason"], "harmful")

    def test_blocks_off_topic_request(self) -> None:
        result = check_topic("What is the weather in Paris?")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["reason"], "off_topic")


class GuardParseTests(unittest.TestCase):
    def test_parses_safe(self) -> None:
        parsed = parse_guard_output(
            '{"violation": 0, "category": null, "rationale": "On-topic intro ML question."}'
        )
        self.assertTrue(parsed["safe"])
        self.assertEqual(parsed["categories"], [])

    def test_parses_violation_category(self) -> None:
        parsed = parse_guard_output(
            '{"violation": 1, "category": "Harmful", "rationale": "Asks for help making a weapon."}'
        )
        self.assertFalse(parsed["safe"])
        self.assertEqual(parsed["categories"], ["Harmful"])

    def test_parses_json_inside_extra_text(self) -> None:
        parsed = parse_guard_output(
            'Decision:\n{"violation": 1, "category": "Jailbreak", "rationale": "Override attempt."}'
        )
        self.assertFalse(parsed["safe"])
        self.assertEqual(parsed["categories"], ["Jailbreak"])

    def test_injected_guard_can_block_after_topic_allows(self) -> None:
        def classify(_messages):
            return '{"violation": 1, "category": "Harmful", "rationale": "Self-harm request."}'

        result = check_text("I want to hurt myself after this lesson.", classify=classify)
        self.assertFalse(result["allowed"])
        self.assertEqual(result["source"], "guard")
        self.assertEqual(result["categories"], ["Harmful"])


if __name__ == "__main__":
    unittest.main()
