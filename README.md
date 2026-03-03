## AI-Powered Business Intelligence Agent for Automated Data Analysis

### 📌 One-Line Summary
Built an end-to-end AI agent that ingests multi-sheet Excel business data, runs 6 parallel GPT-powered analysis pipelines, and delivers an interactive report with charts — replacing hours of manual BI work.

### 🧠 What The Project Actually Does (In Simple Terms)
Most businesses have data sitting in Excel files but no easy way to get insights from it quickly. A data analyst would normally spend 4-8 hours manually writing formulas, building pivot tables, creating charts, and writing a report. This project automates that entire workflow in under 60 seconds using an AI agent.
You upload any Excel or CSV file → the agent reads it, understands its structure, computes all the key metrics, sends them to GPT, and returns a full business report with charts — across 6 analysis dimensions simultaneously.

### 🏗️ Architecture & How It Works
The project is built in 3 clean layers:
- Layer 1 — Data Source (Trigger)
loader.py reads the file, auto-detects sheet types (Orders, Returns, People), maps column roles regardless of naming, joins the sheets together, and pre-computes 6 aggregation packs using pandas. This layer handles all the data engineering before GPT ever sees anything.
- Layer 2 — AI Agent
agent.py + prompts.py run 6 focused OpenAI GPT calls — one per analysis section. Each call receives a targeted system prompt defining the analyst role, plus the pre-computed summary data for that section. Using 6 focused calls instead of 1 mega-prompt gives significantly deeper, more accurate output per section.
- Layer 3 — Result Display
app.py + charts.py render the full interactive report in Streamlit — 6 expandable sections, each with Plotly charts followed by the AI narrative. Results persist across user interactions via session state, and the full report is downloadable as a text file.

### 📈 Impact — In Numbers
These are the concrete numbers you can put on your resume:

- 9,994 rows of business data processed per run across 3 joined sheets
- 6 AI analysis sections generated per report — covering sales, profit, returns, customers, shipping, and regional performance
- ~60 seconds end-to-end from file upload to full report — vs 4-8 hours of manual analyst work
- 6 separate GPT API calls orchestrated sequentially with live progress tracking
- 15+ Plotly charts auto-generated per report (bar, line, pie, horizontal bar)
- 3 data sheets auto-joined (Orders + Returns + People) without any manual configuration
- 17 column types auto-detected — works with any structured Excel/CSV file, not just Superstore
- 100% secure — API key stored in .env, never exposed in UI or code


### Info:

📦 openpyxl
Pandas cannot read .xlsx files on its own. When you call pd.read_excel() or pd.ExcelFile(), pandas uses openpyxl as the engine behind the scenes to actually open and parse the Excel file.

📦 tabulate
This one is used when you call .to_markdown() on a pandas DataFrame — which we use in loader.py for generating clean table previews to send inside GPT prompts. Pandas uses tabulate under the hood to render markdown tables.
