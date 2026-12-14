# Smart Marketplace — Search, Catalogue and Real-Time Analytics

The Streamlit Smart Marketplace dashboard combines catalogue management, search optimization, historical data services and compact approximate analytics.

## Run

From the project root:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run dashboard/app.py
```

Run the algorithm correctness tests:

```powershell
python -m unittest discover -s tests -v
```

Optional command-line utilities:

```powershell
python main.py
python performance.py
```

## Search and catalogue foundations

The dashboard includes product search, inventory management, duplicate review, marketplace analytics, performance measurement and the earlier search/data-service implementations.

## Approximate analytics components

| Capability | Implementation | Dashboard evidence |
|---|---|---|
| Catalogue membership | `src/session13_bloom_filters.py` | Bloom filter sizing, observed false-positive rate, scalable growth, counting-filter deletion and Cuckoo insertion/relocation/deletion |
| Unique visitors | `src/session14_hyperloglog.py` | Cardinality estimate, relative error, register count and merge |
| Search frequency | `src/session15_count_min_sketch.py` | Width/depth from epsilon/delta, point-frequency estimates and overcount comparison |
| Tail latency | `src/session16_tdigest.py` | p50/p95/p99 comparison with exact quantiles, centroid count and empirical error |
| Similar descriptions | `src/session17_similarity.py` | Shingles, Jaccard similarity, MinHash signatures, LSH candidates, SimHash and Hamming distance |
| Frequent items | `src/session18_heavy_hitters.py` | Misra–Gries and Space-Saving candidates compared with exact top-k counts |

### Guarantees and implementation notes

- A standard Bloom filter can return false positives but has no false negatives for correctly inserted items. It cannot safely delete an item because bits may be shared.
- Counting Bloom deletion is intended for known inserted items. Counter saturation is guarded; deletion of an unknown key must not be used as an authoritative operation.
- The scalable Bloom filter adds layers as capacity is reached. The Cuckoo filter stores fingerprints in buckets, supports deletion, and can reject an insertion if bounded relocation fails.
- HyperLogLog is approximate and merge requires matching precision.
- Count-Min Sketch supports nonnegative frequency updates and can overestimate due to collisions; it does not enumerate heavy hitters.
- The t-digest implementation is a compact centroid-based educational approximation. Its displayed quantile errors are empirical, not a universal strict bound.
- MinHash/LSH and SimHash generate candidates, not verified duplicate decisions. Exact similarity or catalogue review remains necessary.
- Misra–Gries and Space-Saving retain bounded-memory frequent-item candidates. Their counters are summaries, not exact frequencies; use exact counts when final ordering must be authoritative.

## Reproducibility

- Synthetic streams use fixed seeds where applicable.
- Dashboard comparisons show observed values against exact fixtures or exact reference counts.
- Probabilistic estimates and timings vary with parameters, data and runtime. The UI distinguishes measured observations from theoretical guarantees.
- Run `python -m unittest discover -s tests -v` to check the algorithm implementations against reference behavior.

## Implementation files

- `dashboard/pages/approximate_analytics.py`
- `src/session13_bloom_filters.py`
- `src/session14_hyperloglog.py`
- `src/session15_count_min_sketch.py`
- `src/session16_tdigest.py`
- `src/session17_similarity.py`
- `src/session18_heavy_hitters.py`
- `tests/test_co3_sessions.py`
