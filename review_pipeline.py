from sentence_transformers import SentenceTransformer

from evidence_retriever import retrieve_top_clauses
from review_engine import classify_requirement, merge_candidates
from semantic_retriever import retrieve_semantic_clauses


def review_requirement(requirement: dict, clauses: list[dict], model: SentenceTransformer, top_k: int = 2) -> dict:
    """
    Run retrieval and evidence classification for one requirement.
    """
    keyword_results = retrieve_top_clauses(
        requirement=requirement,
        clauses=clauses,
        top_k=top_k,
    )

    semantic_results = retrieve_semantic_clauses(
        requirement=requirement,
        clauses=clauses,
        model=model,
        top_k=top_k,
    )

    candidate_clauses = merge_candidates(
        keyword_results=keyword_results,
        semantic_results=semantic_results,
    )

    classification = classify_requirement(
        requirement=requirement,
        candidate_clauses=candidate_clauses,
    )

    return {
        "classification": classification,
        "keyword_results": keyword_results,
        "semantic_results": semantic_results,
        "candidate_clauses": candidate_clauses,
    }