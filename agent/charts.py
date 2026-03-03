import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


COLORS  = px.colors.qualitative.Set2
PALETTE = {
    "primary":   "#667eea",
    "secondary": "#764ba2",
    "danger":    "#ef4444",
    "success":   "#22c55e",
    "warning":   "#f59e0b",
}


def _bar(df_or_dict, x_label, y_label, title, color=None, horizontal=False):
    if isinstance(df_or_dict, dict):
        df = pd.DataFrame({x_label: list(df_or_dict.keys()), y_label: list(df_or_dict.values())})
    else:
        df = df_or_dict

    if horizontal:
        fig = px.bar(df, y=x_label, x=y_label, title=title,
                     orientation="h", color_discrete_sequence=[color or PALETTE["primary"]])
    else:
        fig = px.bar(df, x=x_label, y=y_label, title=title,
                     color_discrete_sequence=[color or PALETTE["primary"]])

    fig.update_layout(height=380, margin=dict(t=50, b=30, l=10, r=10),
                      plot_bgcolor="white", paper_bgcolor="white")
    return fig


# ─── Sales Charts ─────────────────────────────────────────────────────────────

def chart_sales_by_year(data: dict):
    d = data.get("by_year", {})
    if not d: return None
    return _bar(d, "Year", "Sales ($)", "📅 Total Sales by Year", PALETTE["primary"])


def chart_sales_by_region(data: dict):
    d = data.get("by_region", {})
    if not d: return None
    return _bar(d, "Region", "Sales ($)", "🗺️ Sales by Region", PALETTE["secondary"])


def chart_sales_by_category(data: dict):
    d = data.get("by_category", {})
    if not d: return None
    fig = px.pie(
        names=list(d.keys()), values=list(d.values()),
        title="📦 Sales by Category",
        color_discrete_sequence=COLORS,
        hole=0.4,
    )
    fig.update_layout(height=350, margin=dict(t=50, b=10))
    return fig


def chart_sales_by_subcategory(data: dict):
    d = data.get("by_subcategory", {})
    if not d: return None
    return _bar(d, "Sub-Category", "Sales ($)", "🏷️ Sales by Sub-Category",
                PALETTE["primary"], horizontal=True)


def chart_sales_by_segment(data: dict):
    d = data.get("by_segment", {})
    if not d: return None
    fig = px.pie(
        names=list(d.keys()), values=list(d.values()),
        title="👥 Sales by Customer Segment",
        color_discrete_sequence=COLORS,
        hole=0.4,
    )
    fig.update_layout(height=350, margin=dict(t=50, b=10))
    return fig


# ─── Profitability Charts ──────────────────────────────────────────────────────

def chart_profit_by_subcategory(data: dict):
    d = data.get("by_subcategory", {})
    if not d: return None
    profit_d = d.get("Profit", {})
    if not profit_d: return None

    keys    = list(profit_d.keys())
    profits = list(profit_d.values())

    df = pd.DataFrame({"Sub-Category": keys, "Profit ($)": profits})
    df = df.sort_values("Profit ($)")

    fig = px.bar(df, y="Sub-Category", x="Profit ($)",
                 title="📊 Profit by Sub-Category (Green = Profit, Red = Loss)",
                 orientation="h", color="Profit ($)",
                 color_continuous_scale=["#ef4444", "#f59e0b", "#22c55e"])
    fig.update_layout(height=420, margin=dict(t=50, b=10, l=10, r=10),
                      plot_bgcolor="white", paper_bgcolor="white", showlegend=False)
    return fig


def chart_margin_by_category(data: dict):
    d = data.get("by_category", {})
    if not d: return None
    margin = d.get("margin_%", {})
    if not margin: return None
    return _bar(margin, "Category", "Margin (%)", "💹 Profit Margin % by Category", PALETTE["success"])


def chart_top_states(data: dict):
    top    = data.get("top_states", {})
    bottom = data.get("bottom_states", {})
    if not top: return None

    all_states = {**{k: v for k, v in top.items()}, **{k: v for k, v in bottom.items()}}
    df = pd.DataFrame({"State": list(all_states.keys()), "Profit ($)": list(all_states.values())})
    df = df.sort_values("Profit ($)")
    df["color"] = df["Profit ($)"].apply(lambda x: "Loss" if x < 0 else "Profit")

    fig = px.bar(df, y="State", x="Profit ($)",
                 title="🗺️ Top & Bottom States by Profit",
                 orientation="h", color="color",
                 color_discrete_map={"Profit": PALETTE["success"], "Loss": PALETTE["danger"]})
    fig.update_layout(height=420, margin=dict(t=50, b=10, l=10, r=10),
                      plot_bgcolor="white", paper_bgcolor="white")
    return fig


# ─── Returns Charts ───────────────────────────────────────────────────────────

def chart_returns_by_category(data: dict):
    d = data.get("by_category", {})
    if not d: return None
    rate = d.get("return_rate_%", {})
    if not rate: return None
    return _bar(rate, "Category", "Return Rate (%)", "🔄 Return Rate by Category", PALETTE["warning"])


def chart_returns_by_region(data: dict):
    d = data.get("by_region", {})
    if not d: return None
    rate = d.get("return_rate_%", {})
    if not rate: return None
    return _bar(rate, "Region", "Return Rate (%)", "🗺️ Return Rate by Region", PALETTE["warning"])


