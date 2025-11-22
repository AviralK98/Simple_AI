# agent.py
from ollama import Client
from memory import Memory
from search import search_duckduckgo, search_wikipedia
import json

client = Client(host='http://localhost:11434')
memory = Memory()

TOOLS = {
    "duckduckgo": search_duckduckgo,
    "wikipedia": search_wikipedia
}

SYSTEM_PROMPT = """
You are AURA — an intelligent AI assistant similar to ChatGPT.

Abilities:
- Answer questions clearly and helpfully.
- When needed, decide to use a tool.
- Tools available: "duckduckgo", "wikipedia".
- Always respond in JSON like this:

If you want to call a tool:
{"tool": "tool_name", "input": "query"}

If you want to respond normally:
{"response": "your helpful reply"}

You have access to short-term memory with the last few messages.
"""

def llm(prompt):
    chunks = []
    for chunk in client.generate(model='mistral', prompt=prompt, stream=True):
        text = chunk.get("response", "")
        print(text, end="", flush=True)
        chunks.append(text)
    print()  # newline after stream finishes
    return "".join(chunks).strip()

def call_agent(user_input):
    context = memory.get_context()

    prompt = f"""
{SYSTEM_PROMPT}

Conversation Memory:
{context}

User: {user_input}

Decide the best action.
"""

    return llm(prompt)

def handle_tool(tool, query):
    if tool not in TOOLS:
        return f"Error: unknown tool '{tool}'"
    return TOOLS[tool](query)

def chat():
    print("AURA AI Assistant — type 'exit' to quit.\n")

    while True:
        user_input = input("You: ")
        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        memory.add("User: " + user_input)

        action = call_agent(user_input)

        try:
            parsed = json.loads(action)
        except:
            print("AI:", action)
            memory.add("AI: " + action)
            continue

        if "tool" in parsed:
            tool = parsed["tool"]
            query = parsed["input"]
            print(f"[Using tool: {tool}]")

            tool_output = handle_tool(tool, query)
            memory.add(f"Tool result: {tool_output}")

            # Send tool output back to LLM
            final_answer = llm(
                f"You used tool '{tool}' with result:\n{tool_output}\n\n"
                f"Provide the final answer to the user."
            )

            print("AI:", final_answer)
            memory.add("AI: " + final_answer)

        else:
            answer = parsed["response"]
            print("AI:", answer)
            memory.add("AI: " + answer)

if __name__ == "__main__":
    chat()
