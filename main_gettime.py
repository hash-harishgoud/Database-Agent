import json
from datetime import datetime
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq()
MODEL = "openai/gpt-oss-20b"


# 1. The tool: a plain Python function
def get_current_time():
    return datetime.now().strftime("%A, %d %B %Y, %I:%M %p")


def calculator(expression: str):
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return "Error: only numbers and + - * / ( ) are allowed"
    try:
        return eval(expression, {"__builtins__": {}}, {})
    except Exception as e:
        return f"Error: {e}"


TOOL_FUNCTIONS = {
    "get_current_time": get_current_time,
    "calculator": calculator,
}

# 2. The description the model sees
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current local date and time.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
        {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a math expression like '12 * (3 + 4)'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The math expression to evaluate",
                    }
                },
                "required": ["expression"],
            },
        },
    }
]

messages = [
    {"role": "system", "content": "You are a helpful assistant. Always use the calculator tool for any arithmetic, even simple math. Never calculate in your head."}
]

print("Type q to quit\n")

while True:
    user_input = input("User: ")
    if user_input.lower() == "q":
        break

    messages.append({"role": "user", "content": user_input})

    # 3. The agent loop: keep going until the model stops asking for tools
    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
        )
        msg = response.choices[0].message

        assistant_msg = {"role": "assistant", "content": msg.content or ""}
        if msg.tool_calls:
            assistant_msg["tool_calls"] = [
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
        messages.append(assistant_msg)

        if not msg.tool_calls:
            print(f"Agent: {msg.content}\n")
            break

        for tc in msg.tool_calls:
            args = json.loads(tc.function.arguments or "{}")
            result = TOOL_FUNCTIONS[tc.function.name](**args)
            print(f"  [tool called: {tc.function.name}]")
            messages.append(
                {"role": "tool", "tool_call_id": tc.id, "content": str(result)}
            )