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