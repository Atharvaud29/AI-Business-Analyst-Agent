import pandas as pd
import io
from typing import Optional


# ─── File Loading ─────────────────────────────────────────────────────────────

def load_file(file_source) -> dict[str, pd.DataFrame]:
    """
    Load an Excel (.xlsx/.xls) or CSV file.
    Returns a dict of {sheet_name: DataFrame}.
    For CSV files, returns {"Sheet1": df}.
    """
    if isinstance(file_source, str):
        name = file_source
        open_fn = lambda: open(file_source, "rb")
    else:
        name = file_source.name
        open_fn = lambda: io.BytesIO(file_source.read())

    ext = name.lower().split(".")[-1]

    if ext in ("xlsx", "xls"):
        with open_fn() as f:
            xl = pd.ExcelFile(f)
            return {sheet: xl.parse(sheet) for sheet in xl.sheet_names}
    elif ext == "csv":
        with open_fn() as f:
            df = pd.read_csv(f)
        return {"Sheet1": df}
    else:
        raise ValueError(f"Unsupported file type: .{ext}")


def detect_schema(sheets: dict[str, pd.DataFrame]) -> dict:
    """
    Auto-detect which sheet is Orders/main data and whether Returns/People exist.
    Works for Superstore format AND generic files.
    """
    schema = {"main": None, "returns": None, "people": None}

    # Find the largest sheet as "main"
    largest = max(sheets.items(), key=lambda x: len(x[1]))
    schema["main"] = largest[0]

    # Detect Returns and People sheets
    for name, df in sheets.items():
        cols_lower = [c.lower() for c in df.columns]
        if "returned" in cols_lower or "return" in name.lower():
            schema["returns"] = name
        if "person" in cols_lower or "people" in name.lower() or "manager" in cols_lower:
            schema["people"] = name

    return schema


# ─── Column Detection ─────────────────────────────────────────────────────────

def find_col(df: pd.DataFrame, candidates: list[str]) -> Optional[str]:
    """Find first matching column (case-insensitive)."""
    cols_lower = {c.lower(): c for c in df.columns}
    for c in candidates:
        if c.lower() in cols_lower:
            return cols_lower[c.lower()]
    return None


def detect_columns(df: pd.DataFrame) -> dict:
    """Auto-detect semantic column roles."""
    return {
        "order_id":    find_col(df, ["Order ID", "OrderID", "order_id"]),
        "order_date":  find_col(df, ["Order Date", "OrderDate", "Date", "order_date"]),
        "ship_date":   find_col(df, ["Ship Date", "ShipDate", "ship_date"]),
        "ship_mode":   find_col(df, ["Ship Mode", "ShipMode", "Shipping Mode"]),
        "customer_id": find_col(df, ["Customer ID", "CustomerID", "customer_id"]),
        "customer":    find_col(df, ["Customer Name", "Customer", "client"]),
        "segment":     find_col(df, ["Segment", "Customer Segment"]),
        "region":      find_col(df, ["Region"]),
        "state":       find_col(df, ["State", "Province"]),
        "city":        find_col(df, ["City"]),
        "category":    find_col(df, ["Category"]),
        "subcategory": find_col(df, ["Sub-Category", "SubCategory", "Sub Category"]),
        "product":     find_col(df, ["Product Name", "Product", "Item"]),
        "sales":       find_col(df, ["Sales", "Revenue", "Amount"]),
        "quantity":    find_col(df, ["Quantity", "Qty", "Units"]),
        "discount":    find_col(df, ["Discount"]),
        "profit":      find_col(df, ["Profit", "Net Profit"]),
    }


# ─── Pre-computation Functions ────────────────────────────────────────────────

def prep_orders(df: pd.DataFrame, cols: dict) -> pd.DataFrame:
    """Clean and enrich the orders dataframe."""
    df = df.copy()

    # Parse dates
    if cols["order_date"]:
        df[cols["order_date"]] = pd.to_datetime(df[cols["order_date"]], errors="coerce")
        df["_year"]    = df[cols["order_date"]].dt.year
        df["_quarter"] = df[cols["order_date"]].dt.to_period("Q").astype(str)
        df["_month"]   = df[cols["order_date"]].dt.to_period("M").astype(str)

    if cols["ship_date"] and cols["order_date"]:
        df[cols["ship_date"]] = pd.to_datetime(df[cols["ship_date"]], errors="coerce")
        df["_ship_days"] = (df[cols["ship_date"]] - df[cols["order_date"]]).dt.days

    return df


