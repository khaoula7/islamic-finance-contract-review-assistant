import json
from pathlib import Path


from checklist_loader import (
    get_requirement_by_id,
    load_checklist,
)
from document_loader import process_contract
from evidence_retriever import retrieve_top_clauses
from review_engine import classify_requirement
from review_report import build_review_report
from semantic_retriever import (
    retrieve_semantic_clauses,
    load_embedding_model,
)


BASE_DIR = Path(__file__).parent
CONTRACT_TYPE = "murabaha"
CHECKLIST_PATH = BASE_DIR / "data" / "murabaha_checklist.json"
CONTRACT_PATH = (
    BASE_DIR / "sample_contracts" / "murabaha_complete.txt"
)


def merge_candidates(keyword_results: list[dict], semantic_results: list[dict]) -> list[dict]:
    """
    Combine results while removing duplicate clauses.
    """
    candidates_by_id = {}

    for result in keyword_results + semantic_results:
        clause = result["clause"]
        candidates_by_id[clause["clause_id"]] = clause

    return list(candidates_by_id.values())


def main():
    checklist = load_checklist(CHECKLIST_PATH)
    contract = process_contract(CONTRACT_PATH)

    model = load_embedding_model()

    requirement = get_requirement_by_id( checklist=checklist, requirement_id="MUR-04")

    keyword_results = retrieve_top_clauses(requirement=requirement, clauses=contract["clauses"], top_k=2)

    semantic_results = retrieve_semantic_clauses(requirement=requirement, clauses=contract["clauses"], model=model, top_k=2)

    candidate_clauses = merge_candidates(keyword_results=keyword_results, semantic_results=semantic_results)

    classification = classify_requirement(requirement=requirement, candidate_clauses=candidate_clauses)

    report = build_review_report(contract=contract, contract_type=CONTRACT_TYPE,  requirement_results=[classification])

    print(json.dumps(report, indent=2))

    assert report["document_id"] == "MUR-COMPLETE-001"
    assert report["source"] == "murabaha_complete.txt"
    assert report["contract_type"] == "murabaha"
    assert report["summary"]["total_requirements"] == 1
    assert report["summary"]["evidence_found"] == 1
    assert report["requirements"][0]["requirement_id"] == "MUR-04"

    print("\nAll structured report checks passed.")

    output_path = BASE_DIR / "outputs" / "complete_review_report.json"
    output_path.parent.mkdir(exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    print(f"Report saved to: {output_path}")


if __name__ == "__main__":
    main()