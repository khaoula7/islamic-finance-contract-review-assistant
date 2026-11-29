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
        "expected_status": "evidence_found",
    },
    {
        "contract_path": Path(
            "sample_contracts/murabaha_incomplete.txt"
        ),
        "expected_status": "evidence_missing",
    },
    {
        "contract_path": Path(
            "sample_contracts/murabaha_ambiguous.txt"
        ),
        "expected_status": "evidence_missing",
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

        actual_status = review_result["status"]
        expected_status = test_case[
            "expected_status"
        ]

        print("\n" + "=" * 70)
        print(
            f"Document: {contract['document_id']}"
        )
        print(f"Expected: {expected_status}")
        print(f"Actual: {actual_status}")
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
            print("  No sufficient evidence found.")

        if actual_status == expected_status:
            passed_tests += 1
            print("Result: PASS")
        else:
            print("Result: FAIL")

    print("\n" + "=" * 70)
    print(
        f"MUR-04 classification: "
        f"{passed_tests}/{len(TEST_CASES)} passed"
    )

    assert passed_tests == len(TEST_CASES)


if __name__ == "__main__":
    main()