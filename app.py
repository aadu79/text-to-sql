from tabulate import tabulate
from text2sql.engine import text_to_sql, execute_sql, call_groq_chat

def run_interactive():
    print("GROQ Text-to-SQL CLI. Type 'exit' to quit.")
    print("Prefix queries with 'exec:' to generate and optionally execute against local database.db")
    
    while True:
        q = input("\nAsk: ").strip()
        if not q:
            continue
        if q.lower() in {"exit", "quit"}:
            break

        do_exec = False
        if q.lower().startswith("exec:"):
            do_exec = True
            q = q[len("exec:"):].strip()

        sql = text_to_sql(q)
        print("\n=== Generated SQL ===")
        print(sql)

        if do_exec:
            # Generate contextual follow-up question
            followup_question = call_groq_chat(
                f"The user asked: '{q}'. Generate a short follow-up question asking if the user wants to see the database results."
            )
            show_data = input(f"\n{followup_question} (yes/no): ").strip().lower()

            if show_data == "yes":
                try:
                    res = execute_sql(sql)
                    if res["rows"]:
                        print("\n=== Query Result ===")
                        print(tabulate(res["rows"], headers=res["columns"], tablefmt="fancy_grid"))
                    else:
                        print("\nNo rows returned.")
                except Exception as e:
                    print("Execution error:", e)
            else:
                print("Data display skipped.")
