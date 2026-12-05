from pathlib import Path

from sentence_transformers import SentenceTransformer

from checklist_loader import (
    get_requirement_by_id,
    load_checklist,
)
from document_loader import process_contract
from review_pipeline import review_requirement


BASE_DIR = Path(__file__).parent
CHECKLIST_PATH = (
    BASE_DIR / "data" / "murabaha_checklist.json"
)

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
        "expected_evidence_status": "sufficient",
        "expected_action": "no_action",
    },
    {
        "id": "incomplete_contract",
        "contract_path": (
            BASE_DIR
            / "sample_contracts"
            / "murabaha_incomplete.txt"
        ),
        "expected_evidence_status": "missing",
        "expected_action": "request_information",
    },
    {
        "id": "ambiguous_contract",
        "contract_path": (
            BASE_DIR
            / "sample_contracts"
            / "murabaha_ambiguous.txt"
        ),
        "expected_evidence_status": "ambiguous",
        "expected_action": "human_review",
    },
]


def evaluate_case(
    test_case: dict,
    requirement: dict,
    model: SentenceTransformer,
) -> dict:
    """
    Run retrieval and classification for one contract.
    """
    contract = process_contract(
        test_case["contract_path"]
    )

    review_result = review_requirement(
        requirement=requirement,
        clauses=contract["clauses"],
        model=model,
        top_k=2,
    )

    classification = review_result["classification"]

    actual_evidence_status = classification[
        "evidence_status"
    ]
    actual_action = classification[
        "recommended_action"
    ]

    expected_evidence_status = test_case[
        "expected_evidence_status"
    ]
    expected_action = test_case[
        "expected_action"
    ]

    status_passed = (
        actual_evidence_status
        == expected_evidence_status
    )

    action_passed = (
        actual_action == expected_action
    )

    return {
        "test_id": test_case["id"],
        "document_id": contract["document_id"],
        "expected_evidence_status": (
            expected_evidence_status
        ),
        "actual_evidence_status": (
            actual_evidence_status
        ),
        "expected_action": expected_action,
        "actual_action": actual_action,
        "status_passed": status_passed,
        "action_passed": action_passed,
        "passed": status_passed and action_passed,
        "reason": classification["reason"],
        "evidence": classification["evidence"],
    }


def main():
    checklist = load_checklist(CHECKLIST_PATH)

    requirement = get_requirement_by_id(
        checklist=checklist,
        requirement_id=REQUIREMENT_ID,
    )

    # Load the embedding model only once.
    model = SentenceTransformer(MODEL_NAME)

    evaluation_results = []

    for test_case in TEST_CASES:
        result = evaluate_case(
            test_case=test_case,
            requirement=requirement,
            model=model,
        )

        evaluation_results.append(result)

        result_label = (
            "PASS" if result["passed"] else "FAIL"
        )

        print("\n" + "=" * 60)
        print(f"Test: {result['test_id']}")
        print(f"Document: {result['document_id']}")

        print(
            "Expected evidence status: "
            f"{result['expected_evidence_status']}"
        )
        print(
            "Actual evidence status: "
            f"{result['actual_evidence_status']}"
        )

        print(
            f"Expected action: "
            f"{result['expected_action']}"
        )
        print(
            f"Actual action: "
            f"{result['actual_action']}"
        )

        print(f"Result: {result_label}")
        print(f"Reason: {result['reason']}")

        if not result["status_passed"]:
            print(
                "Failure: evidence status does not match."
            )

        if not result["action_passed"]:
            print(
                "Failure: recommended action does not match."
            )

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
    print(
        f"Accuracy: "
        f"{passed_count / total_count:.0%}"
    )

    assert total_count == 3
    assert passed_count == total_count

    print("\nAll MUR-04 evaluation checks passed.")


if __name__ == "__main__":
    main()