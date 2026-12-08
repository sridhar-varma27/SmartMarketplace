import pandas as pd
import plotly.express as px
import streamlit as st

from data.products import generate_catalogue
from src.session1_models import scan_cost_models


def render():
    st.title(":material/speed: Algorithm Performance")
    st.write("Run reproducible catalogue benchmarks and inspect theoretical cost estimates.")
    sizes = [100, 1000, 10000, 100000]
    if st.button("Run baseline benchmarks"):
        rows = []
        for size in sizes:
            dataset = generate_catalogue(size)
            import statistics
            import time
            samples = []
            for _ in range(5):
                start = time.perf_counter()
                matches = [p for p in dataset if p["category"] == "Laptop" and p["price"] < 60000 and p["stock"] > 0]
                samples.append((time.perf_counter() - start) * 1000)
            rows.append({"Dataset Size": size, "Comparisons": len(dataset),
                         "Matches": len(matches), "Median Time (ms)": statistics.median(samples)})
        st.session_state.performance_benchmarks = rows
    if "performance_benchmarks" in st.session_state:
        df = pd.DataFrame(st.session_state.performance_benchmarks)
        c1, c2, c3 = st.columns(3)
        c1.metric("Largest Dataset", f"{df['Dataset Size'].max():,}")
        c2.metric("Maximum Comparisons", f"{df['Comparisons'].max():,}")
        c3.metric("Largest Median Time", f"{df['Median Time (ms)'].max():.4f} ms")
        st.dataframe(df, hide_index=True, width="stretch")
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(px.line(df, x="Dataset Size", y="Comparisons", markers=True,
                                    title="Dataset Size vs Comparisons", template="simple_white"), width="stretch")
        with c2:
            st.plotly_chart(px.line(df, x="Dataset Size", y="Median Time (ms)", markers=True,
                                    title="Dataset Size vs Median Time", template="simple_white"), width="stretch")
    else:
        st.info("Select 'Run baseline benchmarks' to generate fresh measurements on this computer.")
    st.markdown("---")
    st.subheader("Session 1 analytical cost estimates")
    st.dataframe(pd.DataFrame([scan_cost_models(n) for n in sizes]), hide_index=True, width="stretch")
    st.markdown("### Complexity")
    c1, c2 = st.columns(2)
    c1.markdown("**Time:** `O(n)` — the scan examines every record in the worst case.")
    c2.markdown("**Auxiliary working space:** `O(1)` excluding the result list; output storage is `O(k)` for k matches.")
    st.caption("All timing results are local measurements and vary with CPU, Python build, operating-system load and cache state. The cost table is an analytical model, not a measured hardware profile.")
