import unittest

from packages.memory.db import connect
from packages.memory.store import create_learner, get_mastery, init_schema, list_turns, record_turn


class LearnerStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        init_schema()

    def setUp(self) -> None:
        with connect() as conn:
            conn.execute("DELETE FROM episodic_turns")
            conn.execute("DELETE FROM semantic_facts")
            conn.execute("DELETE FROM sessions")
            conn.execute("DELETE FROM mastery")
            conn.execute("DELETE FROM learners")
            conn.commit()

    def test_correct_turn_persists_bkt_mastery(self) -> None:
        create_learner("learner_ada", "Ada")
        result = record_turn(
            learner_id="learner_ada",
            concept_id="train_test_split",
            learner_message="We hold out a test set.",
            tutor_reply="Why keep it unused until the end?",
            signal="correct",
            correct=True,
        )
        self.assertAlmostEqual(result["prior"], 0.10, places=4)
        self.assertAlmostEqual(result["p_observation"], 0.2700, places=4)
        self.assertAlmostEqual(result["posterior"], 0.3333, places=4)
        self.assertAlmostEqual(result["mastery"], 0.4333, places=4)
        self.assertAlmostEqual(get_mastery("learner_ada", "train_test_split"), 0.4333, places=4)
        self.assertEqual(len(list_turns("learner_ada")), 1)

    def test_turns_are_scoped_by_learner_id(self) -> None:
        create_learner("learner_ada", "Ada")
        create_learner("learner_alan", "Alan")
        record_turn(
            learner_id="learner_ada",
            concept_id="train_test_split",
            learner_message="Ada answer",
            tutor_reply="Ada follow-up",
            signal="correct",
            correct=True,
        )
        self.assertEqual(len(list_turns("learner_ada")), 1)
        self.assertEqual(list_turns("learner_alan"), [])
        self.assertAlmostEqual(get_mastery("learner_alan", "train_test_split"), 0.10, places=4)


if __name__ == "__main__":
    unittest.main()
