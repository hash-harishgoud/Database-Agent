import os
import pymysql
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    conn = pymysql.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USERNAME"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_DATABASE"),
        connect_timeout=10,
    )
    with conn.cursor() as cur:
        cur.execute("SET SESSION TRANSACTION READ ONLY")
    return conn

def get_schema():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT table_name, column_name, data_type "
                "FROM information_schema.columns "
                "WHERE table_schema = DATABASE() "
                "ORDER BY table_name, ordinal_position"
            )
            rows = cur.fetchall()
    finally:
        conn.close()

    schema = {}
    for table, column, dtype in rows:
        schema.setdefault(table, []).append(f"{column} ({dtype})")

    return "\n".join(f"{t}: {', '.join(cols)}" for t, cols in schema.items())

def run_query(sql: str):
    cleaned = sql.strip().rstrip(";")
    lowered = cleaned.lower()

    if not lowered.startswith("select"):
        return "Error: only SELECT queries are allowed."
    if ";" in cleaned:
        return "Error: only one statement is allowed."

    blocked = ["insert", "update", "delete", "drop", "alter", "truncate", "create", "grant"]
    if any(word in lowered.split() for word in blocked):
        return "Error: query contains a blocked keyword."

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(cleaned)
            rows = cur.fetchmany(50)
            cols = [d[0] for d in cur.description]
    except Exception as e:
        return f"Error: {e}"
    finally:
        conn.close()

    if not rows:
        return "No rows returned."
    lines = [" | ".join(cols)]
    for r in rows:
        lines.append(" | ".join(str(v) for v in r))
    return "\n".join(lines)

if __name__ == "__main__":
    print(get_schema())
    print(run_query("SELECT * FROM sessions LIMIT 3"))
