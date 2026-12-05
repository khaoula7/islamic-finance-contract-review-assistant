VALID_EVIDENCE_STATUSES = {
    "sufficient",
    "missing",
    "ambiguous",
}

VALID_ACTIONS = {
    "no_action",
    "request_information",
    "human_review",
}


def build_summary(requirement_results: list[dict]) -> dict:
    """
    Count evidence statuses and recommended workflow actions.
    """
    summary = {
        "total_requirements": len(requirement_results),
        "sufficient": 0,
        "missing": 0,
        "ambiguous": 0,
        "no_action": 0,
        "request_information": 0,
        "human_review": 0,
    }

    for result in requirement_results:
        evidence_status = result["evidence_status"]
        recommended_action = result["recommended_action"]

        if evidence_status not in VALID_EVIDENCE_STATUSES:
            raise ValueError(
                f"Unknown evidence status: {evidence_status}"
            )

        if recommended_action not in VALID_ACTIONS:
            raise ValueError(
                f"Unknown recommended action: {recommended_action}"
            )

        summary[evidence_status] += 1
        summary[recommended_action] += 1

    return summary


def build_review_report(
    contract: dict,
    contract_type: str,
    requirement_results: list[dict],
) -> dict:
    """
    Build a structured report for one reviewed contract.
    """
    return {
        "document_id": contract["document_id"],
        "source": contract["source"],
        "contract_type": contract_type,
        "summary": build_summary(requirement_results),
        "requirements": requirement_results,
    }