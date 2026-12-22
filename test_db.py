import os
import pymysql
from dotenv import load_dotenv

load_dotenv()

conn = pymysql.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USERNAME"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_DATABASE"),
    connect_timeout=10,
)

with conn.cursor() as cur:
    cur.execute("SHOW TABLES")
    for row in cur.fetchall():
        print(row[0])

conn.close()