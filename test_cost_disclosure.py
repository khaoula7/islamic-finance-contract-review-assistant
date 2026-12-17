from pathlib import Path

from checklist_loader import (
    get_requirement_by_id,
    load_checklist,
)
from document_loader import process_contract
from review_pipeline import review_requirement
from semantic_retriever import load_embedding_model


BASE_DIR = Path(__file__).parent
CHECKLIST_PATH = (
    BASE_DIR / "data" / "murabaha_checklist.json"
)


TEST_CASES = [
    {
        "contract_path": (
            BASE_DIR
            / "sample_contracts"
            / "murabaha_complete.txt"
        ),
        "expected_evidence_status": "sufficient",
        "expected_action": "no_action",
    },
    {
        "contract_path": (
            BASE_DIR
            / "sample_contracts"
            / "murabaha_incomplete.txt"
        ),
        "expected_evidence_status": "missing",
        "expected_action": "request_information",
    },
    {
        "contract_path": (
            BASE_DIR
            / "sample_contracts"
            / "murabaha_ambiguous.txt"
        ),
        "expected_evidence_status": "sufficient",
        "expected_action": "no_action",
    },
]


def main():
    checklist = load_checklist(CHECKLIST_PATH)

    requirement = get_requirement_by_id(
        checklist=checklist,
        requirement_id="MUR-03",
    )

    print("Loading embedding model...")
    model = load_embedding_model()

    passed_tests = 0

    for test_case in TEST_CASES:
        contract = process_contract(
            test_case["contract_path"]
        )

        review_result = review_requirement(
            requirement=requirement,
            clauses=contract["clauses"],
            model=model,
            top_k=2,
        )

        classification = review_result[
            "classification"
        ]

        actual_status = classification[
            "evidence_status"
        ]
        actual_action = classification[
            "recommended_action"
        ]

        expected_status = test_case[
            "expected_evidence_status"
        ]
        expected_action = test_case[
            "expected_action"
        ]

        test_passed = (
            actual_status == expected_status
            and actual_action == expected_action
        )

        print("\n" + "=" * 70)
        print(f"Document: {contract['document_id']}")
        print(f"Expected status: {expected_status}")
        print(f"Actual status: {actual_status}")
        print(f"Expected action: {expected_action}")
        print(f"Actual action: {actual_action}")
        print(f"Reason: {classification['reason']}")
        print(
            f"Result: "
            f"{'PASS' if test_passed else 'FAIL'}"
        )

        if test_passed:
            passed_tests += 1

    print("\n" + "=" * 70)
    print(
        f"MUR-03 classification: "
        f"{passed_tests}/{len(TEST_CASES)} passed"
    )

    assert passed_tests == len(TEST_CASES)

    print("\nAll MUR-03 classification checks passed.")


if __name__ == "__main__":
    main()