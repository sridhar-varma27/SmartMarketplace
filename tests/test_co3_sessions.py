import random
import unittest
from collections import Counter

from src.session13_bloom_filters import BloomFilter, CountingBloomFilter, ScalableBloomFilter, CuckooFilter
from src.session14_hyperloglog import HyperLogLog
from src.session15_count_min_sketch import CountMinSketch
from src.session16_tdigest import TDigest
from src.session17_similarity import (shingles, jaccard_similarity, lsh_candidate_pairs,
                                      simhash, hamming_distance)
from src.session18_heavy_hitters import MisraGries, SpaceSaving, exact_top_k


class CO3AlgorithmTests(unittest.TestCase):
    def test_bloom_no_false_negatives_and_measure_false_positives(self):
        bloom = BloomFilter(500, 0.01)
        inserted = [f"P{i}" for i in range(500)]
        for item in inserted:
            bloom.add(item)
        self.assertTrue(all(bloom.might_contain(item) for item in inserted))
        absent = [f"X{i}" for i in range(1000)]
        observed = sum(bloom.might_contain(item) for item in absent) / len(absent)
        self.assertLess(observed, 0.05)

    def test_counting_bloom_deletion_and_scalable_growth(self):
        counting = CountingBloomFilter(100, 0.01)
        counting.add("P1"); counting.add("P2")
        self.assertTrue(counting.remove("P1"))
        self.assertFalse(counting.might_contain("P1"))
        scalable = ScalableBloomFilter(10, 0.01)
        for i in range(45):
            scalable.add(f"P{i}")
        self.assertGreater(len(scalable.filters), 1)
        self.assertTrue(all(scalable.might_contain(f"P{i}") for i in range(45)))

    def test_cuckoo_insert_lookup_delete(self):
        cuckoo = CuckooFilter(capacity=200, seed=11)
        inserted = [f"P{i}" for i in range(220)]
        self.assertTrue(all(cuckoo.add(item) for item in inserted))
        self.assertTrue(all(cuckoo.might_contain(item) for item in inserted))
        self.assertGreater(cuckoo.relocation_swaps, 0)
        self.assertTrue(cuckoo.remove("P10"))
        self.assertFalse(cuckoo.might_contain("P10"))

    def test_hyperloglog_estimate_and_merge(self):
        left = HyperLogLog(10); right = HyperLogLog(10)
        left.update(range(0, 5000)); right.update(range(2500, 7500))
        left.merge(right)
        estimate = left.estimate()
        self.assertLess(abs(estimate - 7500) / 7500, 0.12)
        self.assertEqual(left.register_count, 1024)
        for seed in range(5):
            rng = random.Random(seed)
            values = rng.sample(range(10_000_000), 5000)
            trial = HyperLogLog(10)
            trial.update(values)
            self.assertLess(abs(trial.estimate() - len(values)) / len(values), 0.12)

    def test_count_min_sketch_never_underestimates(self):
        rng = random.Random(17)
        stream = [rng.choice(["laptop", "mobile", "mouse", "tablet"]) for _ in range(5000)]
        exact = Counter(stream)
        sketch = CountMinSketch(0.02, 0.01)
        for item in stream:
            sketch.add(item)
        for item, count in exact.items():
            self.assertGreaterEqual(sketch.estimate(item), count)
            self.assertLessEqual(sketch.estimate(item) - count, 80)
        collision_sketch = CountMinSketch(epsilon=0.9, delta=0.5)
        collision_sketch.add("popular-query", 100)
        popular_index = next(collision_sketch._indexes("popular-query"))
        rare_query = next(f"rare-{i}" for i in range(1000)
                          if next(collision_sketch._indexes(f"rare-{i}")) == popular_index)
        collision_sketch.add(rare_query)
        self.assertGreater(collision_sketch.estimate(rare_query), 1)

    def test_tdigest_tail_quantiles(self):
        values = list(range(1, 10001))
        digest = TDigest(compression=100)
        digest.update(values)
        self.assertLess(abs(digest.quantile(0.50) - 5000.5), 150)
        self.assertLess(abs(digest.quantile(0.95) - 9500.5), 100)
        self.assertLess(abs(digest.quantile(0.99) - 9900.5), 100)
        self.assertLess(digest.centroid_count, len(values))

    def test_minhash_lsh_and_simhash_candidates(self):
        docs = {
            "A": "lightweight laptop for programming and study",
            "B": "lightweight laptop for programming and studies",
            "C": "wireless mouse accessory for desktop",
        }
        tokens_a = shingles(docs["A"], 2)
        tokens_b = shingles(docs["B"], 2)
        self.assertGreater(jaccard_similarity(tokens_a, tokens_b), 0.5)
        candidate_docs = {key: shingles(value, 2) for key, value in docs.items()}
        candidates, _ = lsh_candidate_pairs(candidate_docs, num_hashes=64, bands=16)
        self.assertIn(("A", "B"), candidates)
        self.assertLessEqual(hamming_distance(simhash(docs["A"]), simhash(docs["B"])), 12)

    def test_heavy_hitters_against_exact_counts(self):
        stream = ["laptop"] * 100 + ["mobile"] * 60 + ["mouse"] * 30 + ["tablet"] * 5
        mg = MisraGries(3); ss = SpaceSaving(3)
        for item in stream:
            mg.add(item); ss.add(item)
        self.assertIn("laptop", mg.candidates())
        self.assertIn("mobile", mg.candidates())
        self.assertIn("laptop", ss.candidates())
        self.assertEqual(exact_top_k(stream, 2), [("laptop", 100), ("mobile", 60)])


if __name__ == "__main__":
    unittest.main()