def compute_sales_analysis(df: pd.DataFrame, cols: dict) -> dict:
    """Sales & Revenue Analysis aggregations."""
    s, q = cols["sales"], cols["quantity"]
    result = {}

    if s:
        if "_year" in df.columns:
            result["by_year"] = df.groupby("_year")[s].sum().round(2).to_dict()

        if "_quarter" in df.columns:
            result["by_quarter"] = df.groupby("_quarter")[s].sum().round(2).to_dict()

        if cols["region"]:
            result["by_region"] = df.groupby(cols["region"])[s].sum().round(2).sort_values(ascending=False).to_dict()

        if cols["category"]:
            result["by_category"] = df.groupby(cols["category"])[s].sum().round(2).sort_values(ascending=False).to_dict()

        if cols["subcategory"]:
            result["by_subcategory"] = df.groupby(cols["subcategory"])[s].sum().round(2).sort_values(ascending=False).to_dict()

        if cols["segment"]:
            result["by_segment"] = df.groupby(cols["segment"])[s].sum().round(2).sort_values(ascending=False).to_dict()

        if cols["product"]:
            result["top_products"] = df.groupby(cols["product"])[s].sum().round(2).sort_values(ascending=False).head(10).to_dict()

        result["total_sales"]       = round(df[s].sum(), 2)
        result["avg_order_value"]   = round(df[s].mean(), 2)

    return result


def compute_profitability_analysis(df: pd.DataFrame, cols: dict) -> dict:
    """Profitability Analysis aggregations."""
    s, p, d = cols["sales"], cols["profit"], cols["discount"]
    result = {}

    if p and s:
        if cols["category"]:
            grp = df.groupby(cols["category"])[[s, p]].sum().round(2)
            grp["margin_%"] = (grp[p] / grp[s] * 100).round(1)
            result["by_category"] = grp.to_dict()

        if cols["subcategory"]:
            grp = df.groupby(cols["subcategory"])[[s, p]].sum().round(2)
            grp["margin_%"] = (grp[p] / grp[s] * 100).round(1)
            result["by_subcategory"] = grp.sort_values(p, ascending=False).to_dict()

        if cols["subcategory"]:
            grp = df.groupby(cols["subcategory"])[p].sum().round(2)
            result["loss_subcategories"] = grp[grp < 0].sort_values().to_dict()

        if d:
            bins   = [0, 0.1, 0.2, 0.3, 0.5, 1.0]
            labels = ["0-10%", "10-20%", "20-30%", "30-50%", "50%+"]
            df["_disc_bin"] = pd.cut(df[d], bins=bins, labels=labels, include_lowest=True)
            disc_profit = df.groupby("_disc_bin", observed=True)[[p, s]].agg(
                {p: ["sum", "mean"], s: "sum"}
            ).round(2)
            result["discount_vs_profit"] = disc_profit.to_string()

        if cols["state"]:
            state_profit = df.groupby(cols["state"])[p].sum().round(2).sort_values(ascending=False)
            result["top_states"]    = state_profit.head(10).to_dict()
            result["bottom_states"] = state_profit.tail(10).to_dict()

        if cols["segment"]:
            grp = df.groupby(cols["segment"])[[s, p]].sum().round(2)
            grp["margin_%"] = (grp[p] / grp[s] * 100).round(1)
            result["by_segment"] = grp.to_dict()

        result["total_profit"]          = round(df[p].sum(), 2)
        result["overall_margin"]        = round(df[p].sum() / df[s].sum() * 100, 2) if df[s].sum() != 0 else 0
        result["negative_profit_orders"] = int((df[p] < 0).sum())

    return result


