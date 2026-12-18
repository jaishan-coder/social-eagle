from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini")

prompts = [
    "What is the capital of Tamil Nadu? Answer in one word.",
    "In 3 short sentences, explain what LangSmith is used for.",
    "Write a 300-word beginner's guide to making idli batter at home, with numbered steps.",
]

for i, p in enumerate(prompts, start=1):
    print(f"\n--- Prompt {i}: {p}")
    print(llm.invoke(p).content)