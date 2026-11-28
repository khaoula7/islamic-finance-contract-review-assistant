from pathlib import Path

from checklist_loader import (
    get_requirement_by_id,
    load_checklist,
)
from document_loader import process_contract
from evidence_retriever import retrieve_top_clauses
from semantic_retriever import (
    load_embedding_model,
    retrieve_semantic_clauses,
)


CHECKLIST_PATH = Path(
    "data/murabaha_checklist.json"
)

COMPARISON_CASES = [
    {
        "name": "Complete contract — distributed evidence",
        "contract_path": Path(
            "sample_contracts/murabaha_complete.txt"
        ),
        "requirement_id": "MUR-05",
    },
    {
        "name": "Incomplete contract — missing evidence",
        "contract_path": Path(
            "sample_contracts/murabaha_incomplete.txt"
        ),
        "requirement_id": "MUR-02",
    },
    {
        "name": "Ambiguous contract — insufficient evidence",
        "contract_path": Path(
            "sample_contracts/murabaha_ambiguous.txt"
        ),
        "requirement_id": "MUR-04",
    },
]


def print_results(method_name: str, results: list[dict]) -> None:
    """
    Print ranked retrieval results.
    """
    print(f"\n{method_name}")

    if not results:
        print("  No evidence candidates found.")
        return

    for rank, result in enumerate(results, start=1):
        clause = result["clause"]

        print(
            f"  Rank {rank}: "
            f"Clause {clause['clause_id']} — "
            f"{clause['title']} | "
            f"Score: {result['score']:.4f}"
        )

        print(f"  Text: {clause['text']}")


def main():
    checklist = load_checklist(CHECKLIST_PATH)

    print("Loading embedding model...")
    model = load_embedding_model()
    print("Embedding model loaded.")

    for case in COMPARISON_CASES:
        contract = process_contract(case["contract_path"])

        requirement = get_requirement_by_id(checklist=checklist, requirement_id=case["requirement_id"])

        keyword_results = retrieve_top_clauses(requirement=requirement, clauses=contract["clauses"], top_k=2)

        semantic_results = retrieve_semantic_clauses( requirement=requirement, clauses=contract["clauses"], model=model, top_k=2)

        print("\n" + "=" * 70)
        print(case["name"])
        print(f"Document: {contract['document_id']}")
        print(
            f"Requirement: {requirement['id']} — "
            f"{requirement['title']}"
        )

        print_results(
            method_name="KEYWORD RETRIEVAL",
            results=keyword_results,
        )

        print_results(
            method_name="SEMANTIC RETRIEVAL",
            results=semantic_results,
        )


if __name__ == "__main__":
    main()