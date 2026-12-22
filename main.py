from dotenv import load_dotenv
from groq import Groq

load_dotenv()  # reads GROQ_API_KEY from .env

client = Groq()
MODEL = "openai/gpt-oss-20b"

messages = [{"role": "system", "content": "You are a helpful assistant."}]

print("Type q to quit\n")

while True:
    user_input = input("User: ")
    if user_input.lower() == "q":
        break

    messages.append({"role": "user", "content": user_input})

    stream = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.7,
        max_tokens=1000,
        stream=True,
    )

    print("Agent: ", end="", flush=True)
    reply = ""
    for chunk in stream:
        piece = chunk.choices[0].delta.content or ""
        print(piece, end="", flush=True)
        reply += piece
    print()

    messages.append({"role": "assistant", "content": reply})