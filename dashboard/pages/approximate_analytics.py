import random
from collections import Counter

import pandas as pd
import plotly.express as px
import streamlit as st

from data.products import products, generate_catalogue
from src.session13_bloom_filters import BloomFilter, CountingBloomFilter, ScalableBloomFilter, CuckooFilter
from src.session14_hyperloglog import HyperLogLog
from src.session15_count_min_sketch import CountMinSketch
from src.session16_tdigest import TDigest
from src.session17_similarity import (shingles, jaccard_similarity, lsh_candidate_pairs,
                                      simhash_candidate_pairs, hamming_distance)
from src.session18_heavy_hitters import MisraGries, SpaceSaving, exact_top_k


def _build_stream(seed=42, size=5000):
    rng = random.Random(seed)
    choices = ["lightweight laptop", "gaming laptop", "wireless mouse",
               "android phone", "programming laptop", "wireless keyboard",
               "budget laptop", "smartphone camera"]
    weights = [30, 8, 18, 12, 20, 5, 10, 7]
    return rng.choices(choices, weights=weights, k=size)


def render():
    st.title(":material/insights: Approximate Analytics")
    st.write("Compact probabilistic structures for catalogue ingestion, visitor analytics, search trends, latency monitoring and duplicate review.")
    tabs = st.tabs(["Catalogue Membership", "Unique Visitors", "Query Frequency",
                    "Latency Percentiles", "Similar Products", "Popular Items"])

    with tabs[0]:
        st.subheader("Fast catalogue membership checks")
        st.write("Use a Bloom filter to avoid many unnecessary exact ID lookups. A positive result is only a candidate; the database remains authoritative.")
        capacity = st.slider("Expected catalogue IDs", 100, 5000, 1000, step=100)
        error_rate = st.select_slider("Target false-positive rate", options=[0.005, 0.01, 0.02, 0.05, 0.1], value=0.01)
        sample = generate_catalogue(capacity)
        bloom = BloomFilter(capacity, error_rate)
        for product in sample:
            bloom.add(product["id"])
        absent = [f"NEW-{i:05d}" for i in range(1000)]
        false_positives = sum(bloom.might_contain(item) for item in absent)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Inserted IDs", capacity)
        c2.metric("Bit array size", f"{bloom.bit_count:,} bits")
        c3.metric("Memory", f"{bloom.memory_bytes:,} bytes")
        c4.metric("Observed false positives", f"{false_positives / len(absent):.2%}")
        st.caption(f"Configured target: {error_rate:.2%} · Hash functions: {bloom.hash_count} · False negatives on inserted IDs: 0")
        st.markdown("**Capacity growth and deletion variants**")
        scalable = ScalableBloomFilter(100, error_rate)
        for i in range(350):
            scalable.add(f"SKU-{i}")
        counting = CountingBloomFilter(100, error_rate)
        counting.add("SKU-DELETE"); counting.add("SKU-KEEP")
        deleted = counting.remove("SKU-DELETE")
        cuckoo = CuckooFilter(capacity=200, seed=11)
        cuckoo_results = [cuckoo.add(f"CUCKOO-{i}") for i in range(220)]
        cuckoo_added = all(cuckoo_results)
        cuckoo_deleted = cuckoo.remove("CUCKOO-10")
        c1, c2, c3 = st.columns(3)
        c1.metric("Scalable filter layers", len(scalable.filters))
        c2.metric("Counting deletion", "Removed" if deleted else "Not removed")
        c3.metric("Cuckoo deletion", "Removed" if cuckoo_deleted else "Not removed")
        st.caption(f"Scalable filter retained all inserted IDs: {all(scalable.might_contain(f'SKU-{i}') for i in range(350))}. Cuckoo insertion succeeded: {cuckoo_added}; relocation swaps: {cuckoo.relocation_swaps}. Ordinary Bloom filters cannot safely delete because bits may be shared by other items.")
        st.info("Counting-filter counters can overflow; this implementation refuses deletion when a relevant counter is saturated. Cuckoo filters store fingerprints in buckets and may relocate entries; insertion can fail when relocation is exhausted.")

    with tabs[1]:
        st.subheader("Approximate unique visitors")
        visitor_count = st.slider("Distinct visitor IDs in test stream", 1000, 50000, 10000, step=1000)
        precision = st.select_slider("Register precision", options=[8, 9, 10, 11, 12], value=10)
        visitors = [f"visitor-{i}" for i in range(visitor_count)]
        visitors += [f"visitor-{i}" for i in range(visitor_count // 2)]
        hll = HyperLogLog(precision)
        hll.update(visitors)
        estimate = hll.estimate()
        relative_error = abs(estimate - visitor_count) / visitor_count
        c1, c2, c3 = st.columns(3)
        c1.metric("Exact unique visitors", f"{visitor_count:,}")
        c2.metric("HyperLogLog estimate", f"{estimate:,}")
        c3.metric("Relative error", f"{relative_error:.2%}")
        st.caption(f"Registers: {hll.register_count:,} · Register storage in this implementation: {hll.register_count:,} integer slots.")
        left, right = st.columns(2)
        left.write("The repeated half of the stream does not increase the exact unique count.")
        other = HyperLogLog(precision)
        other.update([f"visitor-{i}" for i in range(visitor_count // 2, visitor_count + visitor_count // 2)])
        merged = HyperLogLog(precision)
        merged.update([f"visitor-{i}" for i in range(visitor_count // 2)])
        merged.merge(other)
        right.metric("Merged estimate", f"{merged.estimate():,}")
        st.caption("HyperLogLog estimates cardinality; it does not retain visitor identities. Merge requires matching precision.")

    with tabs[2]:
        st.subheader("Search-query frequency estimates")
        epsilon = st.select_slider("Additive error parameter (epsilon)", options=[0.01, 0.02, 0.05, 0.1], value=0.02)
        delta = st.select_slider("Failure probability parameter (delta)", options=[0.001, 0.01, 0.05, 0.1], value=0.01)
        stream = _build_stream()
        sketch = CountMinSketch(epsilon, delta)
        exact = Counter(stream)
        for query in stream:
            sketch.add(query)
        rows = [{"Search query": query, "Exact count": count,
                 "Estimated count": sketch.estimate(query),
                 "Overestimate": sketch.estimate(query) - count}
                for query, count in exact.most_common()]
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        c1, c2, c3 = st.columns(3)
        c1.metric("Stream updates", f"{len(stream):,}")
        c2.metric("Sketch dimensions", f"{sketch.width} × {sketch.depth}")
        c3.metric("Counter cells", f"{sketch.memory_counters:,}")
        collision_sketch = CountMinSketch(epsilon=0.9, delta=0.5)
        collision_sketch.add("popular-query", 100)
        popular_index = next(collision_sketch._indexes("popular-query"))
        rare_query = next(f"rare-{i}" for i in range(1000)
                          if next(collision_sketch._indexes(f"rare-{i}")) == popular_index)
        collision_sketch.add(rare_query)
        st.caption(f"Rare-key collision example: exact count for {rare_query} is 1, while the deliberately narrow sketch estimates {collision_sketch.estimate(rare_query)} due to a collision.")
        st.caption("For nonnegative updates, Count-Min estimates do not undercount. The standard additive guarantee is approximately epsilon × total count with probability at least 1 − delta.")

    with tabs[3]:
        st.subheader("Tail latency monitoring")
        rng = random.Random(23)
        latencies = [max(1, rng.gauss(45, 12)) for _ in range(9500)]
        latencies += [rng.uniform(100, 350) for _ in range(500)]
        compression = st.slider("Digest compression", 20, 200, 100, step=10)
        digest = TDigest(compression)
        digest.update(latencies)
        exact_values = sorted(latencies)
        def exact_quantile(q):
            position = q * (len(exact_values) - 1)
            lower = int(position)
            upper = min(lower + 1, len(exact_values) - 1)
            fraction = position - lower
            return exact_values[lower] * (1 - fraction) + exact_values[upper] * fraction
        rows = []
        for q, label in [(0.50, "p50"), (0.95, "p95"), (0.99, "p99")]:
            actual = exact_quantile(q)
            estimated = digest.quantile(q)
            rows.append({"Percentile": label, "Exact (ms)": round(actual, 2),
                         "Digest estimate (ms)": round(estimated, 2),
                         "Absolute error (ms)": round(abs(actual - estimated), 2)})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        c1, c2, c3 = st.columns(3)
        c1.metric("Requests sampled", f"{len(latencies):,}")
        c2.metric("Centroids retained", digest.centroid_count)
        c3.metric("Estimated centroid memory", f"{digest.memory_bytes_estimate:,} bytes")
        st.plotly_chart(px.histogram(x=latencies, nbins=50, labels={"x": "Response time (ms)"},
                                     title="Simulated marketplace response-time distribution",
                                     template="simple_white"), width="stretch")
        st.caption("The displayed errors are empirical for this generated stream and compression setting. t-digest is useful for practical tail quantiles but does not provide a universal strict error bound.")

    with tabs[4]:
        st.subheader("Near-duplicate product descriptions")
        docs = {p["id"]: p["description"] for p in products}
        docs.update({
            "P201": "Lightweight laptop for programming and study",
            "P202": "Wireless mouse accessory for desktop computers",
            "P203": "Business notebook for programming and office work",
            "P205": "Lightweight laptop for programming and studies",
        })
        docs["P204"] = docs["P101"] + " with excellent battery life"
        num_hashes = st.select_slider("MinHash signature size", options=[32, 64, 96, 128], value=64)
        bands = st.select_slider("LSH bands", options=[4, 8, 16], value=16)
        if num_hashes % bands:
            st.warning("Choose a band count that divides the signature size.")
        else:
            shingle_sets = {key: shingles(value, 2) for key, value in docs.items()}
            lsh_pairs, _ = lsh_candidate_pairs(shingle_sets, num_hashes, bands)
            sim_distance = st.slider("Maximum SimHash Hamming distance", 4, 20, 16)
            sim_pairs, _ = simhash_candidate_pairs(docs, max_distance=sim_distance)
            verified = []
            for first, second in lsh_pairs:
                similarity = jaccard_similarity(shingle_sets[first], shingle_sets[second])
                if similarity >= 0.25:
                    verified.append({"Product 1": first, "Product 2": second,
                                     "Jaccard similarity": f"{similarity:.2%}"})
            st.markdown("**Candidate quality against labelled edited pairs**")
            expected_pairs = {("P101", "P204"), ("P201", "P205")}
            lsh_verified_pairs = {(row["Product 1"], row["Product 2"]) for row in verified}
            sim_candidate_pairs = {(first, second) for first, second, _ in sim_pairs}
            def quality(found):
                true_positive = len(found & expected_pairs)
                precision = true_positive / len(found) if found else 0.0
                recall = true_positive / len(expected_pairs)
                return precision, recall
            lsh_precision, lsh_recall = quality(lsh_verified_pairs)
            sim_precision, sim_recall = quality(sim_candidate_pairs)
            q1, q2 = st.columns(2)
            q1.metric("MinHash/LSH precision", f"{lsh_precision:.1%}")
            q1.metric("MinHash/LSH recall", f"{lsh_recall:.1%}")
            q2.metric("SimHash precision", f"{sim_precision:.1%}")
            q2.metric("SimHash recall", f"{sim_recall:.1%}")
            st.caption("The labelled edited pairs are P101/P204 and P201/P205. Precision and recall are measured against this small demonstration fixture, not a production benchmark.")
            st.markdown("**MinHash + LSH candidates after exact Jaccard verification**")
            if verified:
                st.dataframe(pd.DataFrame(verified), hide_index=True, width="stretch")
            else:
                st.info("No LSH candidates passed the exact similarity threshold for this setting.")
            st.markdown("**SimHash candidates**")
            sim_rows = [{"Product 1": a, "Product 2": b, "Hamming distance": d}
                        for a, b, d in sim_pairs]
            if sim_rows:
                st.dataframe(pd.DataFrame(sim_rows), hide_index=True, width="stretch")
            else:
                st.info("No SimHash candidates at this Hamming-distance threshold.")
            st.caption("MinHash estimates Jaccard similarity of token shingles; LSH retrieves candidates. SimHash uses Hamming distance. Neither candidate method proves two listings are duplicates; exact review remains necessary.")

    with tabs[5]:
        st.subheader("Frequent products and search queries")
        stream = _build_stream(seed=42, size=10000)
        capacity = st.slider("Candidate counter capacity", 2, 10, 5)
        mg = MisraGries(capacity)
        ss = SpaceSaving(capacity)
        for item in stream:
            mg.add(item)
            ss.add(item)
        exact = exact_top_k(stream, 10)
        rows = [{"Query": item, "Exact frequency": count,
                 "Misra–Gries candidate": item in mg.candidates(),
                 "Space-Saving estimate": ss.candidates().get(item, 0)}
                for item, count in exact]
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        c1, c2, c3 = st.columns(3)
        c1.metric("Stream size", f"{len(stream):,}")
        c2.metric("Misra–Gries retained", len(mg.candidates()))
        c3.metric("Space-Saving retained", len(ss.candidates()))
        st.caption("Misra–Gries retains candidates with a deterministic frequency threshold guarantee. Space-Saving estimates frequent-item counts with bounded counters. Verify candidates against exact counts when correctness is required.")
