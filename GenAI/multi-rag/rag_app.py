import os
import tempfile

import streamlit as st
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS

st.title("Multi-PDF Q&A with Sources")

# The API key comes from an environment variable, never from the code
if not os.getenv("OPENAI_API_KEY"):
    st.error("OPENAI_API_KEY is not set. Set it in the terminal, then run the app again.")
    st.stop()

files = st.file_uploader("Upload PDFs", type="pdf", accept_multiple_files=True)

# Build ONE vector store from all uploaded PDFs (rebuild only if the files change)
names = sorted(f.name for f in files) if files else []
if files and st.session_state.get("indexed_files") != names:
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = []

    with st.spinner("Reading and indexing your PDFs..."):
        for f in files:
            # PyPDFLoader needs a file on disk, so save the upload to a temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                tmp.write(f.getvalue())
            pages = PyPDFLoader(tmp.name).load()   # one document per page, page number in metadata
            os.remove(tmp.name)

            for page in pages:
                page.metadata["source"] = f.name    # show the real file name, not the temp path
            chunks += splitter.split_documents(pages)   # page metadata is kept on every chunk

        if not chunks:
            st.error("No text found in these PDFs. Scanned PDFs without text can't be read.")
            st.stop()

        st.session_state.store = FAISS.from_documents(chunks, OpenAIEmbeddings())
        st.session_state.indexed_files = names
        st.session_state.chunk_count = len(chunks)

# Ask questions across every document
if files and "store" in st.session_state:
    st.success(f"Indexed {st.session_state.chunk_count} chunks from {len(names)} files: "
               + ", ".join(names))

    question = st.text_input("Ask a question about your PDFs")

    if question:
        docs = st.session_state.store.as_retriever(search_kwargs={"k": 4}).invoke(question)

        # Label each chunk with its file and page so the model can say where facts came from
        context = "\n\n".join(
            f"[{d.metadata['source']} - page {d.metadata['page'] + 1}]\n{d.page_content}"
            for d in docs
        )
        prompt = f"""Answer the question using only the context below.
If the documents disagree, say so clearly and give each answer with its file name.
If the answer is not in the context, say "I could not find this in the documents."

Context:
{context}

Question: {question}"""

        answer = ChatOpenAI(model="gpt-4o-mini", temperature=0).invoke(prompt).content
        st.markdown(f"**Answer:** {answer}")

        # Sources from the chunk metadata (page + 1 because PyPDFLoader counts from 0)
        sources = dict.fromkeys(f"{d.metadata['source']} - page {d.metadata['page'] + 1}"
                                for d in docs)
        st.caption("Sources: " + " | ".join(sources))