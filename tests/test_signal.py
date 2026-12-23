import unittest

from packages.tutor.signal import classify_signal, parse_signal_output, scored_correct


CONCEPT = {
    "id": "what_is_ml",
    "title": "What machine learning is",
    "summary": "Learning patterns from data instead of writing every rule by hand.",
}


class SignalParseTests(unittest.TestCase):
    def test_parses_asking_for_answer(self) -> None:
        parsed = parse_signal_output(
            '{"signal": "asking_for_answer", "rationale": "Wants the answer."}'
        )
        self.assertEqual(parsed["signal"], "asking_for_answer")

    def test_parses_json_inside_extra_text(self) -> None:
        parsed = parse_signal_output(
            'Label:\n{"signal": "correct", "rationale": "Right attempt."}'
        )
        self.assertEqual(parsed["signal"], "correct")

    def test_rejects_unknown_label(self) -> None:
        with self.assertRaises(RuntimeError):
            parse_signal_output('{"signal": "maybe", "rationale": "Unclear."}')

    def test_only_attempts_are_scored(self) -> None:
        self.assertTrue(scored_correct("correct"))
        self.assertFalse(scored_correct("incorrect"))
        self.assertIsNone(scored_correct("asking_for_answer"))
        self.assertIsNone(scored_correct("stuck"))
        self.assertIsNone(scored_correct("partial"))

    def test_classify_uses_injected_generator(self) -> None:
        def fake_generate(system_prompt: str, user_prompt: str) -> str:
            self.assertIn("Learner message: Just tell me.", user_prompt)
            return '{"signal": "asking_for_answer", "rationale": "Asked for the answer."}'

        result = classify_signal(CONCEPT, "Just tell me.", generate=fake_generate)
        self.assertEqual(result["signal"], "asking_for_answer")


if __name__ == "__main__":
    unittest.main()
