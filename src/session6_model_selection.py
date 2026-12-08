"""Session 6: workload-aware model selection using measured evidence."""


def choose_strategy(catalogue_size, query_count, category_fraction=0.25):
    """Simple transparent heuristic; benchmark evidence should decide final choice."""
    n = max(0, int(catalogue_size))
    q = max(0, int(query_count))
    if n <= 1000 or q <= 1:
        choice = "Linear scan"
        reason = "Small catalogue or very few queries: scan setup cost is negligible."
    elif q * n * max(0.01, min(1.0, category_fraction)) > n * 2:
        choice = "Category index + exact filtering"
        reason = "Repeated queries can amortise index construction and reduce candidates."
    else:
        choice = "Linear scan"
        reason = "For this estimated workload, index construction may not be repaid."
    return {"recommended_strategy": choice, "reason": reason,
            "catalogue_size": n, "expected_query_count": q,
            "estimated_category_fraction": category_fraction,
            "warning": "Heuristic only: validate with the measured workload on the target machine."}


def crossover_table(sizes=(100, 1000, 10000, 100000)):
    return [{"Catalogue Size": int(n),
             "Scan Work per Query": int(n),
             "Indexed Query Candidate Work (25%)": int(n * 0.25),
             "Index Build Work": int(n)} for n in sizes]
