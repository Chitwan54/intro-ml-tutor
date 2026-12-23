import unittest

from packages.memory.db import connect
from packages.memory.store import (
    create_learner,
    end_session,
    init_schema,
    list_semantic_facts,
    load_learner_context,
    promote_semantic_memory,
    record_turn,
    start_session,
)


class SessionMemoryTests(unittest.TestCase):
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
        create_learner("learner_ada", "Ada")

    def test_semantic_preference_promotes_after_repeated_asks(self) -> None:
        session_id = start_session("learner_ada")
        for _ in range(2):
            record_turn(
                learner_id="learner_ada",
                concept_id="what_is_ml",
                learner_message="Just tell me.",
                tutor_reply="What changes when a program learns from examples?",
                signal="asking_for_answer",
                correct=False,
                update_bkt=False,
                session_id=session_id,
            )
        facts = promote_semantic_memory("learner_ada")
        self.assertEqual(facts[0]["kind"], "preference")
        self.assertIn("asks for the answer", facts[0]["summary"])

    def test_new_session_loads_summary_and_last_session_turns(self) -> None:
        first = start_session("learner_ada")
        record_turn(
            learner_id="learner_ada",
            concept_id="what_is_ml",
            learner_message="Just tell me.",
            tutor_reply="What does the program look at?",
            signal="asking_for_answer",
            correct=False,
            update_bkt=False,
            session_id=first,
        )
        record_turn(
            learner_id="learner_ada",
            concept_id="what_is_ml",
            learner_message="Please just give the definition.",
            tutor_reply="Is it following rules you wrote, or patterns from data?",
            signal="asking_for_answer",
            correct=False,
            update_bkt=False,
            session_id=first,
        )
        promote_semantic_memory("learner_ada")
        end_session(first)

        start_session("learner_ada")
        context = load_learner_context("learner_ada", "what_is_ml")
        self.assertTrue(context["semantic_facts"])
        self.assertEqual(len(context["last_session_turns"]), 2)
        self.assertEqual(list_semantic_facts("learner_ada")[0]["kind"], "preference")


if __name__ == "__main__":
    unittest.main()
