📦 openpyxl
Pandas cannot read .xlsx files on its own. When you call pd.read_excel() or pd.ExcelFile(), pandas uses openpyxl as the engine behind the scenes to actually open and parse the Excel file.

📦 tabulate
This one is used when you call .to_markdown() on a pandas DataFrame — which we use in loader.py for generating clean table previews to send inside GPT prompts. Pandas uses tabulate under the hood to render markdown tables.