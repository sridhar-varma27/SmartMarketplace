"""Session 2: memory layout, access patterns and filtering experiments."""
import statistics
import time
import numpy as np


def _median_ms(function, repeats=5):
    samples = []
    result = None
    for _ in range(max(1, repeats)):
        start = time.perf_counter()
        result = function()
        samples.append((time.perf_counter() - start) * 1000)
    return statistics.median(samples), result


def memory_layout_experiment(records, repeats=5):
    """Compare direct sequential traversal with index-based indirect access."""
    contiguous = list(records)
    indices = list(range(len(contiguous)))
    if len(indices) > 1:
        step = max(1, len(indices) // 7)
        indirect_order = indices[::step] + indices[1::step]
        seen = set(indirect_order)
        indirect_order.extend(i for i in indices if i not in seen)
    else:
        indirect_order = indices

    def direct_sum():
        total = 0
        for record in contiguous:
            total += int(record["price"])
        return total

    def indirect_sum():
        total = 0
        for index in indirect_order:
            total += int(contiguous[index]["price"])
        return total

    direct_ms, direct_result = _median_ms(direct_sum, repeats)
    indirect_ms, indirect_result = _median_ms(indirect_sum, repeats)
    return [
        {"Access Pattern": "Sequential direct traversal", "Records": len(records),
         "Median Time (ms)": direct_ms, "Checksum": direct_result},
        {"Access Pattern": "Indirect index traversal", "Records": len(records),
         "Median Time (ms)": indirect_ms, "Checksum": indirect_result},
    ]


def filtering_experiment(records, max_price=60000, repeats=5):
    """Compare short-circuit predicates and precomputed-mask style filtering."""
    def branch_heavy():
        found = []
        for p in records:
            if p["stock"] > 0:
                if p["price"] < max_price:
                    if p["category"] == "Laptop":
                        found.append(p["id"])
        return found

    def predicate_first():
        found = []
        for p in records:
            valid = (p["category"] == "Laptop") and (p["price"] < max_price) and (p["stock"] > 0)
            if valid:
                found.append(p["id"])
        return found

    a_ms, a_result = _median_ms(branch_heavy, repeats)
    b_ms, b_result = _median_ms(predicate_first, repeats)
    return [
        {"Filtering Style": "Nested / branch-heavy", "Median Time (ms)": a_ms,
         "Matches": len(a_result), "Correct IDs": a_result},
        {"Filtering Style": "Combined predicate", "Median Time (ms)": b_ms,
         "Matches": len(b_result), "Correct IDs": b_result},
    ]


def numpy_vectorized_experiment(records, max_price=60000, repeats=5):
    """Compare a NumPy columnar mask with the Python record scan."""
    prices = np.fromiter((int(p["price"]) for p in records), dtype=np.int64)
    stocks = np.fromiter((int(p["stock"]) for p in records), dtype=np.int64)
    laptops = np.fromiter((p["category"] == "Laptop" for p in records), dtype=np.bool_)
    ids = np.asarray([p["id"] for p in records], dtype=object)

    def vectorized():
        mask = laptops & (prices < max_price) & (stocks > 0)
        return ids[mask].tolist()

    def python_scan():
        return [p["id"] for p in records if p["category"] == "Laptop"
                and p["price"] < max_price and p["stock"] > 0]

    vector_ms, vector_result = _median_ms(vectorized, repeats)
    python_ms, python_result = _median_ms(python_scan, repeats)
    return [
        {"Method": "Python dictionary scan", "Median Time (ms)": python_ms,
         "Matches": len(python_result), "Correct IDs": python_result},
        {"Method": "NumPy columnar mask", "Median Time (ms)": vector_ms,
         "Matches": len(vector_result), "Correct IDs": vector_result},
    ]


def cache_block_trace(record_count, block_size=16):
    """Illustrative sequential block-read trace, not hardware-counter data."""
    blocks = (record_count + block_size - 1) // block_size
    return [{"Block": i + 1, "First Record": i * block_size,
             "Last Record": min((i + 1) * block_size - 1, record_count - 1)}
            for i in range(blocks)]


def hardware_guidance():
    return [
        {"Topic": "Cache hierarchy", "Project interpretation": "Sequential scans can reuse cache lines; scattered pointer/index access may cause more cache misses."},
        {"Topic": "Branch prediction", "Project interpretation": "Data-dependent filters can be harder to predict when match outcomes are irregular."},
        {"Topic": "SIMD", "Project interpretation": "Numeric columns in arrays are more suitable for vector operations than Python dictionaries; NumPy may use optimized native kernels."},
        {"Topic": "NUMA", "Project interpretation": "On multi-socket systems, memory local to the executing CPU can be faster; this project records a conceptual trace unless NUMA hardware is available."},
        {"Topic": "GPU", "Project interpretation": "GPU acceleration is useful for large parallel batches, but host-to-device transfer and launch overhead can outweigh benefits for small catalogues."},
    ]
