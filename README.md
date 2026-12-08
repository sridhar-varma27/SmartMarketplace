# Smart Marketplace — CO1 and CO2 Sessions 1–12

The Streamlit Smart Marketplace dashboard includes the original marketplace pages and integrated practical labs for CO1 Sessions 1–6 and CO2 Sessions 7–12.

## Run

From the inner `SmartMarketplace` project root:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run dashboard/app.py
```

Run the CO2 correctness tests:

```powershell
python -m unittest discover -s tests -v
```

Optional command-line baseline:

```powershell
python main.py
python performance.py
```

## CO1 — Sessions 1–6

The CO1 practicals remain in `src/session1_models.py` through `src/session6_model_selection.py`, with the dashboard at `dashboard/pages/co1_sessions.py`. They cover computational models, hardware performance, amortised analysis, fingerprints, profiling and model selection.

## CO2 — Sessions 7–12

| Session | Implementation | Dashboard evidence |
|---|---|---|
| 7. Range queries and lazy updates | `src/session7_range_queries.py` | Fenwick point updates/range sums; lazy segment-tree range additions/range sums; naive oracle cases |
| 8. Persistent catalogue snapshots | `src/session8_persistent_catalogue.py` | Path-copying persistent sum tree; V0/V1/V2 historical queries; full-copy comparison |
| 9. Suffix arrays and LCP | `src/session9_suffix_array.py` | Suffix array, LCP, document substring lookup and separator-boundary checks |
| 10. Suffix automata | `src/session10_suffix_automaton.py` | Per-document automata, suffix links, clone states and exact membership queries |
| 11. Category trees and dynamic forests | `src/session11_category_trees.py` | Heavy-light decomposition path sums; cycle-safe link/cut demonstration |
| 12. Offline query processing | `src/session12_offline_queries.py` | Mo's algorithm, window-movement count, square-root block distinct counts and naive oracle |

### Guided versus implemented components

- Session 9 uses direct suffix sorting for its small teaching fixture. DC3 construction (sorting, rank naming and merging) is a guided trace, not claimed as an implemented DC3 builder.
- Session 11 implements HLD path sums and a cycle-safe forest adapter. Link-cut-tree access/rotation/splay operations remain a guided trace, not a production link-cut tree.
- Session 8 implements path copying. Fat-node persistence is a guided comparison.
- Each dashboard session includes an `L07_T07` through `L12_T12` artifact summary with fixture, implementation/trace, expected-versus-observed evidence and an individual explanation.

## Data and reproducibility

- The original ten products and twenty-record hand-trace fixture are preserved.
- `generate_catalogue(1000)` creates a deterministic 1,000-product fixture with seed 42.
- CO2 tests compare data structures and query adapters against simple oracle implementations, including boundary ranges, overlapping updates, old-version queries, separator-crossing substrings, cycle rejection and offline distinct counts.
- Timing and performance claims should be measured on the machine running the project; the dashboard does not invent benchmark results.

## Project structure additions

- `dashboard/pages/co2_sessions.py`
- `src/session7_range_queries.py`
- `src/session8_persistent_catalogue.py`
- `src/session9_suffix_array.py`
- `src/session10_suffix_automaton.py`
- `src/session11_category_trees.py`
- `src/session12_offline_queries.py`
- `tests/test_co2_sessions.py`
