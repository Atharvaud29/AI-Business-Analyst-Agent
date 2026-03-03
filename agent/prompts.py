import json


SYSTEM_PROMPT = """
You are a senior Business Intelligence Analyst. You receive pre-computed statistical 
summaries of business data and write clear, insightful analysis reports.

Your writing style:
- Use **bold** for key numbers and labels
- Use bullet points for lists of findings
- Be specific — always quote actual numbers
- Be concise but complete — no fluff
- End each section with 2-3 actionable recommendations
- Format currency as $X,XXX (with commas)
- Format percentages as X.X%
"""


def _fmt(data: dict) -> str:
    """Pretty-print a dict as JSON for the prompt."""
    def convert(obj):
        if hasattr(obj, "item"):
            return obj.item()
        return str(obj)
    return json.dumps(data, indent=2, default=convert)


def sales_prompt(data: dict) -> str:
    return f"""
Analyze the following Sales & Revenue data and write a structured report section.

Cover:
1. Total revenue and average order value
2. Revenue trend by year and quarter (growth/decline?)
3. Best and worst performing regions
4. Category and sub-category breakdown
5. Customer segment contribution
6. Top 10 products by revenue

Data:
{_fmt(data)}

End with 2-3 specific recommendations to grow revenue.
"""


def profit_prompt(data: dict) -> str:
    return f"""
Analyze the following Profitability data and write a structured report section.

Cover:
1. Overall profit and margin percentage
2. Profit by category with margin comparison
3. Which sub-categories are loss-making and by how much?
4. Impact of discounting on profit (discount bands vs profit)
5. Top 10 and bottom 10 states by profit
6. Profit by customer segment

Data:
{_fmt(data)}

End with 2-3 specific recommendations to improve profitability.
"""


def returns_prompt(data: dict) -> str:
    if not data.get("available"):
        return "No returns data is available in this dataset. Note this clearly."

    return f"""
Analyze the following Returns data and write a structured report section.

Cover:
1. Overall return volume and return rate
2. Return rates by category and region
3. Which sub-categories have the highest return counts?
4. Which customers return most frequently?
5. Does discounting correlate with higher returns?
6. Return rate by customer segment

Data:
{_fmt(data)}

End with 2-3 specific recommendations to reduce returns.
"""


def customer_prompt(data: dict) -> str:
    return f"""
Analyze the following Customer data and write a structured report section.

Cover:
1. Total customer count
2. Repeat vs one-time customer split
3. Average orders per customer
4. Top 10 customers by sales and by profit
5. Segment-level breakdown (Consumer, Corporate, Home Office)
6. Which segment has the best average order value and profit?

Data:
{_fmt(data)}

End with 2-3 specific recommendations to improve customer retention and value.
"""


def shipping_prompt(data: dict) -> str:
    return f"""
Analyze the following Shipping & Operations data and write a structured report section.

Cover:
1. Breakdown of orders by shipping mode (counts and %)
2. Average shipping days per mode
3. Which mode generates the most revenue? The most profit?
4. Shipping mode preferences by customer segment
5. Shipping mode usage by region
6. Any operational inefficiencies you can spot

Data:
{_fmt(data)}

End with 2-3 specific recommendations to optimize shipping operations.
"""


def regional_prompt(data: dict) -> str:
    return f"""
Analyze the following Regional Manager Performance data and write a structured report section.

Cover:
1. Each region's total sales, average order value, and order count
2. Each region's profit and profit margin — who leads?
3. Manager-to-region mapping and their performance ranking
4. Category performance breakdown within each region
5. Year-over-year growth by region
6. Which region is most consistent? Which needs the most attention?

Data:
{_fmt(data)}

End with 2-3 specific recommendations for regional strategy.
"""