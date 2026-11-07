import unittest

from evaluate_retrieval import get_result_ids, compare_references, compare_top_three


class EvaluationTests(unittest.TestCase):
    def test_get_result_ids_preserves_order(self):
        results = [
            {"chunk_id": "arrays.md::2", "score": 1},
            {"chunk_id": "linked_lists.md::1", "score": 8},
        ]
        actual = get_result_ids(results)
        expected = ["arrays.md::2", "linked_lists.md::1"]

        self.assertEqual(actual, expected)

    def test_compare_references_separates_found_and_missing(self):
        reference_ids = [
            "arrays.md::1",
            "arrays.md::2",
            "linked_lists.md::2",
        ]

        retrieved_ids = [
            "arrays.md::2",
            "linked_lists.md::1",
        ]

        actual = compare_references(reference_ids, retrieved_ids)
        expected = {
            "found": ["arrays.md::2"],
            "missing": ["arrays.md::1", "linked_lists.md::2"],
        }
        self.assertEqual(actual, expected)

    def test_compare_top_three_excludes_fourth_result(self):
        ranked_results = [
            {"chunk_id": "demo.md::0", "score": 4},
            {"chunk_id": "demo.md::1", "score": 3},
            {"chunk_id": "demo.md::2", "score": 2},
            {"chunk_id": "demo.md::3", "score": 1},
        ]

        reference_ids = ["demo.md::2", "demo.md::3"]
        actual = compare_top_three(reference_ids, ranked_results)
        expected = {"found": ["demo.md::2"], "missing": ["demo.md::3"]}
        self.assertEqual(actual, expected)
