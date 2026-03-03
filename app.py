import streamlit as st
import pandas as pd
from agent.loader import prepare_all_analyses
from agent.agent import run_all_sections, SECTIONS
from agent.charts import get_charts_for_section

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Business Analyst Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.hero {
    background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #4c1d95 100%);
    padding: 2.5rem 2rem;
    border-radius: 16px;
    color: white;
    margin-bottom: 2rem;
    text-align: center;
}
.hero h1 { color: white; margin: 0; font-size: 2.2rem; font-weight: 700; }
.hero p  { color: rgba(255,255,255,0.8); margin: 0.6rem 0 0; font-size: 1rem; }

.step-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 1rem;
}
.step-num {
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    border-radius: 50%;
    width: 32px; height: 32px;
    display: flex; align-items: center; justify-content: center;
    font-weight: 700; font-size: 0.9rem;
    flex-shrink: 0;
}
.step-label { font-size: 1.15rem; font-weight: 600; color: #1e1b4b; }

.stat-card {
    background: linear-gradient(135deg, #f8f9ff, #ffffff);
    border: 1px solid #e0e4ff;
    border-radius: 12px;
    padding: 1.1rem 1.2rem;
    text-align: center;
}
.stat-val { font-size: 1.7rem; font-weight: 700; color: #4c1d95; }
.stat-lbl { font-size: 0.78rem; color: #64748b; margin-top: 2px; }

.section-card {
    background: #ffffff;
    border: 1px solid #e0e4ff;
    border-left: 5px solid #667eea;
    border-radius: 12px;
    padding: 1.6rem;
    margin-bottom: 1.5rem;
}

.run-btn > button {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-size: 1.05rem !important;
    font-weight: 600 !important;
    padding: 0.7rem 2.5rem !important;
    width: 100% !important;
}

div[data-testid="stExpander"] {
    border: 1px solid #e0e4ff !important;
    border-radius: 12px !important;
    margin-bottom: 1rem !important;
}
</style>
""", unsafe_allow_html=True)

# ─── Hero ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>🤖 AI Business Analyst Agent</h1>
    <p>Upload any Excel or CSV file · Get 6-section AI-powered analysis with charts · Powered by OpenAI GPT</p>
</div>
""", unsafe_allow_html=True)

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.divider()

    model = st.selectbox(
        "🧠 Model",
        ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"],
        help="gpt-4o gives the richest analysis. gpt-4o-mini is faster & cheaper.",
    )

    st.divider()
    st.markdown("### 📋 Analysis Sections")
    for label, _, _ in SECTIONS:
        st.markdown(f"- {label}")

    st.divider()
    st.markdown("### 📖 Workflow")
    st.markdown("""
1. Upload your file (Excel/CSV)
2. Preview data if needed
3. Click **Run Agent**
4. View charts + AI report
""")
    st.caption("API key loaded from .env file.\nWorks with any structured Excel/CSV.")

# ─── STEP 1: Upload ───────────────────────────────────────────────────────────
st.markdown("""
<div class="step-header">
  <div class="step-num">1</div>
  <div class="step-label">Data Source — Upload your Excel or CSV file</div>
</div>
""", unsafe_allow_html=True)

use_sample = st.checkbox("📂 Use built-in Superstore sample dataset", value=False)
uploaded_file = None

if not use_sample:
    uploaded_file = st.file_uploader(
        "Upload Excel (.xlsx, .xls) or CSV (.csv)",
        type=["xlsx", "xls", "csv"],
    )

# ─── Load & Preview ───────────────────────────────────────────────────────────
analyses = None

if use_sample or uploaded_file:
    file_src = "data/Sample_-_Superstore.xlsx" if use_sample else uploaded_file

    with st.spinner("Reading file..."):
        try:
            analyses = prepare_all_analyses(file_src)
        except Exception as e:
            st.error(f"❌ Could not read file: {e}")
            analyses = None

    if analyses:
        fname = "Sample_-_Superstore.xlsx" if use_sample else uploaded_file.name
        st.success(
            f"✅ Loaded **{fname}** — "
            f"{analyses['total_rows']:,} rows × {analyses['total_cols']} columns "
            f"across sheets: {', '.join(analyses['sheet_names'])}"
        )

        # ── Stat Cards ────────────────────────────────────────────────────────
        df           = analyses["df"]
        total_sales  = f"${analyses['sales'].get('total_sales', 0):,.0f}"
        total_profit = f"${analyses['profit'].get('total_profit', 0):,.0f}"
        margin       = f"{analyses['profit'].get('overall_margin', 0):.1f}%"
        customers    = f"{analyses['customer'].get('total_customers', 0):,}"
        returns_cnt  = analyses["returns"].get("total_returns", "N/A")
        returns_disp = f"{returns_cnt:,}" if isinstance(returns_cnt, int) else "N/A"

        c1, c2, c3, c4, c5 = st.columns(5)
        for col, val, lbl in [
            (c1, total_sales,   "Total Revenue"),
            (c2, total_profit,  "Total Profit"),
            (c3, margin,        "Overall Margin"),
            (c4, customers,     "Unique Customers"),
            (c5, returns_disp,  "Returned Orders"),
        ]:
            col.markdown(f"""
            <div class="stat-card">
              <div class="stat-val">{val}</div>
              <div class="stat-lbl">{lbl}</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("")

        # ── Previews ──────────────────────────────────────────────────────────
        with st.expander("👀 Preview Data (first 8 rows)", expanded=False):
            st.dataframe(df.head(8), width='stretch')

        with st.expander("📐 Column Info", expanded=False):
            info_df = pd.DataFrame({
                "Column":   df.columns,
                "Type":     df.dtypes.astype(str).values,
                "Non-Null": df.notnull().sum().values,
                "Unique":   df.nunique().values,
            })
            st.dataframe(info_df, width='stretch', hide_index=True)

# ─── STEP 2: Run ──────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div class="step-header">
  <div class="step-num">2</div>
  <div class="step-label">AI Agent — Run 6-Section Comprehensive Analysis</div>
</div>
""", unsafe_allow_html=True)

if not analyses:
    st.info("👆 Upload a file (or check 'Use sample dataset') above to enable the agent.")

st.markdown('<div class="run-btn">', unsafe_allow_html=True)
run_clicked = st.button("🚀 Run Full Analysis (6 Sections)", disabled=analyses is None)
st.markdown('</div>', unsafe_allow_html=True)

# ─── STEP 3: Results ──────────────────────────────────────────────────────────
SECTION_KEYS = ["sales", "profit", "returns", "customer", "shipping", "regional"]

if run_clicked and analyses:
    st.markdown("---")
    st.markdown("""
    <div class="step-header">
      <div class="step-num">3</div>
      <div class="step-label">Results — AI Analysis Report</div>
    </div>
    """, unsafe_allow_html=True)

    progress_bar = st.progress(0)
    status_text  = st.empty()
    results      = {}

    def on_progress(i, label):
        pct = int(i / len(SECTIONS) * 100)
        progress_bar.progress(pct)
        if i < len(SECTIONS):
            status_text.markdown(f"⏳ Analyzing: **{label}** ({i+1}/{len(SECTIONS)})...")
        else:
            status_text.markdown("✅ All sections complete!")

    try:
        results = run_all_sections(
            analyses=analyses,
            model=model,
            progress_callback=on_progress,
        )
    except Exception as e:
        st.error(f"❌ Agent error: {str(e)}")

    progress_bar.progress(100)

    if results:
        st.session_state["results"]  = results
        st.session_state["analyses"] = analyses

# ── Render results (persists across interactions) ─────────────────────────────
if "results" in st.session_state and "analyses" in st.session_state:
    results  = st.session_state["results"]
    analyses = st.session_state["analyses"]

    if not run_clicked:
        st.markdown("---")
        st.markdown("""
        <div class="step-header">
          <div class="step-num">3</div>
          <div class="step-label">Results — AI Analysis Report</div>
        </div>
        """, unsafe_allow_html=True)

    st.info(f"💡 Showing **{len(results)}** analysis sections. Expand each to read the report and view charts.")

    full_report = []

    for (label, key, _), section_key in zip(SECTIONS, SECTION_KEYS):
        if label not in results:
            continue

        text   = results[label]
        charts = get_charts_for_section(section_key, analyses[section_key])
        full_report.append(f"# {label}\n\n{text}\n\n---\n")

        with st.expander(label, expanded=False):
            # Charts
            if charts:
                chart_pairs = [charts[i:i+2] for i in range(0, len(charts), 2)]
                for pair in chart_pairs:
                    ch_cols = st.columns(len(pair))
                    for col, fig in zip(ch_cols, pair):
                        col.plotly_chart(fig, width='stretch')
                st.divider()

            # AI narrative
            st.markdown(f'<div class="section-card">{text}</div>', unsafe_allow_html=True)

    # Download
    if full_report:
        st.markdown("---")
        st.download_button(
            label="⬇️ Download Full Report (.txt)",
            data="\n".join(full_report),
            file_name="ai_analysis_report.txt",
            mime="text/plain",
            use_container_width=True,
        )

elif not run_clicked and analyses:
    st.markdown("---")
    st.markdown("""
    <div class="step-header">
      <div class="step-num">3</div>
      <div class="step-label">Results — Click Run to generate your report</div>
    </div>
    """, unsafe_allow_html=True)
    st.info("👆 Your file is loaded and ready. Click **Run Full Analysis** to start the agent.")


    
       