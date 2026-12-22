# Database Agent

An AI agent that lets you chat with a MySQL database in plain English. Ask a question, and the agent looks at the database structure, writes the SQL, runs it, and explains the result.

## How it works

1. You type a question in the chat page.
2. The model calls a schema tool to see the real tables and columns.
3. It writes a SELECT query and calls a query tool to run it.
4. The result comes back and the model answers in plain words.

## Tech stack

- Python
- Groq API (open model, gpt-oss-20b)
- Streamlit for the chat interface
- MySQL with PyMySQL

## Safety

- Only SELECT queries are allowed.
- Dangerous keywords are blocked.
- Every database session is set to read-only.
- Results are capped at 50 rows.
- Only the last 5 questions are sent as context.

## Setup

1. Clone the repo and create a virtual environment.
2. Install packages: pip install streamlit groq python-dotenv pymysql
3. Create a .env file with GROQ_API_KEY, DB_HOST, DB_USERNAME, DB_PASSWORD, DB_DATABASE.
4. Run: python -m streamlit run app.py

## What I learned

Building the agent loop, giving a model tools, and keeping an AI away from write access.

## Author

Harish, software engineer moving into enterprise AI.
