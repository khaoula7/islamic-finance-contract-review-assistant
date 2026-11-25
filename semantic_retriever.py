from sentence_transformers import (
    SentenceTransformer,
    util,
)


EMBEDDING_MODEL_NAME = (
    "sentence-transformers/all-MiniLM-L6-v2"
)


def load_embedding_model() -> SentenceTransformer:
    """
    Load the sentence-embedding model.
    """
    return SentenceTransformer(
        EMBEDDING_MODEL_NAME
    )


def build_requirement_text(requirement: dict) -> str:
    """
    Combine requirement fields into one semantic query.
    """
    return (
        f"Review question: "
        f"{requirement['review_question']} "
        f"Expected evidence: "
        f"{requirement['evidence_expected']}"
    )


def build_clause_text(clause: dict) -> str:
    """
    Combine a clause title and content for embedding.
    """
    return (
        f"{clause['title']}. "
        f"{clause['text']}"
    )


def retrieve_semantic_clauses(requirement: dict, clauses: list[dict], model: SentenceTransformer, top_k: int = 2) -> list[dict]:
    """
    Rank contract clauses by semantic similarity
    to a review requirement.
    """
    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    if not clauses:
        return []

    requirement_text = build_requirement_text(requirement)

    clause_texts = [
        build_clause_text(clause)
        for clause in clauses
    ]

    requirement_embedding = model.encode(requirement_text, convert_to_tensor=True)

    clause_embeddings = model.encode(clause_texts, convert_to_tensor=True)

    similarity_scores = util.cos_sim(requirement_embedding, clause_embeddings)[0]

    ranked_indices = similarity_scores.argsort( descending=True)

    results = []

    for index in ranked_indices[:top_k]:
        clause_index = int(index)
        score = float(similarity_scores[clause_index])
        results.append(
            {
                "clause": clauses[clause_index],
                "score": score,
            }
        )

    return results