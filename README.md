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

## Project structure

- app.py: the final Streamlit chat app, run this one
- db_tools.py: the database tools, get_schema and run_query with read-only safety
- test_db.py: a quick script to check the database connection
- list_models.py: lists the Groq models available to my API key
- main.py: my first console chat agent, the starting point
- main_gettime.py: console agent with clock and calculator tools, where I learned the tool-calling loop

## Learning journey

I built this in stages. First a simple console chatbot, then tool calling with a clock and calculator, then database tools, and finally the Streamlit front end.

## Setup

1. Clone the repo and create a virtual environment.
2. Install packages: pip install streamlit groq python-dotenv pymysql
3. Create a .env file with GROQ_API_KEY, DB_HOST, DB_USERNAME, DB_PASSWORD, DB_DATABASE.
4. Run: python -m streamlit run app.py

## What I learned

Building the agent loop, giving a model tools, and keeping an AI away from write access.

## Author

Harish, software engineer moving into enterprise AI.