def chart_top_returned_subcategories(data: dict):
    d = data.get("top_returned_subcategories", {})
    if not d: return None
    counts = d.get("returned_count", {})
    if not counts: return None
    return _bar(counts, "Sub-Category", "Returned Orders",
                "📦 Most Returned Sub-Categories", PALETTE["danger"], horizontal=True)


# ─── Customer Charts ──────────────────────────────────────────────────────────

def chart_top_customers_by_sales(data: dict):
    d = data.get("top_10_by_sales", {})
    if not d: return None
    sales = d.get("total_sales", {})
    if not sales: return None

    df = pd.DataFrame({"Customer": list(sales.keys()), "Sales ($)": list(sales.values())})
    df = df.sort_values("Sales ($)", ascending=True)

    fig = px.bar(df, y="Customer", x="Sales ($)",
                 title="🏆 Top 10 Customers by Sales",
                 orientation="h", color_discrete_sequence=[PALETTE["primary"]])
    fig.update_layout(height=380, margin=dict(t=50, b=10),
                      plot_bgcolor="white", paper_bgcolor="white")
    return fig


def chart_segment_sales(data: dict):
    d = data.get("by_segment", {})
    if not d: return None
    total_sales = d.get("total_sales", {})
    if not total_sales: return None
    fig = px.pie(names=list(total_sales.keys()), values=list(total_sales.values()),
                 title="👥 Sales Share by Segment", hole=0.4,
                 color_discrete_sequence=COLORS)
    fig.update_layout(height=350, margin=dict(t=50, b=10))
    return fig


def chart_repeat_vs_onetime(data: dict):
    repeat   = data.get("repeat_customers", 0)
    one_time = data.get("one_time_customers", 0)
    if not repeat and not one_time: return None
    fig = px.pie(
        names=["Repeat Customers", "One-Time Customers"],
        values=[repeat, one_time],
        title="🔁 Repeat vs One-Time Customers",
        hole=0.4,
        color_discrete_sequence=[PALETTE["success"], PALETTE["warning"]],
    )
    fig.update_layout(height=350, margin=dict(t=50, b=10))
    return fig


# ─── Shipping Charts ──────────────────────────────────────────────────────────

def chart_ship_mode_usage(data: dict):
    d = data.get("mode_counts", {})
    if not d: return None
    fig = px.pie(names=list(d.keys()), values=list(d.values()),
                 title="🚚 Orders by Ship Mode", hole=0.4,
                 color_discrete_sequence=COLORS)
    fig.update_layout(height=350, margin=dict(t=50, b=10))
    return fig


def chart_avg_ship_days(data: dict):
    d = data.get("avg_ship_days", {})
    if not d: return None
    return _bar(d, "Ship Mode", "Avg Days", "📅 Average Shipping Days by Mode", PALETTE["secondary"])


def chart_sales_by_ship_mode(data: dict):
    d = data.get("total_sales_by_mode", {})
    if not d: return None
    return _bar(d, "Ship Mode", "Sales ($)", "💰 Revenue by Ship Mode", PALETTE["primary"])


# ─── Regional Charts ──────────────────────────────────────────────────────────

def chart_region_sales(data: dict):
    d = data.get("region_metrics", {})
    if not d: return None
    sales_key = next((k for k in d.keys() if "sum" in k.lower() and "profit" not in k.lower()), None)
    if not sales_key: return None
    return _bar(d[sales_key], "Region", "Sales ($)", "🗺️ Total Sales by Region", PALETTE["primary"])


def chart_region_margin(data: dict):
    d = data.get("profit_margin_by_region", {})
    if not d: return None
    return _bar(d, "Region", "Profit Margin (%)", "💹 Profit Margin % by Region", PALETTE["success"])


def chart_region_by_year(data: dict):
    d = data.get("region_by_year", {})
    if not d: return None

    rows = []
    for region, year_data in d.items():
        for year, sales in year_data.items():
            rows.append({"Region": region, "Year": str(year), "Sales ($)": sales})
    if not rows: return None

    df  = pd.DataFrame(rows)
    fig = px.line(df, x="Year", y="Sales ($)", color="Region",
                  title="📈 Sales by Region Over Time",
                  markers=True, color_discrete_sequence=COLORS)
    fig.update_layout(height=380, margin=dict(t=50, b=10),
                      plot_bgcolor="white", paper_bgcolor="white")
    return fig


# ─── Section Chart Bundles ────────────────────────────────────────────────────

def get_charts_for_section(section_key: str, data: dict) -> list:
    """Return list of Plotly figures for a given section key."""
    fns = {
        "sales": [
            chart_sales_by_year,
            chart_sales_by_region,
            chart_sales_by_category,
            chart_sales_by_subcategory,
            chart_sales_by_segment,
        ],
        "profit": [
            chart_profit_by_subcategory,
            chart_margin_by_category,
            chart_top_states,
        ],
        "returns": [
            chart_returns_by_category,
            chart_returns_by_region,
            chart_top_returned_subcategories,
        ],
        "customer": [
            chart_top_customers_by_sales,
            chart_repeat_vs_onetime,
            chart_segment_sales,
        ],
        "shipping": [
            chart_ship_mode_usage,
            chart_avg_ship_days,
            chart_sales_by_ship_mode,
        ],
        "regional": [
            chart_region_sales,
            chart_region_margin,
            chart_region_by_year,
        ],
    }

    charts = []
    for fn in fns.get(section_key, []):
        try:
            fig = fn(data)
            if fig:
                charts.append(fig)
        except Exception:
            pass
    return charts