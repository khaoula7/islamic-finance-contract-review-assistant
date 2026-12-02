from pathlib import Path

from sentence_transformers import SentenceTransformer

from checklist_loader import (
    get_requirement_by_id,
    load_checklist,
)
from document_loader import process_contract
from evidence_retriever import retrieve_top_clauses
from review_engine import classify_requirement, merge_candidates
from semantic_retriever import retrieve_semantic_clauses


BASE_DIR = Path(__file__).parent
CHECKLIST_PATH = BASE_DIR / "data" / "murabaha_checklist.json"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
REQUIREMENT_ID = "MUR-04"


TEST_CASES = [
    {
        "id": "complete_contract",
        "contract_path": (
            BASE_DIR
            / "sample_contracts"
            / "murabaha_complete.txt"
        ),
        "expected_status": "evidence_found",
    },
    {
        "id": "incomplete_contract",
        "contract_path": (
            BASE_DIR
            / "sample_contracts"
            / "murabaha_incomplete.txt"
        ),
        "expected_status": "evidence_missing",
    },
    {
        "id": "ambiguous_contract",
        "contract_path": (
            BASE_DIR
            / "sample_contracts"
            / "murabaha_ambiguous.txt"
        ),
        "expected_status": "evidence_missing",
    },
]

def evaluate_case( test_case: dict, requirement: dict, model: SentenceTransformer) -> dict:
    """
    Run retrieval and classification for one contract.
    """
    contract = process_contract(test_case["contract_path"])

    keyword_results = retrieve_top_clauses(
        requirement=requirement,
        clauses=contract["clauses"],
        top_k=2,
    )

    semantic_results = retrieve_semantic_clauses(
        requirement=requirement,
        clauses=contract["clauses"],
        model=model,
        top_k=2,
    )

    candidate_clauses = merge_candidates(
        keyword_results=keyword_results,
        semantic_results=semantic_results,
    )

    classification = classify_requirement(
        requirement=requirement,
        candidate_clauses=candidate_clauses,
    )

    actual_status = classification["status"]
    expected_status = test_case["expected_status"]

    return {
        "test_id": test_case["id"],
        "document_id": contract["document_id"],
        "expected_status": expected_status,
        "actual_status": actual_status,
        "passed": actual_status == expected_status,
        "reason": classification["reason"],
        "evidence": classification["evidence"],
    }

def main():
    checklist = load_checklist(CHECKLIST_PATH)

    requirement = get_requirement_by_id(
        checklist=checklist,
        requirement_id=REQUIREMENT_ID,
    )

    # Load the embedding model only once
    model = SentenceTransformer(MODEL_NAME)

    evaluation_results = []

    for test_case in TEST_CASES:
        result = evaluate_case(
            test_case=test_case,
            requirement=requirement,
            model=model,
        )

        evaluation_results.append(result)

        result_label = "PASS" if result["passed"] else "FAIL"

        print("\n" + "=" * 60)
        print(f"Test: {result['test_id']}")
        print(f"Document: {result['document_id']}")
        print(f"Expected: {result['expected_status']}")
        print(f"Actual: {result['actual_status']}")
        print(f"Result: {result_label}")
        print(f"Reason: {result['reason']}")

    passed_count = sum(
        result["passed"]
        for result in evaluation_results
    )

    total_count = len(evaluation_results)

    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)
    print(f"Requirement evaluated: {REQUIREMENT_ID}")
    print(f"Passed: {passed_count}/{total_count}")
    print(f"Accuracy: {passed_count / total_count:.0%}")


    assert total_count == 3
    assert passed_count == total_count

    print("\nAll MUR-04 evaluation checks passed.")


if __name__ == "__main__":
    main()