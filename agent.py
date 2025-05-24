# agent.py
from ollama import Client
from memory import Memory
from search import search_duckduckgo, search_wikipedia

client = Client(host='http://localhost:11434')
memory = Memory()

def call_llm(prompt):
    response = client.generate(model='mistral', prompt=prompt)
    return response['response'].strip()

def get_goal():
    return call_llm("Invent a new useful goal for an autonomous AI agent to explore today.")

def create_plan(goal):
    return call_llm(f"Break this goal down into 3 logical steps:\nGoal: {goal}")

def execute_step(step):
    # Check if internet help is needed
    if any(x in step.lower() for x in ["search", "find", "look up"]):
        web_info = search_duckduckgo(step)
        wiki_info = search_wikipedia(step)
        step += f"\n\n[DuckDuckGo Info]\n{web_info}\n\n[Wikipedia Info]\n{wiki_info}"
    return call_llm(f"Execute the following task step:\n{step}")

def reflect(goal, result):
    return call_llm(f"Reflect on the outcome of this goal: {goal}\nResult: {result}\nWhat could be improved?")

def main():
    while True:
        goal = get_goal()
        print(f"\n🎯 Goal: {goal}")

        plan = create_plan(goal)
        print(f"📝 Plan:\n{plan}")

        memory.add(goal + "\n" + plan)
        steps = plan.split('\n')
        results = ""

        for step in steps:
            if not step.strip(): continue
            result = execute_step(step)
            print(f"✅ Result: {result}")
            memory.add(result)
            results += result + "\n"

        reflection = reflect(goal, results)
        print(f"🧠 Reflection: {reflection}")
        memory.add(reflection)

        again = input("\n🔁 Run again? (y/n): ").strip().lower()
        if again != "y":
            break

if __name__ == "__main__":
    main()
