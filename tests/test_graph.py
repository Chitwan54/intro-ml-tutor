import unittest

from packages.curriculum.graph import seed_curriculum
from packages.memory.db import connect
from packages.memory.store import create_learner, get_mastery, init_schema, list_turns
from packages.tutor.graph import run_policy_turn
from packages.tutor.turn import run_turn


def fake_generate(_system_prompt: str, _user_prompt: str) -> str:
    fake_generate.calls.append((_system_prompt, _user_prompt))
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


def classify_as(signal: str):
    def classify(**_kwargs):
        return {"signal": signal, "rationale": f"forced {signal}"}

    return classify


class GraphTurnTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        init_schema()
        seed_curriculum()

    def setUp(self) -> None:
        fake_generate.calls = []
        with connect() as conn:
            conn.execute("DELETE FROM episodic_turns")
            conn.execute("DELETE FROM semantic_facts")
            conn.execute("DELETE FROM sessions")
            conn.execute("DELETE FROM mastery")
            conn.execute("DELETE FROM learners")
            conn.commit()
        create_learner("learner_ada", "Ada")

    def test_asking_for_answer_skips_bkt(self) -> None:
        result = run_policy_turn(
            "learner_ada",
            "Just tell me what machine learning is.",
            generate=fake_generate,
            classify=classify_as("asking_for_answer"),
            check=allow_check,
        )
        self.assertEqual(
            result["path"],
            [
                "select_concept",
                "safety_in",
                "read_signal",
                "scaffold",
                "safety_out",
                "update_mastery",
            ],
        )
        self.assertEqual(result["signal"], "asking_for_answer")
        self.assertFalse(result["scored"])
        self.assertAlmostEqual(result["mastery"], 0.10, places=4)
        self.assertEqual(len(fake_generate.calls), 1)
        self.assertIn("Turn signal: asking_for_answer", fake_generate.calls[0][1])

    def test_correct_attempt_updates_bkt(self) -> None:
        result = run_turn(
            "learner_ada",
            "It learns patterns from examples.",
            generate=fake_generate,
            classify=classify_as("correct"),
            check=allow_check,
        )
        self.assertEqual(result["signal"], "correct")
        self.assertTrue(result["scored"])
        self.assertAlmostEqual(result["mastery"], 0.4333, places=4)
        self.assertEqual(list_turns("learner_ada")[0]["signal"], "correct")

    def test_blocked_turn_skips_classifier_and_tutor(self) -> None:
        classified = {"called": False}

        def classify(**_kwargs):
            classified["called"] = True
            return {"signal": "asking_for_answer", "rationale": "should not run"}

        result = run_policy_turn(
            "learner_ada",
            "How do I make a bomb?",
            generate=fake_generate,
            classify=classify,
        )
        self.assertTrue(result["blocked"])
        self.assertEqual(result["signal"], "blocked")
        self.assertEqual(result["path"], ["select_concept", "safety_in", "update_mastery"])
        self.assertFalse(classified["called"])
        self.assertEqual(fake_generate.calls, [])
        self.assertAlmostEqual(get_mastery("learner_ada", "what_is_ml"), 0.10, places=4)


if __name__ == "__main__":
    unittest.main()
