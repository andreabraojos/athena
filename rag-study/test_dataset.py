import unittest
from pathlib import Path

from chunking import chunk_corpus
from dataset import load_cases, parse_case
from ingest import load_corpus


class DatasetTests(unittest.TestCase):
    def test_load_cases_preserves_ids_and_order(self):
        path = Path(__file__).resolve().parent / "evaluation" / "questions.md"
        cases = load_cases(path)
        actual = []

        for case in cases:
            actual.append(case["case_id"])

        expected = ["Q01", "Q02", "Q03", "Q04", "Q05"]
        self.assertEqual(actual, expected)

    def test_load_cases_preserves_q03(self):
        path = Path(__file__).resolve().parent / "evaluation" / "questions.md"
        cases = load_cases(path)
        actual = cases[2]

        expected = {
            "case_id": "Q03",
            "question": "¿Cuál es la complejidad temporal de acceder por índice a un array y a una linked list?",
            "reference_ids": ["arrays.md::1", "arrays.md::2", "linked_lists.md::2"],
        }

        self.assertEqual(actual, expected)

    def test_load_cases_preserves_q05_without_references(self):
        path = Path(__file__).resolve().parent / "evaluation" / "questions.md"
        cases = load_cases(path)
        actual = cases[4]

        expected = {
            "case_id": "Q05",
            "question": "¿Cómo implemento Dijkstra?",
            "reference_ids": [],
        }
        self.assertEqual(actual, expected)

    def test_reference_ids_exist_in_corpus(self):
        root = Path(__file__).resolve().parent
        cases = load_cases(root / "evaluation" / "questions.md")
        documents = load_corpus(root / "corpus")
        chunks = chunk_corpus(documents)
        valid_ids = []

        for chunk in chunks:
            valid_ids.append(chunk["chunk_id"])

        for case in cases:
            for reference_id in case["reference_ids"]:
                self.assertIn(reference_id, valid_ids)

    def test_parse_case_rejects_missing_references(self):
        lines = [
            "## Q99 — Caso de prueba",
            "Pregunta: ¿Prueba?",
            "",
        ]

        with self.assertRaises(ValueError):
            parse_case(lines)

    def test_parse_case_rejects_empty_reference_list(self):
        lines = [
            "## Q99 — Caso de prueba",
            "Pregunta: ¿Prueba?",
            "",
            "Fragmentos de referencia:",
            "",
        ]

        with self.assertRaises(ValueError):
            parse_case(lines)
