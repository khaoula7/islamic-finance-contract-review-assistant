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

VALID_EVIDENCE_STATUSES = {
    "sufficient",
    "missing",
    "ambiguous",
}

STATUS_ACTION_MAP = {
    "sufficient": "no_action",
    "missing": "request_information",
    "ambiguous": "human_review",
}

ASSET_TERMS = [
    "asset",
    "equipment",
    "machine",
    "vehicle",
    "property",
    "goods",
]

MODEL_PATTERN = re.compile(
    r"\bmodel\s+[A-Z0-9-]+\b",
    flags=re.IGNORECASE,
)

SERIAL_NUMBER_PATTERN = re.compile(
    r"\bserial\s+(?:number|no\.?)\s*[:#-]?\s*[A-Z0-9-]+\b",
    flags=re.IGNORECASE,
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

def classify_profit_disclosure(requirement: dict, candidate_clauses: list[dict]) -> dict:
    """
    Classify whether the Murabaha profit disclosure evidence is
    sufficient, missing, or ambiguous.

    Sufficient:
        Profit is connected to an explicit amount or a clear
        calculation method.

    Ambiguous:
        Profit is mentioned, but no clear amount or calculation
        method is provided.

    Missing:
        No relevant profit disclosure is found.
    """
    relevant_evidence = []
    sufficient_evidence = []

    for clause in candidate_clauses:
        sentences = split_into_sentences(clause["text"])

        for sentence in sentences:
            sentence_lower = sentence.lower()

            has_profit_term = any(
                term in sentence_lower
                for term in PROFIT_TERMS
            )

            if not has_profit_term:
                continue

            # A profit-related sentence was found.
            relevant_evidence.append(
                {
                    "clause_id": clause["clause_id"],
                    "clause_title": clause["title"],
                    "text": sentence.strip(),
                }
            )

            has_money_amount = bool(
                MONEY_PATTERN.search(sentence)
            )

            has_calculation_method = any(
                term in sentence_lower
                for term in CALCULATION_TERMS
            )

            if has_money_amount or has_calculation_method:
                sufficient_evidence.append(
                    {
                        "clause_id": clause["clause_id"],
                        "clause_title": clause["title"],
                        "text": sentence.strip(),
                    }
                )

    if sufficient_evidence:
        return build_classification_result(
            requirement=requirement,
            evidence_status="sufficient",
            reason=(
                "The Murabaha profit amount or calculation "
                "method is explicitly disclosed."
            ),
            evidence=sufficient_evidence,
        )

    if relevant_evidence:
        return build_classification_result(
            requirement=requirement,
            evidence_status="ambiguous",
            reason=(
                "Murabaha profit is mentioned, but the amount "
                "or calculation method is not sufficiently clear."
            ),
            evidence=relevant_evidence,
        )

    return build_classification_result(
        requirement=requirement,
        evidence_status="missing",
        reason=(
            "No Murabaha profit amount or calculation method "
            "was found in the reviewed clauses."
        ),
        evidence=[],
    )

def classify_asset_identification(requirement: dict, candidate_clauses: list[dict]) -> dict:
    """
    Classify whether the financed asset is clearly identified.
    Sufficient:
        An asset description contains a model number or
        serial number.
    Ambiguous:
        An asset is mentioned, but it is described only
        in general terms.
    Missing:
        No relevant asset description is found.
    """
    relevant_evidence = []
    sufficient_evidence = []

    for clause in candidate_clauses:
        clause_text = clause["text"]
        clause_text_lower = clause_text.lower()

        has_asset_term = any(
            term in clause_text_lower
            for term in ASSET_TERMS
        )

        if not has_asset_term:
            continue

        evidence = {
            "clause_id": clause["clause_id"],
            "clause_title": clause["title"],
            "text": clause_text,
        }

        relevant_evidence.append(evidence)

        has_model = bool(
            MODEL_PATTERN.search(clause_text)
        )

        has_serial_number = bool(
            SERIAL_NUMBER_PATTERN.search(clause_text)
        )

        if has_model or has_serial_number:
            sufficient_evidence.append(evidence)

    if sufficient_evidence:
        return build_classification_result(
            requirement=requirement,
            evidence_status="sufficient",
            reason=(
                "The financed asset is specifically identified "
                "by a model number or serial number."
            ),
            evidence=sufficient_evidence,
        )

    if relevant_evidence:
        return build_classification_result(
            requirement=requirement,
            evidence_status="ambiguous",
            reason=(
                "An asset is mentioned, but the description "
                "does not contain a sufficiently specific "
                "model or serial number."
            ),
            evidence=relevant_evidence,
        )

    return build_classification_result(
        requirement=requirement,
        evidence_status="missing",
        reason=(
            "No sufficiently relevant asset description was "
            "found in the reviewed clauses."
        ),
        evidence=[],
    )

def classify_requirement(requirement: dict, candidate_clauses: list[dict]) -> dict:
    """
    Route each requirement to its dedicated classifier.
    """
    requirement_id = requirement["id"]

    if requirement_id == "MUR-01":
        return classify_asset_identification(
            requirement=requirement,
            candidate_clauses=candidate_clauses,
        )

    if requirement_id == "MUR-04":
        return classify_profit_disclosure(
            requirement=requirement,
            candidate_clauses=candidate_clauses,
        )

    raise NotImplementedError(
        f"No classifier implemented for {requirement_id}"
    )
    
def build_classification_result(requirement: dict, evidence_status: str, reason: str, evidence: list[dict]) -> dict:
    """
    Helper Function to Build a consistent evidence-classification result.
    """
    if evidence_status not in VALID_EVIDENCE_STATUSES:
        raise ValueError(
            f"Invalid evidence status: {evidence_status}"
        )

    return {
        "requirement_id": requirement["id"],
        "title": requirement["title"],
        "evidence_status": evidence_status,
        "recommended_action": STATUS_ACTION_MAP[evidence_status],
        "reason": reason,
        "evidence": evidence,
    }