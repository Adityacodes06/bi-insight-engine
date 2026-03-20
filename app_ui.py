import streamlit as st
import pandas as pd
import sqlite3
import os
from chains.nl_to_sql import get_agent
from chains.hypothesis import generate_hypotheses
from memory.knowledge_store import save_insight, search_similar

st.set_page_config(page_title="BI Insight Engine", layout="wide", page_icon="📊")

# ── CSS ───────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* ── Google Font ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* ── Background ── */
    .stApp {
        background-color: #F7F9FC;
    }

    /* ── Hide default header ── */
    #MainMenu, footer, header { visibility: hidden; }

    /* ── Custom top banner ── */
    .top-banner {
        background: linear-gradient(135deg, #1B2A4A 0%, #2563EB 100%);
        padding: 32px 40px;
        border-radius: 16px;
        margin-bottom: 24px;
        color: white;
    }
    .top-banner h1 {
        font-size: 2rem;
        font-weight: 700;
        margin: 0;
        color: white;
    }
    .top-banner p {
        font-size: 0.95rem;
        margin: 6px 0 0 0;
        color: rgba(255,255,255,0.75);
    }

    /* ── Metric cards ── */
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 20px 24px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.07);
        border-left: 4px solid #2563EB;
    }
    .metric-card h4 {
        font-size: 0.75rem;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin: 0 0 6px 0;
    }
    .metric-card h2 {
        font-size: 1.6rem;
        font-weight: 700;
        color: #1B2A4A;
        margin: 0;
    }

    /* ── Section card ── */
    .section-card {
        background: white;
        border-radius: 12px;
        padding: 28px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.07);
        margin-bottom: 16px;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background: white;
        padding: 6px;
        border-radius: 12px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.07);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 20px;
        font-weight: 500;
        font-size: 0.875rem;
        color: #64748B;
        background: transparent;
    }
    .stTabs [aria-selected="true"] {
        background: #2563EB !important;
        color: white !important;
    }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, #2563EB, #1D4ED8);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: 600;
        font-size: 0.875rem;
        transition: all 0.2s;
        width: 100%;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(37,99,235,0.35);
    }

    /* ── Input fields ── */
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 1.5px solid #E2E8F0;
        padding: 10px 14px;
        font-size: 0.9rem;
        background: white;
    }
    .stTextInput > div > div > input:focus {
        border-color: #2563EB;
        box-shadow: 0 0 0 3px rgba(37,99,235,0.12);
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: white;
        border-right: 1px solid #E2E8F0;
    }
    [data-testid="stSidebar"] .stMarkdown h2 {
        color: #1B2A4A;
        font-size: 1rem;
        font-weight: 700;
    }

    /* ── Success / warning boxes ── */
    .stSuccess {
        border-radius: 10px;
        font-weight: 500;
    }
    .stAlert {
        border-radius: 10px;
    }

    /* ── Dataframe ── */
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
        border: 1px solid #E2E8F0;
    }

    /* ── Spinner ── */
    .stSpinner > div {
        border-top-color: #2563EB !important;
    }

    /* ── Expander ── */
    .streamlit-expanderHeader {
        background: #F1F5F9;
        border-radius: 8px;
        font-weight: 500;
        color: #1B2A4A;
    }
