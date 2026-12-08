import pandas as pd
import plotly.express as px
import streamlit as st

from data.products import generate_catalogue, hand_trace_products
from src.session1_models import scan_cost_models, hand_trace, verify_search
from src.session2_hardware import (memory_layout_experiment, filtering_experiment,
                                   cache_block_trace, hardware_guidance,
                                   numpy_vectorized_experiment)
from src.session3_amortized import run_growth_experiment, accounting_explanation
from src.session4_fingerprints import collision_demo, naive_pair_comparisons
from src.session5_profiling import compare_search_strategies
from src.session6_model_selection import choose_strategy, crossover_table


def render():
    st.title(":material/school: CO1 — Six Session Practical Lab")
    st.write("One integrated set of executable experiments for Sessions 1–6. Measured timings are generated on the current machine; model estimates and guided hardware traces are labelled separately.")
    tabs = st.tabs(["S1 · Models & Baseline", "S2 · Hardware", "S3 · Amortised",
                    "S4 · Fingerprints", "S5 · Profiling", "S6 · Model Selection"])

    with tabs[0]:
        st.subheader("Session 1 — Computational models and project baseline")
        st.markdown("Trace the exact in-stock Laptop search below ₹60,000 on the 20-record fixture.")
        trace = pd.DataFrame(hand_trace(hand_trace_products, "Laptop", 60000))
        st.dataframe(trace, hide_index=True, width="stretch")
        result = verify_search(hand_trace_products, "Laptop", 60000)
        c1, c2, c3 = st.columns(3)
        c1.metric("Records scanned", len(hand_trace_products))
        c2.metric("Comparisons", result["comparisons"])
        c3.metric("Correctness", "PASS" if result["correct"] else "FAIL")
        st.caption("Returned IDs: " + (", ".join(result["result_ids"]) or "None"))
        st.markdown("**Cost-model comparison**")
        block_size = st.number_input("Records per external-memory block (B)", 1, 1024, 64)
        processors = st.number_input("PRAM processors (P)", 1, 256, 4)
        sizes = [20, 1000, 10000, 100000]
        costs = pd.DataFrame([scan_cost_models(n, block_size, processors) for n in sizes])
        st.dataframe(costs, hide_index=True, width="stretch")
        st.info("RAM counts record checks. External-memory and cache-oblivious columns estimate sequential block transfers. PRAM work is total operations; the span shown is a simple chunked-scan estimate, not a measured parallel runtime.")

    with tabs[1]:
        st.subheader("Session 2 — Hardware performance bottlenecks")
        size = st.select_slider("Synthetic catalogue size", options=[100, 1000, 10000, 100000], value=10000)
        dataset = generate_catalogue(size)
        repeats = st.select_slider("Repeated timing trials", options=[3, 5, 7], value=5)
        if st.button("Run Session 2 experiments", key="run_s2"):
            st.session_state.s2_memory = memory_layout_experiment(dataset, repeats)
            st.session_state.s2_filter = filtering_experiment(dataset, repeats=repeats)
            st.session_state.s2_numpy = numpy_vectorized_experiment(dataset, repeats=repeats)
        if "s2_memory" in st.session_state:
            st.markdown("**Sequential versus indirect access**")
            st.dataframe(pd.DataFrame(st.session_state.s2_memory), hide_index=True, width="stretch")
            st.markdown("**Filtering patterns**")
            filt = pd.DataFrame(st.session_state.s2_filter)
            st.dataframe(filt.drop(columns=["Correct IDs"]), hide_index=True, width="stretch")
            st.success("Both filtering approaches returned identical IDs." if st.session_state.s2_filter[0]["Correct IDs"] == st.session_state.s2_filter[1]["Correct IDs"] else "Result mismatch detected.")
            st.markdown("**SIMD suitability: Python scan versus NumPy columnar mask**")
            numpy_df = pd.DataFrame(st.session_state.s2_numpy)
            st.dataframe(numpy_df.drop(columns=["Correct IDs"]), hide_index=True, width="stretch")
            st.success("NumPy and Python returned identical IDs." if st.session_state.s2_numpy[0]["Correct IDs"] == st.session_state.s2_numpy[1]["Correct IDs"] else "Result mismatch detected.")
        st.markdown("**Illustrative cache-block trace**")
        block_size = st.number_input("Records per cache/block unit", 1, 256, 16, key="s2_block")
        st.dataframe(pd.DataFrame(cache_block_trace(min(size, 128), block_size)), hide_index=True, width="stretch")
        st.markdown("**Hardware interpretation (guided, not measured on this machine)**")
        st.dataframe(pd.DataFrame(hardware_guidance()), hide_index=True, width="stretch")
        st.caption("Python list traversal does not expose physical cache misses or machine branches. NumPy columnar operations run in native code and may use SIMD, but this benchmark does not prove which instructions ran. Use hardware counters/profiler tools for actual cache, branch and SIMD measurements. NUMA/GPU items are guided analysis unless matching hardware and tools are available.")

    with tabs[2]:
        st.subheader("Session 3 — Amortised analysis of growing event storage")
        count = st.slider("Number of appends", 8, 256, 64, step=8)
        history, summary = run_growth_experiment(count)
        c1, c2, c3 = st.columns(3)
        c1.metric("Appends", summary["appends"])
        c2.metric("Total copied items", summary["total_copies"])
        c3.metric("Total actual cost", summary["total_actual_cost"])
        growth_df = pd.DataFrame(history)
        st.dataframe(growth_df, hide_index=True, width="stretch")
        fig = px.line(growth_df, x="Append", y="Capacity", markers=True,
                      title="Dynamic-array capacity doubling", template="simple_white")
        st.plotly_chart(fig, width="stretch")
        st.write(accounting_explanation())
        st.info("A single append can copy many elements during resizing. Across n appends, total copying is linear, so amortised append cost is O(1).")

    with tabs[3]:
        st.subheader("Session 4 — Expected complexity and fingerprints")
        bits = st.slider("Fingerprint width (bits)", 1, 16, 2)
        sample, result = collision_demo(bits)
        st.write(f"Naive pairwise comparisons for {len(sample)} records: **{naive_pair_comparisons(sample)}**")
        st.write(f"Distinct fingerprint buckets: **{result['bucket_count']}**")
        st.markdown("**Fingerprint collision buckets (candidates only)**")
        if result["collision_buckets"]:
            st.dataframe(pd.DataFrame(result["collision_buckets"]), hide_index=True, width="stretch")
        else:
            st.info("No bucket collisions for this fingerprint width and fixture.")
        st.markdown("**Exact duplicates after verification**")
        if result["verified_duplicate_groups"]:
            rows = [{"Product ID": p["id"], "Title": p["title"]}
                    for group in result["verified_duplicate_groups"] for p in group]
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        else:
            st.write("No exact duplicate groups found.")
        st.warning("A fingerprint match is only a candidate. Always compare normalized full text before merging records. Tiny fingerprints deliberately create collisions for this exercise.")

    with tabs[4]:
        st.subheader("Session 5 — Profiling-driven optimisation")
        size = st.select_slider("Catalogue size for profiling", options=[100, 1000, 10000, 100000], value=10000, key="s5_size")
        category = st.selectbox("Search category", ["Laptop", "Mobile", "Accessories"], key="s5_category")
        if st.button("Profile baseline and indexed search", key="run_s5"):
            data = generate_catalogue(size)
            st.session_state.s5_result = compare_search_strategies(data, category, 60000)
        if "s5_result" in st.session_state:
            r = st.session_state.s5_result
            c1, c2, c3 = st.columns(3)
            c1.metric("Baseline median", f"{r['baseline_ms']:.4f} ms")
            c2.metric("Indexed query median", f"{r['indexed_query_ms']:.4f} ms")
            c3.metric("Index build", f"{r['index_build_ms']:.4f} ms")
            st.dataframe(pd.DataFrame([
                {"Strategy": "Full linear scan", "Time (ms)": r["baseline_ms"], "Candidates examined": r["baseline_records_examined"]},
                {"Strategy": "Category index query", "Time (ms)": r["indexed_query_ms"], "Candidates examined": r["indexed_candidates_examined"]},
                {"Strategy": "Index build + one query", "Time (ms)": r["index_total_cost_ms"], "Candidates examined": size},
            ]), hide_index=True, width="stretch")
            st.success("Both strategies returned identical product IDs." if r["correct"] else "Correctness mismatch: inspect implementation.")
            st.caption("The index is built once. For a fair repeated-query comparison, include its build cost and amortise it over the expected number of queries.")
        st.info("This is a controlled comparison of one optimisation (category index). It is not assumed to be faster for every catalogue size or query count.")

    with tabs[5]:
        st.subheader("Session 6 — Choosing a computational model")
        n = st.number_input("Catalogue size", min_value=10, max_value=1000000, value=10000, step=1000)
        q = st.number_input("Expected queries between catalogue rebuilds", min_value=1, max_value=1000000, value=100)
        fraction = st.slider("Estimated fraction in selected category", 0.01, 1.0, 0.25)
        recommendation = choose_strategy(n, q, fraction)
        st.metric("Workload-based starting choice", recommendation["recommended_strategy"])
        st.write(recommendation["reason"])
        st.caption(recommendation["warning"])
        st.markdown("**Illustrative work estimates**")
        st.dataframe(pd.DataFrame(crossover_table()), hide_index=True, width="stretch")
        st.markdown("**Milestone 1 release checklist**")
        for item in ["Exact search agrees with the correctness oracle", "RAM and block-transfer assumptions documented", "Memory-layout and filtering experiments recorded", "Dynamic-array copies and amortised bound explained", "Fingerprint collisions verified using exact text", "Profile before/after and index build cost reported", "Final strategy justified using workload and measured evidence"]:
            st.checkbox(item, key="m1_" + item[:18])
