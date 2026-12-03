from pathlib import Path
import json

from retrieval import retrieve
from chunking import chunk_corpus
from dataset import load_cases
from ingest import load_corpus

def get_result_ids(results: list[dict]) -> list[str]:
    respuesta = []
    for result in results:
        respuesta.append(result["chunk_id"])
    return respuesta

def compare_references(
    reference_ids: list[str],
    retrieved_ids: list[str],
) -> dict[str, list[str]]:
    found = []
    missing = []

    for reference in reference_ids:
        if reference in retrieved_ids:
            found.append(reference)
        else:
            missing.append(reference)

    resultado = {"found": found, "missing": missing}
    return resultado

def compare_top_three(
    reference_ids: list[str],
    ranked_results: list[dict],
) -> dict[str, list[str]]:
    top_results = ranked_results[:3]
    ids = get_result_ids(top_results)
    resultado = compare_references(reference_ids, ids)
    return resultado

def evaluate_case(case: dict, chunks: list[dict[str, str]]) -> dict:
    ranked_results = retrieve(case["question"], chunks)
    if case["reference_ids"]:
        comparison = compare_top_three(case["reference_ids"], ranked_results)
    else:
        comparison = None
    diccionario = {
        "case_id": case["case_id"],
        "question": case["question"],
        "top_results": ranked_results[:3],
        "comparison": comparison,
    }
    return diccionario

def evaluate_cases(
    cases: list[dict],
    chunks: list[dict[str, str]],
) -> list[dict]:
    evaluated = []

    for case in cases:
        evaluated.append(evaluate_case(case, chunks))

    return evaluated

def main():
	root = Path(__file__).resolve().parent
	questions = root / "evaluation" / "questions.md"
	documentos = root / "corpus"

	cases = load_cases(questions)
	corpus = load_corpus(documentos)
	fragmentos = chunk_corpus(corpus)
	results = evaluate_cases(cases, fragmentos)
	report = json.dumps(results, ensure_ascii=False, indent=2)

	output_path = root / "evaluation" / "retrieval_results.json"
	output_path.write_text(report, encoding="utf-8")



if __name__ == "__main__":
    main()
