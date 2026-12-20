from langchain_openai import ChatOpenAI

# The API key is read from the OPENAI_API_KEY environment variable
llm = ChatOpenAI(model="gpt-4o-mini")

prompt = """Give me exactly 5 healthy South Indian vegetarian breakfast ideas.
Healthy means: high in protein or fibre, low in oil and sugar, not deep-fried.
Format: a numbered list from 1 to 5, one line each, dish name and main ingredients.
No introduction and no closing text. Only the 5 lines."""

reply = llm.invoke(prompt)

#print(reply)          # shows the whole message object (try this once)
print(reply.content)    # only the text of the reply