from pathlib import Path

from checklist_loader import (
    get_requirement_by_id,
    load_checklist,
)
from document_loader import process_contract
from evidence_retriever import retrieve_top_clauses
from review_engine import (
    classify_requirement,
    merge_candidates,
)
from semantic_retriever import (
    load_embedding_model,
    retrieve_semantic_clauses,
)


CHECKLIST_PATH = Path(
    "data/murabaha_checklist.json"
)

TEST_CASES = [
    {
        "contract_path": Path(
            "sample_contracts/murabaha_complete.txt"
        ),
        "expected_evidence_status": "sufficient",
        "expected_action": "no_action",
    },
    {
        "contract_path": Path(
            "sample_contracts/murabaha_incomplete.txt"
        ),
        "expected_evidence_status": "missing",
        "expected_action": "request_information",
    },
    {
        "contract_path": Path(
            "sample_contracts/murabaha_ambiguous.txt"
        ),
        "expected_evidence_status": "ambiguous",
        "expected_action": "human_review",
    },
]


def main():
    checklist = load_checklist(CHECKLIST_PATH)

    requirement = get_requirement_by_id(
        checklist=checklist,
        requirement_id="MUR-04",
    )

    print("Loading embedding model...")
    model = load_embedding_model()

    passed_tests = 0

    for test_case in TEST_CASES:
        contract = process_contract(
            test_case["contract_path"]
        )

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

        candidates = merge_candidates(
            keyword_results=keyword_results,
            semantic_results=semantic_results,
        )

        review_result = classify_requirement(
            requirement=requirement,
            candidate_clauses=candidates,
        )

        # Actual results produced by the classifier
        actual_evidence_status = review_result[
            "evidence_status"
        ]
        actual_action = review_result[
            "recommended_action"
        ]

        # Expected results defined in TEST_CASES
        expected_evidence_status = test_case[
            "expected_evidence_status"
        ]
        expected_action = test_case[
            "expected_action"
        ]

        # Test the two result dimensions separately
        status_passed = (
            actual_evidence_status
            == expected_evidence_status
        )

        action_passed = (
            actual_action == expected_action
        )

        # The complete test passes only when both are correct
        test_passed = status_passed and action_passed

        print("\n" + "=" * 70)
        print(f"Document: {contract['document_id']}")

        print(
            f"Expected evidence status: "
            f"{expected_evidence_status}"
        )
        print(
            f"Actual evidence status: "
            f"{actual_evidence_status}"
        )

        print(
            f"Expected action: "
            f"{expected_action}"
        )
        print(
            f"Actual action: "
            f"{actual_action}"
        )

        print(f"Reason: {review_result['reason']}")

        print("Evidence:")

        if review_result["evidence"]:
            for evidence in review_result["evidence"]:
                print(
                    f"  Clause "
                    f"{evidence['clause_id']}: "
                    f"{evidence['text']}"
                )
        else:
            print("  No relevant evidence found.")

        if test_passed:
            passed_tests += 1
            print("Result: PASS")
        else:
            print("Result: FAIL")

            if not status_passed:
                print(
                    "  Failure reason: "
                    "evidence status does not match."
                )

            if not action_passed:
                print(
                    "  Failure reason: "
                    "recommended action does not match."
                )

    print("\n" + "=" * 70)
    print(
        f"MUR-04 classification: "
        f"{passed_tests}/{len(TEST_CASES)} passed"
    )

    assert passed_tests == len(TEST_CASES)

    print("\nAll MUR-04 classification checks passed.")
    

if __name__ == "__main__":
    main()