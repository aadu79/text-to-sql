import sys
from text2sql.engine import text_to_sql, execute_sql

def main():
    if len(sys.argv) < 2:
        print("Usage: python cli.py \"your question here\" [--exec]")
        return
    question = " ".join(sys.argv[1:])
    sql = text_to_sql(question)
    print("\nGenerated SQL:\n", sql)
    if "--exec" in sys.argv:
        try:
            res = execute_sql(sql)
            print("\nColumns:", res["columns"])
            for r in res["rows"]:
                print(r)
        except Exception as e:
            print("Execution error:", e)

if __name__ == "__main__":
    main()
