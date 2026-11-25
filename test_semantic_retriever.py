from pathlib import Path

from checklist_loader import load_checklist
from document_loader import process_contract
from semantic_retriever import (
    load_embedding_model,
    retrieve_semantic_clauses,
)

# Contains the Contract Clauses
CONTRACT_PATH = Path("sample_contracts/murabaha_complete.txt")
# Contains the Requirements
CHECKLIST_PATH = Path("data/murabaha_checklist.json")


def main():
    contract = process_contract(CONTRACT_PATH)
    checklist = load_checklist(CHECKLIST_PATH)

    print("Loading embedding model...")

    model = load_embedding_model()

    print("Embedding model loaded.")

    for requirement in checklist:
        results = retrieve_semantic_clauses(
            requirement=requirement,
            clauses=contract["clauses"],
            model=model,
            top_k=2,
        )

        print("\n" + "=" * 60)
        print(
            f"{requirement['id']}: "
            f"{requirement['title']}"
        )

        for rank, result in enumerate(results, start=1):
            clause = result["clause"]

            print(
                f"\nRank {rank}: "
                f"Clause {clause['clause_id']} — "
                f"{clause['title']}"
            )

            print(
                f"Semantic score: "
                f"{result['score']:.4f}"
            )

            print(
                f"Evidence: {clause['text']}"
            )


if __name__ == "__main__":
    main()