# Text-to-SQL Agent (Rule-Based, Schema-Aware)


## Quick Start


# 1) Create & activate venv (optional)
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate


# 2) Install deps
pip install -r requirements.txt


# 3) Try the CLI
python cli.py --schema schema/sample_schema.yml "Show me all items in Electronics category"


# 4) Run the API server
uvicorn text2sql.app:app --reload --port 8000


# 5) Open the browser UI
open frontend/index.html # or double-click it
# (The page uses fetch to http://localhost:8000/generate)


## Input examples
- "Show me all items in Electronics category"
- "List item name and price where category is Electronics and price > 100 order by price desc limit 5"
- "How many orders in 2024?"
- "Total revenue by month in 2023"
- "Show customers and their orders"


## Add your own schema
Edit `schema/sample_schema.yml` with your tables/columns. The agent will use it for validation and synonym mapping.


## Swap in an LLM later
See `text2sql/llm_bridge.py`. You can route to an LLM and keep `generator.py` for safe SQL construction.