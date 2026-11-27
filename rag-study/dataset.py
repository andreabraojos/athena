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