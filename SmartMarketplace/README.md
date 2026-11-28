# Smart Marketplace — CO1 Sessions 1–6

This release extends the existing Streamlit Smart Marketplace baseline with executable practicals for all six CO1 sessions. It keeps the existing dashboard pages and adds a **CO1 Sessions** page with six tabs.

## Run

From the `SmartMarketplace` project root:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run dashboard/app.py
```

Optional command-line summaries:

```powershell
python main.py
python performance.py
```

## CO1 implementation map

| Session | Implementation | Evidence in dashboard |
|---|---|---|
| 1. Computational models and project baseline | `src/session1_models.py`, `src/linear_search.py` | 20-record hand trace, correctness oracle, RAM/block/PRAM/cache-oblivious estimates |
| 2. Hardware performance bottlenecks | `src/session2_hardware.py` | Sequential/indirect access, filtering timings, NumPy columnar mask, block trace, cache/SIMD/NUMA/GPU interpretation |
| 3. Amortised analysis | `src/session3_amortized.py` | Doubling array, resize-copy log, potential function and aggregate copy count |
| 4. Expected complexity and fingerprints | `src/session4_fingerprints.py` | Small fingerprint width creates collisions; exact text verification prevents false duplicate merges |
| 5. Profiling-driven optimisation | `src/session5_profiling.py` | Baseline scan versus category-indexed search, index construction cost, correctness comparison |
| 6. Choosing a computational model | `src/session6_model_selection.py` | Workload-based starting recommendation and crossover work estimates |

## Data

`data/products.py` retains the original ten products, adds the required description and version fields, creates a deterministic 20-record hand-trace fixture, and provides a seeded 1,000+ product catalogue generator.

## Measurement notes

- Timings are measured locally with `time.perf_counter()` and median repeated trials.
- Analytical RAM, block-transfer, PRAM and cache-oblivious values are model estimates, not physical hardware counters.
- Python-level filtering comparisons do not prove branchless machine code or SIMD execution.
- NUMA and GPU are discussed through guided interpretation unless the machine has suitable hardware and profiling tools.
- Fingerprint collisions are candidate matches only; exact normalized text is always checked before declaring duplicates.
- The category index has a build cost. Compare that cost against the expected number of queries before selecting it.
