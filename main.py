import requests
import json
import time

url = "http://localhost:11434/api/chat"

messages = [
    {
        "role": "system",
        "content": "You are AETHER, a personal AI assistant. "
                   "Always communicate in English. "
                   "Be intelligent, concise, friendly and slightly sarcastic."
    }
]

print("AETHER is online.")
print("Type 'exit' to quit.\n")

while True:

    user_input = input("You: ").strip()

    if user_input.lower() == "exit":
        print("AETHER: Going offline.")
        break

    if not user_input:
        continue

    messages.append({
        "role": "user",
        "content": user_input
    })

    data = {
        "model": "qwen3:4b-instruct",
        "messages": messages,
        "stream": True
    }

    start = time.perf_counter()

    response = requests.post(
        url,
        json=data,
        stream=True,
        timeout=180
    )

    response.raise_for_status()

    print("\nAETHER: ", end="", flush=True)

    reply = ""
    first_token = None

    for line in response.iter_lines(chunk_size=1):
        if line:
            chunk = json.loads(line)

            if "error" in chunk:
                raise RuntimeError(chunk["error"])

            text = chunk.get("message", {}).get("content", "")

            if text and first_token is None:
                first_token = time.perf_counter() - start

            print(text, end="", flush=True)

            reply += text

            if chunk.get("done"):
                break

    elapsed = time.perf_counter() - start

    print("\n")

    if first_token is not None:
        print(f"First token: {first_token:.2f}s")

    print(f"Total time: {elapsed:.2f}s\n")

    messages.append({
        "role": "assistant",
        "content": reply
    })