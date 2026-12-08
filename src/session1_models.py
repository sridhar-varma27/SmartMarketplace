"""Session 1: computational models for the exact catalogue scan."""
from math import ceil
from src.linear_search import linear_search


def scan_cost_models(n, block_size=64, processors=4):
    """Return model estimates; these are analytical counts, not timings."""
    n = max(0, int(n))
    block_size = max(1, int(block_size))
    processors = max(1, int(processors))
    return {
        "records": n,
        "ram_record_checks": n,
        "external_memory_block_reads": ceil(n / block_size),
        "cache_oblivious_scan_transfers": ceil(n / block_size) if n else 0,
        "pram_work": n,
        "pram_parallel_scan_span_estimate": ceil(n / processors) if n else 0,
        "pram_processors_assumed": processors,
        "block_size_assumed_records": block_size,
    }


def hand_trace(products, category, max_price):
    rows = []
    for i, product in enumerate(products, start=1):
        checks = {
            "category": product["category"] == category,
            "price": product["price"] < max_price,
            "stock": product["stock"] > 0,
        }
        rows.append({"Step": i, "ID": product["id"],
                     "Category matches": checks["category"],
                     "Price matches": checks["price"],
                     "In stock": checks["stock"],
                     "Selected": all(checks.values())})
    return rows


def verify_search(products, category, max_price):
    result, comparisons = linear_search(products, category, max_price)
    expected = [p for p in products if p["category"] == category
                and p["price"] < max_price and p["stock"] > 0]
    return {"result_ids": [p["id"] for p in result],
            "expected_ids": [p["id"] for p in expected],
            "correct": result == expected,
            "comparisons": comparisons}
