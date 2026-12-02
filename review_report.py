VALID_STATUSES = {
    "evidence_found",
    "evidence_missing",
    "requires_review",
}


def build_summary(requirement_results: list[dict]) -> dict:
    """
    Count the number of requirements in each review status.
    """
    summary = {
        "total_requirements": len(requirement_results),
        "evidence_found": 0,
        "evidence_missing": 0,
        "requires_review": 0,
    }

    for result in requirement_results:
        status = result["status"]

        if status not in VALID_STATUSES:
            raise ValueError(f"Unknown review status: {status}")

        summary[status] += 1

    return summary


def build_review_report(contract: dict, contract_type: str, requirement_results: list[dict]) -> dict:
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