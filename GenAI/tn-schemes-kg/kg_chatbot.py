"""
Tamil Nadu Schemes Chatbot - RAG over a knowledge graph.
Run build_kg.py first to create graph.json.
"""
import json
import os
import re

import networkx as nx
import streamlit as st
import streamlit.components.v1 as components
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from pyvis.network import Network

st.set_page_config(page_title="TN Schemes Chatbot", layout="wide")
st.title("Tamil Nadu Schemes Chatbot")
st.caption("Agriculture - Farmers Welfare Department schemes from tn.gov.in, answered from a knowledge graph")

if not os.getenv("OPENAI_API_KEY"):
    st.error("OPENAI_API_KEY is not set. Set it in the terminal, then run the app again.")
    st.stop()
if not os.path.exists("graph.json"):
    st.error("graph.json not found. Run  python build_kg.py  first.")
    st.stop()


def fact_sheet(G, schemes, name):
    """All facts about one scheme, as plain sentences."""
    s = schemes[name]
    lines = [f"Scheme: {name}"]
    lines += [f"- {d['relation']}: {target}" for _, target, d in G.out_edges(name, data=True)]
    lines += [f"- Funding: {s['funding']}", f"- How to apply: {s['how_to_apply']}",
              f"- Description: {s['description']}"]
    return "\n".join(lines)


@st.cache_resource
def load_graph():
    data = json.load(open("graph.json", encoding="utf-8"))
    schemes = {s["name"]: s for s in data["schemes"]}
    G = nx.MultiDiGraph()
    for subject, relation, obj in data["triples"]:
        G.add_edge(subject, obj, relation=relation)
    docs = [Document(page_content=fact_sheet(G, schemes, n), metadata={"name": n}) for n in schemes]
    store = FAISS.from_documents(docs, OpenAIEmbeddings())
    return G, schemes, store


G, schemes, store = load_graph()


def retrieve(question):
    """Graph lookup + meaning search. Returns (context text, scheme names used)."""
    q = question.lower()
    entity_lines, score = [], {}

    # 1. Graph: things named in the question (Paddy, Women, SIPCOT, ...) -> every scheme linked to them.
    #    A scheme linked to more of them scores higher ("pulses" + "farmers" beats just "farmers").
    for node in G.nodes:
        if node in schemes:
            continue
        base = node.lower().rstrip("s") if len(node) > 4 else node.lower()
        if re.search(rf"\b{re.escape(base)}s?\b", q):
            names = sorted(set(G.predecessors(node)))
            entity_lines.append(f"'{node}' is linked to {len(names)} schemes: " + "; ".join(names))
            for n in names:
                score[n] = score.get(n, 0) + 1

    # 2. Meaning: the schemes whose facts are closest to the question
    for d in store.similarity_search(question, k=4):
        score[d.metadata["name"]] = score.get(d.metadata["name"], 0) + 0.5

    used = sorted(score, key=score.get, reverse=True)[:6]
    context = "\n".join(entity_lines) + "\n\n" + "\n\n".join(fact_sheet(G, schemes, n) for n in used)
    return context.strip(), used


question = st.chat_input("Ask about a scheme, e.g. Which schemes help pulses farmers?")
tab_chat, tab_graph = st.tabs(["Chat", "Knowledge graph"])

with tab_chat:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        context, used = retrieve(question)
        prompt = f"""You answer questions about Tamil Nadu government schemes.
Use only the knowledge graph facts below. Name the schemes you use.
If the facts do not answer the question, say "I could not find this in the scheme data."

Facts:
{context}

Question: {question}"""
        answer = ChatOpenAI(model="gpt-4o-mini", temperature=0).invoke(prompt).content
        sources = "\n".join(f"- [{n}]({schemes[n]['url']})" for n in used)
        reply = f"{answer}\n\n**Sources:**\n{sources}"

        with st.chat_message("assistant"):
            st.markdown(reply)
            with st.expander("Knowledge graph facts used"):
                st.text(context)
        st.session_state.messages.append({"role": "assistant", "content": reply})

with tab_graph:
    st.write(f"{len(schemes)} schemes, {G.number_of_nodes()} nodes, {G.number_of_edges()} facts. "
             "Orange = scheme, blue = linked thing. Drag to explore, scroll to zoom.")
    net = Network(height="650px", width="100%", directed=True, cdn_resources="in_line")
    for node in G.nodes:
        net.add_node(node, label=node[:25], title=node, size=12, font={"size": 10},
                     color="#e07b39" if node in schemes else "#4a90d9")
    for a, b, d in G.edges(data=True):
        net.add_edge(a, b, title=d["relation"], width=0.5)

    # Lay the graph out once, then switch physics off so it stops shaking
    html = net.generate_html().replace(
        "network = new vis.Network(container, data, options);",
        "network = new vis.Network(container, data, options);"
        "network.once('stabilizationIterationsDone', function () {"
        " network.setOptions({ physics: false }); });",
    )
    components.html(html, height=670)
