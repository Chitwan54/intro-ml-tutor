"""First curriculum slice: 10 intro-ML concepts and prerequisite edges.

The LLM teaches a concept. This file only names the map.
"""

from __future__ import annotations

CONCEPTS = [
    {
        "id": "what_is_ml",
        "title": "What machine learning is",
        "summary": "Learning patterns from data instead of writing every rule by hand.",
    },
    {
        "id": "data_and_labels",
        "title": "Data and labels",
        "summary": "Examples, features, and the target the model should predict.",
    },
    {
        "id": "features",
        "title": "Features",
        "summary": "The input columns a model uses to make a prediction.",
    },
    {
        "id": "train_test_split",
        "title": "Train/test split",
        "summary": "Hold out data so we can measure performance on unseen examples.",
    },
    {
        "id": "linear_regression",
        "title": "Linear regression",
        "summary": "Predict a number with a weighted sum of features.",
    },
    {
        "id": "classification",
        "title": "Classification",
        "summary": "Predict a category rather than a continuous number.",
    },
    {
        "id": "loss_functions",
        "title": "Loss functions",
        "summary": "A score that says how wrong the model's predictions are.",
    },
    {
        "id": "overfitting",
        "title": "Overfitting",
        "summary": "When a model memorizes training data and fails on new data.",
    },
    {
        "id": "precision_recall",
        "title": "Precision and recall",
        "summary": "Two ways to judge a classifier beyond plain accuracy.",
    },
    {
        "id": "decision_trees",
        "title": "Decision trees",
        "summary": "A model that splits data with a sequence of yes/no questions.",
    },
]

# (prerequisite_id, concept_id) means the first must be learned before the second.
PREREQUISITES = [
    ("what_is_ml", "data_and_labels"),
    ("data_and_labels", "features"),
    ("data_and_labels", "train_test_split"),
    ("features", "linear_regression"),
    ("train_test_split", "linear_regression"),
    ("features", "classification"),
    ("train_test_split", "classification"),
    ("linear_regression", "loss_functions"),
    ("train_test_split", "overfitting"),
    ("classification", "precision_recall"),
    ("classification", "decision_trees"),
    ("overfitting", "decision_trees"),
]