def compute_returns_analysis(df: pd.DataFrame, returns_df: Optional[pd.DataFrame],
                              cols: dict) -> dict:
    """Returns Analysis aggregations."""
    result = {}

    if returns_df is None or returns_df.empty:
        result["available"] = False
        return result

    result["available"] = True

    ret_order_col = find_col(returns_df, ["Order ID", "OrderID"])
    if not ret_order_col or not cols["order_id"]:
        result["available"] = False
        return result

    returned_ids  = set(returns_df[ret_order_col].dropna().unique())
    df            = df.copy()
    df["_returned"] = df[cols["order_id"]].isin(returned_ids)

    result["total_returns"]  = int(df["_returned"].sum())
    result["return_rate_%"]  = round(df["_returned"].mean() * 100, 2)

    if cols["category"]:
        cat = df.groupby(cols["category"])["_returned"].agg(["sum", "mean"]).round(3)
        cat.columns = ["returned_count", "return_rate"]
        cat["return_rate_%"] = (cat["return_rate"] * 100).round(1)
        result["by_category"] = cat[["returned_count", "return_rate_%"]].to_dict()

    if cols["region"]:
        reg = df.groupby(cols["region"])["_returned"].agg(["sum", "mean"]).round(3)
        reg.columns = ["returned_count", "return_rate"]
        reg["return_rate_%"] = (reg["return_rate"] * 100).round(1)
        result["by_region"] = reg[["returned_count", "return_rate_%"]].to_dict()

    if cols["segment"]:
        seg = df.groupby(cols["segment"])["_returned"].agg(["sum", "mean"]).round(3)
        seg.columns = ["returned_count", "return_rate"]
        seg["return_rate_%"] = (seg["return_rate"] * 100).round(1)
        result["by_segment"] = seg[["returned_count", "return_rate_%"]].to_dict()

    if cols["subcategory"]:
        sub = df.groupby(cols["subcategory"])["_returned"].agg(["sum", "mean"])
        sub.columns = ["returned_count", "return_rate"]
        sub["return_rate_%"] = (sub["return_rate"] * 100).round(1)
        result["top_returned_subcategories"] = sub.sort_values("returned_count", ascending=False).head(8)[["returned_count", "return_rate_%"]].to_dict()

    if cols["customer"]:
        cust = df[df["_returned"]].groupby(cols["customer"])["_returned"].sum()
        result["top_returning_customers"] = cust.sort_values(ascending=False).head(10).to_dict()

    if cols["discount"] and cols["profit"]:
        result["avg_discount_returned"]     = round(df[df["_returned"]][cols["discount"]].mean(), 3)
        result["avg_discount_not_returned"] = round(df[~df["_returned"]][cols["discount"]].mean(), 3)

    return result


def compute_customer_analysis(df: pd.DataFrame, cols: dict) -> dict:
    """Customer Analysis aggregations."""
    result = {}
    s, p        = cols["sales"], cols["profit"]
    cid, cname  = cols["customer_id"], cols["customer"]
    key         = cid or cname

    if not key or not s:
        return result

    cust = df.groupby(key).agg(
        total_sales   =(s, "sum"),
        total_orders  =(s, "count"),
        avg_order_value=(s, "mean"),
    ).round(2)

    if p:
        cust["total_profit"] = df.groupby(key)[p].sum().round(2)

    result["total_customers"]        = int(cust.shape[0])
    result["top_10_by_sales"]        = cust.sort_values("total_sales",  ascending=False).head(10).to_dict()
    result["one_time_customers"]     = int((cust["total_orders"] == 1).sum())
    result["repeat_customers"]       = int((cust["total_orders"] >  1).sum())
    result["avg_orders_per_customer"] = round(cust["total_orders"].mean(), 2)

    if p:
        result["top_10_by_profit"] = cust.sort_values("total_profit", ascending=False).head(10).to_dict()

    if cols["segment"] and s:
        seg = df.groupby(cols["segment"]).agg(
            total_sales =(s, "sum"),
            order_count =(s, "count"),
            avg_order   =(s, "mean"),
        ).round(2)
        if p:
            seg["total_profit"] = df.groupby(cols["segment"])[p].sum().round(2)
        result["by_segment"] = seg.to_dict()

    return result


