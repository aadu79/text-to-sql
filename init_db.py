import sqlite3
import os

DB_PATH = "database.db"
SQL_PATH = "schema.sql"

if not os.path.exists(SQL_PATH):
    raise FileNotFoundError(f"{SQL_PATH} not found in the project directory.")

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

with open(SQL_PATH, "r", encoding="utf-8") as f:
    sql_script = f.read()

cur.executescript(sql_script)
conn.commit()
conn.close()

print(f"Database '{DB_PATH}' created successfully from '{SQL_PATH}'.")
