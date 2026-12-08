import pandas as pd
import streamlit as st

from data.products import hand_trace_products, generate_catalogue
from src.session7_range_queries import FenwickTree, LazySegmentTree, run_range_oracle
from src.session8_persistent_catalogue import persistence_demo
from src.session9_suffix_array import suffix_demo
from src.session10_suffix_automaton import automaton_demo
from src.session11_category_trees import category_demo
from src.session12_offline_queries import offline_demo

def render():
    st.title(":material/account_tree: Advanced Catalogue Data Services")
    st.write("Explore range analytics, historical catalogue snapshots, description search, category relationships and batch analytics. Implemented algorithms are distinguished from guided technical explanations.")
    tabs=st.tabs(["Range Analytics","Version History","Description Search","Fast Text Lookup","Category Insights","Batch Analytics"])
    with tabs[0]:
        st.subheader("Range Analytics and Updates")
        values=[3,1,4,1,5,9,2,6]
        st.caption("Fixture: daily sales totals [3, 1, 4, 1, 5, 9, 2, 6].")
        st.dataframe(pd.DataFrame(run_range_oracle()),hide_index=True,width="stretch")
        left,right=st.slider("Inclusive query range",0,len(values)-1,(2,5))
        st.metric("Fenwick range sum",FenwickTree(values).range_sum(left,right))
        tree=LazySegmentTree(values)
        tree.range_add(1,4,3)
        st.metric("After range add +3 to days 2–5, total",tree.range_sum(0,7))
        st.info("Fenwick: O(log n) point update and prefix/range sum. Lazy segment tree: O(log n) range add and range sum. The oracle table checks boundary, singleton, full and overlapping-update cases.")
        st.code("Implementation: Fenwick trees support point updates and range sums; lazy segment trees support range updates and range sums.")
    with tabs[1]:
        st.subheader("Historical Catalogue Versions")
        result=persistence_demo()
        st.dataframe(pd.DataFrame(result["versions"]),hide_index=True,width="stretch")
        st.metric("V0 total queried after V1/V2 updates",result["old_v0_after_updates"])
        st.write(result["shared_nodes"])
        st.write("Full-copy comparison:",result["full_copy_example"])
        st.info("Path copying creates a new root and copies only O(log n) nodes for a point update; old roots remain queryable. Fat-node history is a guided alternative with different access/storage trade-offs.")
        st.code("Implementation: path copying preserves earlier catalogue versions while storing only changed tree paths.")
    with tabs[2]:
        st.subheader("Product Description Search")
        result=suffix_demo()
        st.write("Toy documents:",["wireless laptop for study","wireless mouse accessory","laptop for programming"])
        st.write("Suffix array:",result["suffix_array"])
        st.write("LCP array:",result["lcp"])
        st.write("Substring 'laptop':",result["present"])
        st.write("Absent substring:",result["absent"])
        st.write("Cross-separator query (must be empty):",result["separator_crossing"])
        st.warning("This executable adapter uses direct suffix sorting for a small teaching fixture. DC3 construction is a guided trace (sorting, rank naming and merging), not claimed as an implemented linear-time builder.")
        st.code("Implementation: suffix ordering supports repeated substring lookup while document boundaries prevent cross-description matches.")
    with tabs[3]:
        st.subheader("Fast Text Lookup")
        result=automaton_demo()
        st.write("Automaton states per document:",result["state_counts"])
        st.write("Documents containing 'banana':",result["banana_documents"])
        st.write("Documents containing 'tablet':",result["tablet_documents"])
        st.info(result["mapping"])
        st.caption("The implementation extends a suffix automaton with suffix links and clone states. Per-document automata make document membership explicit and prevent cross-document matches.")
        st.code("Implementation: per-description automata provide exact substring membership using suffix links and clone states.")
    with tabs[4]:
        st.subheader("Category Relationships")
        result=category_demo()
        st.metric("HLD path aggregate (category 3 to 5)",result["path_3_to_5"])
        st.write("Link operations (true means accepted):",result["link_results"])
        st.success("Cycle-producing category move rejected." if result["cycle_move_rejected"] else "Cycle check failed.")
        st.warning("HLD path sums are implemented for a static tree. Dynamic link/cut is shown with a cycle-safe forest adapter; the link-cut tree rotations/access/splay operations remain a guided trace, not an implemented link-cut tree.")
        st.code("Implementation: heavy-light decomposition supports static category-path aggregates; cycle checks protect category relationships.")
    with tabs[5]:
        st.subheader("Batch Query Analytics")
        result=offline_demo()
        st.write("Fixed view-event array:",result["events"])
        st.dataframe(pd.DataFrame([{"Range":str(q),"Naive":n,"Mo":m,"Block":b}
                                   for q,n,m,b in zip(result["queries"],result["naive"],result["mo"],result["block"])]),
                     hide_index=True,width="stretch")
        c1,c2=st.columns(2); c1.metric("Mo window movements",result["mo_window_moves"])
        c2.metric("Correctness", "PASS" if result["correct"] else "FAIL")
        st.info("Mo's algorithm reorders a known batch of range queries; block decomposition supports square-root-style range processing. For dynamic/online queries, use an appropriate tree or index instead.")
        st.code("Implementation: Mo's algorithm and square-root decomposition process batches of range queries efficiently.")
    st.divider()
    st.subheader("Advanced Catalogue Capabilities")
    st.write("The platform supports range aggregates, historical catalogue versions, description substring lookup, category-path queries and batch range analytics. Advanced DC3 and link-cut-tree construction are presented as guided technical explanations.")
    st.caption(f"Sample catalogue available for analysis: {len(hand_trace_products)} hand-trace records; seeded scale fixture: {len(generate_catalogue(1000)):,} products.")
