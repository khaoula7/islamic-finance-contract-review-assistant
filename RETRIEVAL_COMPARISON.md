# Keyword and Semantic Retrieval Comparison

## Case 1 — Complete Contract, MUR-05

Keyword retrieval returned Clauses 5 and 6, correctly capturing both
the total sale price and payment terms.

Semantic retrieval returned Clauses 5 and 4. It found the sale-price
clause but missed the payment schedule, retrieving the related cost
and profit clause instead.

This demonstrates that a compound requirement may need separate
retrieval queries for each information need.

## Case 2 — Incomplete Contract, MUR-02

Keyword retrieval returned no evidence, which was correct because the
contract contained no ownership or possession evidence.

Semantic retrieval returned Clauses 3 and 5 even though neither
satisfied the requirement. Semantic retrieval ranked the closest
available text rather than recognizing that the required evidence was
absent.

This demonstrates that a top semantic result is an evidence candidate,
not proof that evidence exists.

## Case 3 — Ambiguous Contract, MUR-04

Both methods retrieved Clause 4, which contains relevant wording about
an agreed Murabaha profit.

However, the clause does not disclose the profit amount or calculation
method. Retrieval therefore succeeded, but the requirement remains
unsatisfied.

Semantic retrieval also returned Clause 1, which was irrelevant noise.

## Overall Findings

Keyword retrieval performed better on the current controlled dataset
because the contracts use terminology aligned with the checklist.

Semantic retrieval may help when contracts use unfamiliar phrasing,
but it can return false candidates when evidence is missing.

The project should keep retrieval separate from evidence
classification. Retrieved clauses must be evaluated and may all be
rejected as insufficient.