import os
import json
import requests
import sqlite3
import re
from typing import Optional

# Load schema once
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "..", "schema.json")
with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
    SCHEMA = json.load(f)

# Groq API endpoint & default model
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"

# Forbidden SQL words & patterns to avoid destructive queries
FORBIDDEN_WORDS = {"drop", "delete", "truncate", "alter", "update", "insert", "create"}
FORBIDDEN_PATTERNS = [
    re.compile(r";\s*drop", re.I),
    re.compile(r"--", re.I)
]

def _load_api_key() -> Optional[str]:
    """Load API key from environment variable."""
    return os.environ.get("GROQ_API_KEY")

def _safety_check_sql(sql: str) -> bool:
    """Check for forbidden words/patterns."""
    low = sql.lower()
    for w in FORBIDDEN_WORDS:
        if re.search(rf"\b{w}\b", low):
            return False
    for p in FORBIDDEN_PATTERNS:
        if p.search(sql):
            return False
    return True

def _sanitize_model_sql(sql: str) -> str:
    """Clean LLM output: remove extra text and markdown, keep first SELECT statement."""
    sql = sql.strip()

    # Remove Markdown fences
    sql = re.sub(r"^```sql\s*", "", sql, flags=re.I)
    sql = re.sub(r"\s*```$", "", sql, flags=re.I)

    # Remove any text before the first SELECT
    match = re.search(r"select\b", sql, flags=re.I)
    if match:
        sql = sql[match.start():]

    # Remove surrounding quotes
    if (sql.startswith('"') and sql.endswith('"')) or (sql.startswith("'") and sql.endswith("'")):
        sql = sql[1:-1].strip()

    # Take only the first semicolon-terminated statement
    if ";" in sql:
        sql = sql.split(";")[0] + ";"

    return sql

def call_groq_chat(prompt: str, model: str = DEFAULT_MODEL, api_key: Optional[str] = None, timeout: int = 60) -> str:
    """Call Groq API to get a response from natural language question."""
    if api_key is None:
        api_key = _load_api_key()
    if not api_key:
        raise RuntimeError("GROQ_API_KEY environment variable not set.")

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": (
                "You are a SQL assistant. "
                "Return ONLY a valid SQL SELECT query that works on SQLite/Postgres. "
                "Do not produce destructive statements or extra text."
            )},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0,
        "max_tokens": 512
    }

    resp = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()

    if "choices" in data and len(data["choices"]) > 0:
        choice = data["choices"][0]
        if "message" in choice and isinstance(choice["message"], dict):
            return choice["message"].get("content", "").strip()
        return choice.get("text", "").strip()
    return data.get("text", "")

def build_prompt(question: str) -> str:
    """Build prompt including schema for Groq model."""
    schema_text = json.dumps(SCHEMA, indent=2)
    return f"Schema:\n{schema_text}\n\nUser question: \"{question}\""

def text_to_sql(question: str, model: str = DEFAULT_MODEL) -> str:
    """Generate SQL from natural language question using Groq."""
    prompt = build_prompt(question)
    raw = call_groq_chat(prompt=prompt, model=model)
    sql = _sanitize_model_sql(raw)
    if not _safety_check_sql(sql):
        return "-- Unsafe SQL detected."
    return sql

def generate_followup_question(user_question: str) -> str:
    """Ask Groq to generate a follow-up question dynamically."""
    prompt = (
        f"The user asked: '{user_question}'.\n"
        "Generate a short follow-up question asking if the user wants to see the database results. "
        "Do not include SQL or extra explanation. Only the question."
    )
    followup = call_groq_chat(prompt)
    return followup

def execute_sql(sql: str, db_path: str = "database.db") -> dict:
    """
    Execute read-only SELECT query against local SQLite DB.
    Returns dictionary: {"columns": [...], "rows": [...]}
    """
    if not _safety_check_sql(sql):
        raise RuntimeError("Unsafe SQL detected; refusing to execute.")
    if not re.match(r"^\s*select\b", sql, re.I):
        raise RuntimeError("Only SELECT queries can be executed.")

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        cols = rows[0].keys() if rows else []
        return {"columns": list(cols), "rows": [tuple(r) for r in rows]}
    finally:
        conn.close()
