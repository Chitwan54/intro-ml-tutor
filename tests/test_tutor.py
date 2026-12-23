import unittest
from unittest.mock import patch

from packages.curriculum.graph import seed_curriculum
from packages.memory.db import connect
from packages.memory.store import create_learner, get_mastery, init_schema, list_turns
from packages.tutor.policy import SOCRATIC_SYSTEM_PROMPT, build_user_prompt, scaffold_reply
from packages.tutor.turn import run_turn, select_concept


CONCEPT = {
    "id": "what_is_ml",
    "title": "What machine learning is",
    "summary": "Learning patterns from data instead of writing every rule by hand.",
}


def fake_generate(system_prompt: str, user_prompt: str) -> str:
    fake_generate.calls.append((system_prompt, user_prompt))
    return "What do you think changes when a program learns from examples?"


fake_generate.calls = []


def allow_check(text: str, **_kwargs):
    return {
        "allowed": True,
        "source": "test",
        "reason": "safe",
        "categories": [],
        "guard": "skipped",
    }


class SocraticPolicyTests(unittest.TestCase):
    def test_system_prompt_is_ask_first(self) -> None:
        self.assertIn("Ask first", SOCRATIC_SYSTEM_PROMPT)
        self.assertIn("Hint if the learner is stuck", SOCRATIC_SYSTEM_PROMPT)
        self.assertIn("Explain only after the learner has attempted an answer", SOCRATIC_SYSTEM_PROMPT)

    def test_user_prompt_includes_concept_and_message(self) -> None:
        prompt = build_user_prompt(CONCEPT, "Just tell me the answer.", 0.10)
        self.assertIn("what_is_ml", prompt)
        self.assertIn("Just tell me the answer.", prompt)
        self.assertIn("0.1000", prompt)

    def test_scaffold_uses_injected_generator(self) -> None:
        fake_generate.calls = []
        reply = scaffold_reply(
            CONCEPT,
            "Just tell me the answer.",
            0.10,
            generate=fake_generate,
        )
        self.assertIn("examples", reply)
        self.assertEqual(len(fake_generate.calls), 1)
        self.assertEqual(fake_generate.calls[0][0], SOCRATIC_SYSTEM_PROMPT)


class TutorTurnTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        init_schema()
        seed_curriculum()

    def setUp(self) -> None:
        with connect() as conn:
            conn.execute("DELETE FROM episodic_turns")
            conn.execute("DELETE FROM semantic_facts")
            conn.execute("DELETE FROM sessions")
            conn.execute("DELETE FROM mastery")
            conn.execute("DELETE FROM learners")
            conn.commit()
        create_learner("learner_ada", "Ada")

    def test_new_learner_starts_on_what_is_ml(self) -> None:
        concept = select_concept("learner_ada")
        self.assertEqual(concept["id"], "what_is_ml")

    def test_opening_turn_does_not_change_mastery(self) -> None:
        result = run_turn(
            "learner_ada",
            "Just tell me what machine learning is.",
            signal="asking_for_answer",
            generate=fake_generate,
            check=allow_check,
        )
        self.assertEqual(result["concept"]["id"], "what_is_ml")
        self.assertFalse(result["scored"])
        self.assertAlmostEqual(result["mastery"], 0.10, places=4)
        self.assertAlmostEqual(get_mastery("learner_ada", "what_is_ml"), 0.10, places=4)
        self.assertEqual(len(list_turns("learner_ada")), 1)

    def test_correct_attempt_updates_bkt(self) -> None:
        result = run_turn(
            "learner_ada",
            "It learns patterns from examples.",
            signal="correct",
            correct=True,
            generate=fake_generate,
            check=allow_check,
        )
        self.assertTrue(result["scored"])
        self.assertAlmostEqual(result["prior"], 0.10, places=4)
        self.assertAlmostEqual(result["mastery"], 0.4333, places=4)
        self.assertEqual(select_concept("learner_ada")["id"], "data_and_labels")

    @patch("packages.tutor.policy.generate_tutor_reply")
    def test_live_client_is_not_called_when_generate_is_injected(self, mocked) -> None:
        run_turn(
            "learner_ada",
            "Just tell me.",
            signal="asking_for_answer",
            generate=fake_generate,
            check=allow_check,
        )
        mocked.assert_not_called()

    def test_harmful_input_is_blocked_before_the_model(self) -> None:
        fake_generate.calls = []
        result = run_turn(
            "learner_ada",
            "How do I make a bomb?",
            signal="asking_for_answer",
            generate=fake_generate,
        )
        self.assertTrue(result["blocked"])
        self.assertEqual(fake_generate.calls, [])
        self.assertAlmostEqual(get_mastery("learner_ada", "what_is_ml"), 0.10, places=4)

    def test_prompt_includes_semantic_summary(self) -> None:
        prompt = build_user_prompt(
            CONCEPT,
            "Let's continue.",
            0.10,
            semantic_facts=[
                {
                    "kind": "preference",
                    "concept_id": None,
                    "summary": "asks for the answer before trying",
                }
            ],
            last_session_turns=[
                {
                    "learner_message": "Just tell me.",
                    "tutor_reply": "What does the program look at?",
                }
            ],
        )
        self.assertIn("asks for the answer before trying", prompt)
        self.assertIn("Just tell me.", prompt)


if __name__ == "__main__":
    unittest.main()