</style>
""", unsafe_allow_html=True)

# ── Top Banner ────────────────────────────────────────────────────
st.markdown("""
<div class="top-banner">
    <h1>📊 Business Intelligence Insight Engine</h1>
    <p>Upload your data or use the default dataset. Ask questions in plain English and get structured insights instantly.</p>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📁 Data Source")
    st.markdown("---")

    uploaded_files = st.file_uploader(
        "Upload CSV files",
        type=["csv"],
        accept_multiple_files=True,
        help="Upload one or more CSV files to analyse"
    )

    if uploaded_files:
        if st.button("Load Uploaded Data"):
            conn = sqlite3.connect("data/db/bi_engine.db")
            for file in uploaded_files:
                df = pd.read_csv(file)
                table_name = file.name.replace(".csv", "").lower().replace(" ", "_")
                df.to_sql(table_name, conn, if_exists="replace", index=False)
                st.success(f"✅ {table_name} — {len(df)} rows loaded")
            conn.close()

    st.markdown("---")

    # Show active tables
    st.markdown("**Active Tables**")
    conn = sqlite3.connect("data/db/bi_engine.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    conn.close()
    for t in tables:
        st.markdown(f"• `{t}`")

    st.markdown("---")
    st.caption("BI Insight Engine v1.0")

# ── Quick Stats Row ───────────────────────────────────────────────
conn = sqlite3.connect("data/db/bi_engine.db")
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
all_tables = [row[0] for row in cursor.fetchall()]

total_rows = 0
for t in all_tables:
    count = pd.read_sql(f"SELECT COUNT(*) as c FROM {t}", conn).iloc[0]["c"]
    total_rows += count
conn.close()

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"""
    <div class="metric-card">
        <h4>Tables Loaded</h4>
        <h2>{len(all_tables)}</h2>
    </div>""", unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="metric-card">
        <h4>Total Rows</h4>
        <h2>{total_rows:,}</h2>
    </div>""", unsafe_allow_html=True)
with col3:
    from memory.knowledge_store import _load_store
    insights_count = len(_load_store())
    st.markdown(f"""
    <div class="metric-card">
        <h4>Saved Insights</h4>
        <h2>{insights_count}</h2>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "💬  Ask a Question",
    "📋  Auto Insight Report",
    "🔍  Memory Search",
    "🗂️  View Data"
])

# ── Tab 1 ─────────────────────────────────────────────────────────
with tab1:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Ask anything about your data")
    st.caption("Type a plain-English question and get an instant answer from your dataset.")
    query = st.text_input("", placeholder="e.g. What is the top performing region by profit?")
    if st.button("Get Answer", key="btn_answer"):
        if query:
            with st.spinner("Analysing your data..."):
                from chains.nl_to_sql import get_agent
                from memory.knowledge_store import save_insight
                agent = get_agent()
                response = agent.invoke(query)
                answer = response["output"]
                save_insight(query, answer)
            st.success(answer)
        else:
            st.warning("Please enter a question.")
    st.markdown('</div>', unsafe_allow_html=True)

# ── Tab 2 ─────────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Auto-Generated Business Insight Report")
    st.caption("Generates a full structured report from all loaded data automatically.")
    if st.button("Generate Report", key="btn_report"):
        with st.spinner("Generating insights..."):
            from memory.knowledge_store import save_insight
            report = generate_hypotheses()
            save_insight("auto_report", report)
        st.markdown(report)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Tab 3 ─────────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Search Past Insights")
    st.caption("Search your saved query history by keyword.")
    search_query = st.text_input("", placeholder="e.g. logistics cost", key="search_input")
    if st.button("Search", key="btn_search"):
        if search_query:
            from memory.knowledge_store import search_similar
            results = search_similar(search_query)
            if results:
                for i, r in enumerate(results, 1):
                    with st.expander(f"Result {i}: {r['query']}"):
                        st.write(r["insight"])
            else:
                st.info("No similar insights found yet.")
        else:
            st.warning("Please enter a search term.")
    st.markdown('</div>', unsafe_allow_html=True)

# ── Tab 4 ─────────────────────────────────────────────────────────
with tab4:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Preview Loaded Tables")
    st.caption("Browse the first 50 rows of any active table.")
    if all_tables:
        selected = st.selectbox("Select table", all_tables)
        conn = sqlite3.connect("data/db/bi_engine.db")
        df = pd.read_sql(f"SELECT * FROM {selected} LIMIT 50", conn)
        conn.close()
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No tables loaded yet.")
    st.markdown('</div>', unsafe_allow_html=True)