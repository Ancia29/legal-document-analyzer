"""
evaluate.py
------------
Computes precision, recall, and F1-score for clause classification
against a small hand-labeled test set.

Why this file matters: without it, you have no number to put on your
resume. With it, you can honestly write:
"Achieved 85% F1-score in clause classification, validated against
a hand-labeled test set of N contracts."

HOW TO BUILD YOUR TEST SET:
1. Pick 20-30 paragraphs from real contracts (CUAD dataset works well).
2. Manually label each one with its correct clause type(s) in
   data/labeled_test_set.csv with columns: paragraph, true_labels
   (true_labels separated by semicolons, e.g. "Termination;Liability")
3. Run this script — it compares your model's predictions to your labels.
"""

import csv
from sklearn.metrics import precision_score, recall_score, f1_score
from clause_extractor import classify_clause

ALL_LABELS = ["Termination", "Indemnity", "Confidentiality", "Payment", "Liability", "Governing Law"]


def load_labeled_test_set(csv_path: str) -> list:
    rows = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            true_labels = [l.strip() for l in row["true_labels"].split(";") if l.strip()]
            rows.append({"paragraph": row["paragraph"], "true_labels": true_labels})
    return rows


def to_binary_vector(labels: list) -> list:
    """Converts a list of label names into a 0/1 vector aligned to ALL_LABELS."""
    return [1 if label in labels else 0 for label in ALL_LABELS]


def evaluate(csv_path: str):
    test_set = load_labeled_test_set(csv_path)

    y_true, y_pred = [], []
    for row in test_set:
        predicted = classify_clause(row["paragraph"])
        y_true.append(to_binary_vector(row["true_labels"]))
        y_pred.append(to_binary_vector(predicted))

    precision = precision_score(y_true, y_pred, average="micro", zero_division=0)
    recall = recall_score(y_true, y_pred, average="micro", zero_division=0)
    f1 = f1_score(y_true, y_pred, average="micro", zero_division=0)

    print(f"Tested on {len(test_set)} labeled paragraphs")
    print(f"Precision: {precision:.2f}")
    print(f"Recall:    {recall:.2f}")
    print(f"F1-score:  {f1:.2f}")
    return precision, recall, f1


if __name__ == "__main__":
    evaluate("../data/labeled_test_set.csv")
