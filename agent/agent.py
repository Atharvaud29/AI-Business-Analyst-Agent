import os
from openai import OpenAI
from dotenv import load_dotenv
from agent.prompts import (
    SYSTEM_PROMPT,
    sales_prompt, profit_prompt, returns_prompt,
    customer_prompt, shipping_prompt, regional_prompt,
)

# Load API key from .env file
load_dotenv()


SECTIONS = [
    ("💰 Sales & Revenue Analysis",       "sales",    sales_prompt),
    ("📈 Profitability Analysis",          "profit",   profit_prompt),
    ("🔄 Returns Analysis",                "returns",  returns_prompt),
    ("👥 Customer Analysis",               "customer", customer_prompt),
    ("🚚 Shipping & Operations Analysis",  "shipping", shipping_prompt),
    ("🧑‍💼 Regional Manager Performance", "regional", regional_prompt),
]


def get_client() -> OpenAI:
    """Load OpenAI client using API key from .env file."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY not found. "
            "Please add it to your .env file as: OPENAI_API_KEY=sk-your-key-here"
        )
    return OpenAI(api_key=api_key)


def run_section(client: OpenAI, model: str, prompt_fn, data: dict) -> str:
    """Run a single analysis section via OpenAI."""
    prompt = prompt_fn(data)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": prompt},
        ],
        temperature=0.3,
    )
    return response.choices[0].message.content


def run_all_sections(analyses: dict, model: str,
                     progress_callback=None) -> dict[str, str]:
    """
    Run all 6 analysis sections sequentially.
    Returns dict of {section_label: markdown_text}
    """
    client = get_client()
    results = {}

    for i, (label, key, prompt_fn) in enumerate(SECTIONS):
        if progress_callback:
            progress_callback(i, label)
        try:
            results[label] = run_section(client, model, prompt_fn, analyses[key])
        except Exception as e:
            results[label] = f"⚠️ Error generating this section: {str(e)}"

    if progress_callback:
        progress_callback(len(SECTIONS), "Done")

    return results