import json
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from db_tools import get_schema, run_query

load_dotenv()
client = Groq()
MODEL = "openai/gpt-oss-20b"

TOOL_FUNCTIONS = {"get_schema": get_schema, "run_query": run_query}

def trimmed(messages, keep=2):
    system = messages[0]
    rest = messages[1:]
    user_positions = [i for i, m in enumerate(rest) if m["role"] == "user"]
    if len(user_positions) <= keep:
        return messages
    start = user_positions[-keep]
    return [system] + rest[start:]

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_schema",
            "description": "List all tables and their columns in the database. Always call this before writing a query.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_query",
            "description": "Run a read-only SQL SELECT query and return the rows.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sql": {"type": "string", "description": "A single SELECT statement"}
                },
                "required": ["sql"],
            },
        },
    },
]

SYSTEM_PROMPT = (
    "You are a database assistant. Always call get_schema first to see the real "
    "tables and columns. Never guess names. Use run_query for data, SELECT only. "
    "Answer in plain words."
)

st.title("Talk to my database")

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

for m in st.session_state.messages:
    if m["role"] in ("user", "assistant") and m.get("content"):
        with st.chat_message(m["role"]):
            st.write(m["content"])

if prompt := st.chat_input("Ask about your data"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        while True:
            response = client.chat.completions.create(
                model=MODEL,
                messages=trimmed(st.session_state.messages),
                tools=tools,
            )
            msg = response.choices[0].message

            entry = {"role": "assistant", "content": msg.content or ""}
            if msg.tool_calls:
                entry["tool_calls"] = [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in msg.tool_calls
                ]
            st.session_state.messages.append(entry)

            if not msg.tool_calls:
                st.write(msg.content)
                break

            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments or "{}")
                st.caption(f"Using tool: {tc.function.name}")
                result = TOOL_FUNCTIONS[tc.function.name](**args)
                st.session_state.messages.append(
                    {"role": "tool", "tool_call_id": tc.id, "content": str(result)}
                )