def compute_shipping_analysis(df: pd.DataFrame, cols: dict) -> dict:
    """Shipping & Operations Analysis aggregations."""
    result = {}

    if not cols["ship_mode"]:
        return result

    s = cols["ship_mode"]

    result["mode_counts"] = df[s].value_counts().to_dict()
    result["mode_pct"]    = (df[s].value_counts(normalize=True) * 100).round(1).to_dict()

    if "_ship_days" in df.columns:
        result["avg_ship_days"] = df.groupby(s)["_ship_days"].mean().round(1).to_dict()

    if cols["segment"]:
        cross = pd.crosstab(df[cols["segment"]], df[s])
        result["mode_by_segment"] = cross.to_dict()

    if cols["sales"]:
        result["avg_sales_by_mode"]   = df.groupby(s)[cols["sales"]].mean().round(2).to_dict()
        result["total_sales_by_mode"] = df.groupby(s)[cols["sales"]].sum().round(2).to_dict()

    if cols["profit"]:
        result["avg_profit_by_mode"] = df.groupby(s)[cols["profit"]].mean().round(2).to_dict()

    if cols["region"]:
        cross2 = pd.crosstab(df[cols["region"]], df[s])
        result["mode_by_region"] = cross2.to_dict()

    return result


def compute_regional_manager_analysis(df: pd.DataFrame, people_df: Optional[pd.DataFrame],
                                       cols: dict) -> dict:
    """Regional Manager Performance aggregations."""
    result = {}

    if not cols["region"] or not cols["sales"]:
        return result

    s, p = cols["sales"], cols["profit"]

    agg = {s: ["sum", "mean", "count"]}
    if p:
        agg[p] = ["sum", "mean"]

    region_grp = df.groupby(cols["region"]).agg(agg).round(2)
    region_grp.columns = ["_".join(c) for c in region_grp.columns]
    result["region_metrics"] = region_grp.to_dict()

    if people_df is not None and not people_df.empty:
        person_col = find_col(people_df, ["Person", "Manager", "Name"])
        region_col = find_col(people_df, ["Region"])
        if person_col and region_col:
            result["managers"] = dict(zip(people_df[region_col], people_df[person_col]))

    if cols["category"]:
        cross = df.groupby([cols["region"], cols["category"]])[s].sum().round(2).unstack(fill_value=0)
        result["region_by_category"] = cross.to_dict()

    if "_year" in df.columns:
        yr = df.groupby([cols["region"], "_year"])[s].sum().round(2).unstack(fill_value=0)
        result["region_by_year"] = yr.to_dict()

    if p:
        margins = df.groupby(cols["region"]).apply(
            lambda x: round(x[p].sum() / x[s].sum() * 100, 2) if x[s].sum() != 0 else 0,
            include_groups=False
        )
        result["profit_margin_by_region"] = margins.to_dict()

    return result


# ─── Master Function ──────────────────────────────────────────────────────────

def prepare_all_analyses(file_source) -> dict:
    """
    Load file, detect schema, run all 6 pre-computations.
    Returns a dict with everything the agent and charts need.
    """
    sheets     = load_file(file_source)
    schema     = detect_schema(sheets)

    main_df    = sheets[schema["main"]].copy()
    returns_df = sheets[schema["returns"]].copy() if schema["returns"] else None
    people_df  = sheets[schema["people"]].copy()  if schema["people"]  else None

    cols    = detect_columns(main_df)
    main_df = prep_orders(main_df, cols)

    return {
        "cols":         cols,
        "schema":       schema,
        "sheet_names":  list(sheets.keys()),
        "total_rows":   len(main_df),
        "total_cols":   len(main_df.columns),
        "column_names": list(main_df.columns),
        "df":           main_df,
        "returns_df":   returns_df,
        "people_df":    people_df,
        "sales":        compute_sales_analysis(main_df, cols),
        "profit":       compute_profitability_analysis(main_df, cols),
        "returns":      compute_returns_analysis(main_df, returns_df, cols),
        "customer":     compute_customer_analysis(main_df, cols),
        "shipping":     compute_shipping_analysis(main_df, cols),
        "regional":     compute_regional_manager_analysis(main_df, people_df, cols),
    }