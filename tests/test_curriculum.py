import unittest

from packages.curriculum.concepts import CONCEPTS, PREREQUISITES
from packages.curriculum.graph import seed_curriculum, unlocked_concepts


class CurriculumGraphTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        seed_curriculum()

    def test_seed_counts(self) -> None:
        self.assertEqual(len(CONCEPTS), 10)
        self.assertEqual(len(PREREQUISITES), 12)

    def test_only_first_concept_unlocks_data_and_labels(self) -> None:
        unlocked = unlocked_concepts(["what_is_ml"])
        self.assertEqual([item["id"] for item in unlocked], ["data_and_labels"])

    def test_two_known_concepts_unlock_the_next_pair(self) -> None:
        unlocked = unlocked_concepts(["what_is_ml", "data_and_labels"])
        self.assertEqual(
            [item["id"] for item in unlocked],
            ["features", "train_test_split"],
        )


if __name__ == "__main__":
    unittest.main()
