import re


MONEY_PATTERN = re.compile(
    r"\bAED\s*[\d,]+(?:\.\d{1,2})?\b",
    flags=re.IGNORECASE,
)

PROFIT_TERMS = (
    "profit",
    "markup",
    "mark-up",
)

CALCULATION_TERMS = (
    "calculated as",
    "calculated at",
    "calculation method",
    "percentage",
    "%",
)


def merge_candidates(keyword_results: list[dict], semantic_results: list[dict]) -> list[dict]:
    """
    Combine keyword and semantic results while removing
    duplicate clauses.
    """
    merged = []
    seen_clause_ids = set()

    for result in keyword_results + semantic_results:
        clause = result["clause"]
        clause_id = clause["clause_id"]

        if clause_id not in seen_clause_ids:
            merged.append(clause)
            seen_clause_ids.add(clause_id)

    return merged

def split_into_sentences(text: str) -> list[str]:
    """
    Split text into simple sentence units.
    """
    return re.split(
        r"(?<=[.!?])\s+",
        text.strip(),
    )

def classify_profit_disclosure( requirement: dict, candidate_clauses: list[dict]) -> dict:
    """
    Determine whether the profit or markup is disclosed.

    A sufficient disclosure must contain:
    - a profit or markup term; and
    - a monetary amount or calculation method.
    """
    relevant_evidence = []

    for clause in candidate_clauses:
        sentences = split_into_sentences(clause["text"])

        for sentence in sentences:
            sentence_lower = sentence.lower()

            mentions_profit = any(
                term in sentence_lower
                for term in PROFIT_TERMS
            )

            if not mentions_profit:
                continue

            relevant_evidence.append(
                {
                    "clause_id": clause["clause_id"],
                    "clause_title": clause["title"],
                    "text": sentence,
                }
            )

            contains_amount = bool(
                MONEY_PATTERN.search(sentence)
            )

            contains_calculation = any(
                term in sentence_lower
                for term in CALCULATION_TERMS
            )

            if contains_amount or contains_calculation:
                return {
                    "requirement_id": requirement["id"],
                    "title": requirement["title"],
                    "status": "evidence_found",
                    "reason": (
                        "The contract discloses the "
                        "Murabaha profit amount or "
                        "calculation method."
                    ),
                    "evidence": relevant_evidence,
                }

    if relevant_evidence:
        return {
            "requirement_id": requirement["id"],
            "title": requirement["title"],
            "status": "evidence_missing",
            "reason": (
                "The contract mentions profit or markup, "
                "but does not disclose its amount or "
                "calculation method."
            ),
            "evidence": relevant_evidence,
        }

    return {
        "requirement_id": requirement["id"],
        "title": requirement["title"],
        "status": "evidence_missing",
        "reason": (
            "No clause disclosing the Murabaha profit "
            "or markup was found."
        ),
        "evidence": [],
    }

def classify_requirement(requirement: dict, candidate_clauses: list[dict]) -> dict:
    """
    Classify evidence for one checklist requirement.
    """
    if requirement["id"] == "MUR-04":
        return classify_profit_disclosure(
            requirement=requirement,
            candidate_clauses=candidate_clauses,
        )

    raise NotImplementedError(
        f"No classifier implemented for "
        f"{requirement['id']}."
    )