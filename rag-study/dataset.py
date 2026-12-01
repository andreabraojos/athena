from pathlib import Path

from chunking import chunk_document
from ingest import load_document

def extract_question(lines: list[str]) -> str:
    question_lines = []
    reading_question = False

    for line in lines:
        if line.startswith("Pregunta:"):
            question_start = line.removeprefix("Pregunta:").strip()
            question_lines.append(question_start)
            reading_question = True
        elif reading_question:
            if line.strip() == "":
                break
            question_lines.append(line.strip())

    return " ".join(question_lines)

def extract_case_id(heading: str) -> str:
    case_id = heading.removeprefix("## ").split(" ")[0]
    return case_id


def extract_reference_ids(lines: list[str]) -> list[str]:
    reference_ids = []
    reading_references = False

    for line in lines:
        line = line.strip()

        if line == "Fragmentos de referencia: ninguno.":
            return []

        if line == "Fragmentos de referencia:":
            reading_references = True
        elif reading_references:
            if line == "":
                break
            if not line.startswith("- "):
                raise ValueError("Se esperaba una viñeta en las referencias.")

            reference_id = line.removeprefix("- ").split()[0]
            reference_ids.append(reference_id)

    if not reading_references:
        raise ValueError("Falta el campo Fragmentos de referencia.")
    if not reference_ids:
        raise ValueError("La lista de referencias está vacía sin indicar ninguno.")

    return reference_ids

def parse_case(lines: list[str]) -> dict:
    case_id = extract_case_id(lines[0])
    question = extract_question(lines)
    reference_ids = extract_reference_ids(lines)
    todo = {
        "case_id": case_id,
        "question": question,
        "reference_ids": reference_ids,
    }
    return todo

def load_cases(path: Path) -> list[dict]:
    document = load_document(path)
    blocks = chunk_document(document)
    cases = []

    for block in blocks:
        if block["section"].startswith("Q"):
            texto = block["text"].splitlines()
            case = parse_case(texto)
            cases.append(case)

    return cases
