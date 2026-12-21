import unittest

from packages.learner.bkt import DEFAULT_PARAMS, update_mastery


class BKTUpdateTests(unittest.TestCase):
    def test_hand_calculated_three_turn_sequence(self) -> None:
        mastery = DEFAULT_PARAMS.initial_mastery
        self.assertAlmostEqual(mastery, 0.10, places=4)

        turn1 = update_mastery(mastery, correct=True)
        self.assertAlmostEqual(turn1.p_observation, 0.2700, places=4)
        self.assertAlmostEqual(turn1.posterior, 0.3333, places=4)
        self.assertAlmostEqual(turn1.mastery, 0.4333, places=4)

        turn2 = update_mastery(turn1.mastery, correct=False)
        self.assertAlmostEqual(turn2.p_observation, 0.4967, places=4)
        self.assertAlmostEqual(turn2.posterior, 0.0872, places=4)
        self.assertAlmostEqual(turn2.mastery, 0.2242, places=4)

        turn3 = update_mastery(turn2.mastery, correct=True)
        self.assertAlmostEqual(turn3.p_observation, 0.3569, places=4)
        self.assertAlmostEqual(turn3.posterior, 0.5653, places=4)
        self.assertAlmostEqual(turn3.mastery, 0.6305, places=4)

    def test_correct_answer_raises_mastery(self) -> None:
        update = update_mastery(0.10, correct=True)
        self.assertGreater(update.mastery, 0.10)

    def test_incorrect_answer_lowers_mastery_from_midpoint(self) -> None:
        update = update_mastery(0.4333, correct=False)
        self.assertLess(update.posterior, 0.4333)

    def test_rejects_out_of_range_mastery(self) -> None:
        with self.assertRaises(ValueError):
            update_mastery(1.2, correct=True)


if __name__ == "__main__":
    unittest.main()
