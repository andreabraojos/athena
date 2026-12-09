import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import evaluate_retrieval

from evaluate_retrieval import (
    get_result_ids,
    compare_references,
    compare_top_three,
    evaluate_case,
    evaluate_cases,
)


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

    def test_evaluate_case_finds_reference(self):
        case = {
            "case_id": "TEST01",
            "question": "stack lifo",
            "reference_ids": ["demo.md::1"],
        }
        chunks = [
            {"chunk_id": "demo.md::0", "text": "queue fifo"},
            {"chunk_id": "demo.md::1", "text": "stack lifo"},
        ]

        expected = {
            "case_id": "TEST01",
            "question": "stack lifo",
            "top_results": [
                {"chunk_id": "demo.md::1", "score": 2},
                {"chunk_id": "demo.md::0", "score": 0},
            ],
            "comparison": {
                "found": ["demo.md::1"],
                "missing": [],
            },
        }

        actual = evaluate_case(case, chunks)

        self.assertEqual(actual, expected)

    def test_evaluate_case_reports_partial_references(self):

        case = {
            "case_id": "TEST02",
            "question": "stack lifo push",
            "reference_ids": ["demo.md::0", "demo.md::3"],
        }
        chunks = [
            {"chunk_id": "demo.md::0", "text": "stack lifo push"},
            {"chunk_id": "demo.md::1", "text": "stack lifo"},
            {"chunk_id": "demo.md::2", "text": "stack"},
            {"chunk_id": "demo.md::3", "text": "queue fifo"},
        ]

        expected = {
            "case_id": "TEST02",
            "question": "stack lifo push",
            "top_results": [
                {"chunk_id": "demo.md::0", "score": 3},
                {"chunk_id": "demo.md::1", "score": 2},
                {"chunk_id": "demo.md::2", "score": 1},
            ],
            "comparison": {
                "found": ["demo.md::0"],
                "missing": ["demo.md::3"],
            },
        }

        actual = evaluate_case(case, chunks)

        self.assertEqual(actual, expected)

    def test_evaluate_case_reports_all_references_missing(self):

        case = {
            "case_id": "TEST03",
            "question": "stack lifo push",
            "reference_ids": ["demo.md::3"],
        }
        chunks = [
            {"chunk_id": "demo.md::0", "text": "stack lifo push"},
            {"chunk_id": "demo.md::1", "text": "stack lifo"},
            {"chunk_id": "demo.md::2", "text": "stack"},
            {"chunk_id": "demo.md::3", "text": "queue fifo"},
        ]

        expected = {
            "case_id": "TEST03",
            "question": "stack lifo push",
            "top_results": [
                {"chunk_id": "demo.md::0", "score": 3},
                {"chunk_id": "demo.md::1", "score": 2},
                {"chunk_id": "demo.md::2", "score": 1},
            ],
            "comparison": {
                "found": [],
                "missing": ["demo.md::3"],
            },
        }

        actual = evaluate_case(case, chunks)

        self.assertEqual(actual, expected)

    def test_evaluate_case_without_references_skips_comparison(self):
        case = {
            "case_id": "Q05",
            "question": "¿Cómo implemento Dijkstra?",
            "reference_ids": [],
        }
        chunks = [
            {"chunk_id": "demo.md::0", "text": "stack lifo"},
            {"chunk_id": "demo.md::1", "text": "queue fifo"},
        ]

        actual = evaluate_case(case, chunks)

        self.assertIsNone(actual["comparison"])

        expected_top_results = [
            {"chunk_id": "demo.md::0", "score": 0},
            {"chunk_id": "demo.md::1", "score": 0},
        ]
        self.assertEqual(actual["top_results"], expected_top_results)

    def test_evaluate_cases_keeps_each_cases_result(self):
        cases = [
            {"case_id": "A", "question": "stack", "reference_ids": ["demo.md::0"]},
            {"case_id": "B", "question": "queue", "reference_ids": ["demo.md::1"]},
        ]
        chunks = [
            {"chunk_id": "demo.md::0", "text": "stack"},
            {"chunk_id": "demo.md::1", "text": "queue"},
        ]

        results = evaluate_cases(cases, chunks)

        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["case_id"], "A")
        self.assertEqual(results[0]["question"], "stack")
        self.assertEqual(results[0]["top_results"][0]["chunk_id"], "demo.md::0")
        self.assertEqual(
            results[0]["comparison"], {"found": ["demo.md::0"], "missing": []}
        )
        self.assertEqual(results[1]["case_id"], "B")
        self.assertEqual(results[1]["question"], "queue")
        self.assertEqual(results[1]["top_results"][0]["chunk_id"], "demo.md::1")
        self.assertEqual(
            results[1]["comparison"], {"found": ["demo.md::1"], "missing": []}
        )

    def test_main_saves_five_cases_as_json(self):
        source_root = Path(__file__).resolve().parent
        expected_cases = evaluate_retrieval.load_cases(
            source_root / "evaluation" / "questions.md"
        )

        with TemporaryDirectory(prefix="athena-evaluation-") as temporary_dir:
            root = Path(temporary_dir)
            shutil.copytree(source_root / "corpus", root / "corpus")
            (root / "evaluation").mkdir()
            shutil.copyfile(
                source_root / "evaluation" / "questions.md",
                root / "evaluation" / "questions.md",
            )
            output_path = root / "evaluation" / "retrieval_results.json"
            self.assertFalse(output_path.exists())

            with patch.object(evaluate_retrieval, "__file__", str(root / "evaluate_retrieval.py")):
                evaluate_retrieval.main()

            report = output_path.read_text(encoding="utf-8")
            results = json.loads(report)

        self.assertEqual(
            [result["case_id"] for result in results],
            ["Q01", "Q02", "Q03", "Q04", "Q05"],
        )
        self.assertEqual(
            [result["question"] for result in results],
            [case["question"] for case in expected_cases],
        )
        self.assertEqual(
            [result["comparison"] for result in results],
            [
                {"found": ["stacks_queues.md::0"], "missing": []},
                {"found": ["stacks_queues.md::3"], "missing": []},
                {"found": ["arrays.md::2"], "missing": ["arrays.md::1", "linked_lists.md::2"]},
                {"found": [], "missing": ["balanced_parentheses_exercise.md::1"]},
                None,
            ],
        )
        self.assertTrue(all(len(result["top_results"]) == 3 for result in results))
        self.assertEqual(
            results[4]["top_results"],
            [
                {"chunk_id": "arrays.md::0", "score": 0},
                {"chunk_id": "arrays.md::1", "score": 0},
                {"chunk_id": "arrays.md::2", "score": 0},
            ],
        )
        self.assertIn('"comparison": null', report)
        self.assertIn("¿Cómo implemento Dijkstra?", report)
