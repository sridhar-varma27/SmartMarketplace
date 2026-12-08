"""Exact baseline search used throughout CO1."""


def linear_search(products, category, max_price):
    """Return in-stock products in a category below max_price and comparisons."""
    results = []
    comparisons = 0
    for product in products:
        comparisons += 1
        if (product["category"] == category
                and product["price"] < max_price
                and product["stock"] > 0):
            results.append(product)
    return results, comparisons


def linear_search_with_stats(products, category=None, max_price=None,
                             require_stock=True):
    """Configurable exact scan returning results and predicate-check counts."""
    results = []
    records_examined = 0
    predicate_checks = 0
    for product in products:
        records_examined += 1
        matches = True
        if category is not None:
            predicate_checks += 1
            matches = matches and product["category"] == category
        if max_price is not None:
            predicate_checks += 1
            matches = matches and product["price"] < max_price
        if require_stock:
            predicate_checks += 1
            matches = matches and product["stock"] > 0
        if matches:
            results.append(product)
    return results, {"records_examined": records_examined,
                     "predicate_checks": predicate_checks}
