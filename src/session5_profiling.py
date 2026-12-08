"""Session 5: profile the baseline and compare a category-indexed alternative."""
import statistics
import time
from collections import defaultdict
from src.linear_search import linear_search


def build_category_index(products):
    index = defaultdict(list)
    for product in products:
        index[product["category"]].append(product)
    return dict(index)


def indexed_search(index, category, max_price):
    candidates = index.get(category, [])
    results = [p for p in candidates if p["price"] < max_price and p["stock"] > 0]
    return results, len(candidates)


def _measure(fn, repeats=7):
    samples = []
    result = None
    for _ in range(repeats):
        start = time.perf_counter()
        result = fn()
        samples.append((time.perf_counter() - start) * 1000)
    return statistics.median(samples), result


def compare_search_strategies(products, category="Laptop", max_price=60000, repeats=7):
    baseline_ms, baseline = _measure(
        lambda: linear_search(products, category, max_price), repeats)
    index_build_start = time.perf_counter()
    index = build_category_index(products)
    index_build_ms = (time.perf_counter() - index_build_start) * 1000
    indexed_ms, indexed = _measure(
        lambda: indexed_search(index, category, max_price), repeats)
    baseline_ids = sorted(p["id"] for p in baseline[0])
    indexed_ids = sorted(p["id"] for p in indexed[0])
    return {
        "baseline_ms": baseline_ms,
        "baseline_records_examined": baseline[1],
        "indexed_query_ms": indexed_ms,
        "index_build_ms": index_build_ms,
        "indexed_candidates_examined": indexed[1],
        "baseline_result_ids": baseline_ids,
        "indexed_result_ids": indexed_ids,
        "correct": baseline_ids == indexed_ids,
        "index_total_cost_ms": index_build_ms + indexed_ms,
    }
