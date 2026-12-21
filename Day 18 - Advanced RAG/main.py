
import os
import re
import io

import chromadb
import numpy as np
import streamlit as st

from dotenv import load_dotenv
from pypdf import PdfReader
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder
from google import genai


# ==================================================
# CONFIGURATION
# ==================================================

load_dotenv()

st.set_page_config(
    page_title="Advanced RAG Assistant",
    page_icon="📚",
    layout="wide"
)

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

CHUNK_SIZE = 700
CHUNK_OVERLAP = 120

DB_PATH = "./chroma_db"
COLLECTION_NAME = "advanced_rag_documents"


# ==================================================
# LOAD AI MODELS
# ==================================================

@st.cache_resource
def load_models():

    embedding_model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    reranker = CrossEncoder(
        "cross-encoder/ms-marco-MiniLM-L-6-v2"
    )

    return embedding_model, reranker


# ==================================================
# LOAD VECTOR DATABASE
# ==================================================

@st.cache_resource
def load_database():

    client = chromadb.PersistentClient(
        path=DB_PATH
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    return client, collection


# ==================================================
# DOCUMENT EXTRACTION
# ==================================================

def extract_text(uploaded_file):

    if uploaded_file.name.lower().endswith(".pdf"):

        pdf_bytes = uploaded_file.getvalue()

        reader = PdfReader(
            io.BytesIO(pdf_bytes)
        )

        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    else:

        text = uploaded_file.getvalue().decode(
            "utf-8",
            errors="ignore"
        )

    return text


# ==================================================
# TEXT CHUNKING
# ==================================================

def create_chunks(text):

    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    chunks = []

    start = 0

    while start < len(text):

        end = start + CHUNK_SIZE

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - CHUNK_OVERLAP

    return chunks


# ==================================================
# DOCUMENT INDEXING
# ==================================================

def index_documents(files):

    embedding_model, _ = load_models()

    _, collection = load_database()

    documents = []
    ids = []
    metadatas = []

    for file in files:

        text = extract_text(file)

        if not text.strip():
            continue

        chunks = create_chunks(text)

        for index, chunk in enumerate(chunks):

            document_id = (
                f"{file.name}_{index}_{len(documents)}"
            )

            documents.append(chunk)

            ids.append(document_id)

            metadatas.append({
                "source": file.name,
                "chunk": index
            })

    if not documents:
        return 0

    embeddings = embedding_model.encode(
        documents,
        normalize_embeddings=True
    ).tolist()

    collection.upsert(
        documents=documents,
        embeddings=embeddings,
        ids=ids,
        metadatas=metadatas
    )

    return len(documents)


# ==================================================
# SEMANTIC SEARCH
# ==================================================

def semantic_search(
    query,
    collection,
    embedding_model
):

    total_documents = collection.count()

    if total_documents == 0:
        return []

    query_embedding = embedding_model.encode(
        [query],
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(10, total_documents)
    )

    retrieved = []

    for i, document in enumerate(
        results["documents"][0]
    ):

        retrieved.append({
            "text": document,
            "source": results["metadatas"][0][i]["source"],
            "semantic_distance": results["distances"][0][i]
        })

    return retrieved


# ==================================================
# KEYWORD SEARCH USING BM25
# ==================================================

def keyword_search(query, collection):

    all_data = collection.get(
        include=["documents", "metadatas"]
    )

    documents = all_data["documents"]
    metadatas = all_data["metadatas"]

    if not documents:
        return []

    tokenized_docs = [
        doc.lower().split()
        for doc in documents
    ]

    bm25 = BM25Okapi(tokenized_docs)

    scores = bm25.get_scores(
        query.lower().split()
    )

    top_indices = np.argsort(scores)[::-1][:10]

    results = []

    for index in top_indices:

        if scores[index] > 0:

            results.append({
                "text": documents[index],
                "source": metadatas[index]["source"],
                "keyword_score": float(scores[index])
            })

    return results


# ==================================================
# HYBRID SEARCH
# ==================================================

def hybrid_search(
    query,
    collection,
    embedding_model
):

    semantic_results = semantic_search(
        query,
        collection,
        embedding_model
    )

    keyword_results = keyword_search(
        query,
        collection
    )

    # Reciprocal Rank Fusion

    combined_scores = {}
    document_lookup = {}

    rank_constant = 60

    search_methods = [
        semantic_results,
        keyword_results
    ]

    for results in search_methods:

        for rank, item in enumerate(
            results,
            start=1
        ):

            key = item["text"]

            combined_scores[key] = (
                combined_scores.get(key, 0)
                + 1 / (rank_constant + rank)
            )

            document_lookup[key] = item

    ranked = sorted(
        combined_scores,
        key=combined_scores.get,
        reverse=True
    )

    final_results = []

    for document in ranked:

        item = document_lookup[document].copy()

        item["hybrid_score"] = combined_scores[document]

        final_results.append(item)

    return final_results[:10]


# ==================================================
# DOCUMENT RERANKING
# ==================================================

def rerank_results(
    query,
    results,
    reranker
):

    if not results:
        return []

    pairs = [
        [query, item["text"]]
        for item in results
    ]

    scores = reranker.predict(pairs)

    reranked = []

    for item, score in zip(results, scores):

        new_item = item.copy()

        new_item["rerank_score"] = float(score)

        reranked.append(new_item)

    reranked.sort(
        key=lambda x: x["rerank_score"],
        reverse=True
    )

    return reranked[:5]


# ==================================================
# GEMINI ANSWER GENERATION
# ==================================================

def generate_answer(query, results):

    if not API_KEY:

        return (
            "Gemini API key is missing. "
            "Please configure your .env file."
        )

    if not results:

        return (
            "The requested information is not "
            "available in the uploaded documents."
        )

    context = "\n\n".join(
        f"Source: {item['source']}\n{item['text']}"
        for item in results
    )

    client = genai.Client(
        api_key=API_KEY
    )

    prompt = f"""
You are a document question-answering assistant.

Answer the user's question using ONLY the supplied context.

Rules:

1. Do not invent information.
2. If the answer is not supported by the context,
   clearly say that the information is not available
   in the uploaded documents.
3. Keep the answer clear and relevant.
4. Mention the source file when possible.

CONTEXT:

{context}

QUESTION:

{query}

ANSWER:
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text or "No answer was generated."


# ==================================================
# STREAMLIT APPLICATION
# ==================================================

st.title("📚 Advanced RAG Document Assistant")

st.write(
    "Ask questions about your documents using "
    "Hybrid Search and AI-powered Reranking."
)


# ==================================================
# SIDEBAR - DOCUMENT UPLOAD
# ==================================================

st.sidebar.header("Knowledge Base")

uploaded_files = st.sidebar.file_uploader(
    "Upload PDF or TXT documents",
    type=["pdf", "txt"],
    accept_multiple_files=True
)


if st.sidebar.button("Process Documents"):

    if uploaded_files:

        with st.spinner("Processing documents..."):

            try:

                count = index_documents(
                    uploaded_files
                )

                if count > 0:

                    st.sidebar.success(
                        f"Successfully indexed {count} chunks!"
                    )

                else:

                    st.sidebar.warning(
                        "No readable text found in the uploaded documents."
                    )

            except Exception as error:

                st.sidebar.error(
                    f"Processing error: {error}"
                )

    else:

        st.sidebar.warning(
            "Please upload documents first."
        )


# ==================================================
# QUESTION ANSWERING
# ==================================================

st.header("Ask Your Documents")

query = st.text_input(
    "Enter your question"
)


if st.button("Search and Generate Answer"):

    if not query.strip():

        st.warning(
            "Please enter a question."
        )

    else:

        try:

            client, collection = load_database()

            if collection.count() == 0:

                st.warning(
                    "Please upload and process documents first."
                )

            else:

                embedding_model, reranker = load_models()

                # HYBRID SEARCH

                with st.spinner(
                    "Performing Hybrid Search..."
                ):

                    hybrid_results = hybrid_search(
                        query,
                        collection,
                        embedding_model
                    )

                st.subheader(
                    "1. Hybrid Search Results"
                )

                if hybrid_results:

                    for index, item in enumerate(
                        hybrid_results,
                        start=1
                    ):

                        with st.expander(
                            f"Result {index} - {item['source']}"
                        ):

                            st.write(
                                item["text"]
                            )

                            st.write(
                                "Hybrid Score:",
                                round(item["hybrid_score"], 5)
                            )

                else:

                    st.info(
                        "No relevant keyword or semantic results found."
                    )

                # RERANKING

                with st.spinner(
                    "Reranking retrieved documents..."
                ):

                    final_results = rerank_results(
                        query,
                        hybrid_results,
                        reranker
                    )

                st.subheader(
                    "2. Reranked Results"
                )

                for index, item in enumerate(
                    final_results,
                    start=1
                ):

                    st.write(
                        f"**Rank {index} — {item['source']}**"
                    )

                    st.write(
                        item["text"]
                    )

                    st.write(
                        "Reranking Score:",
                        round(item["rerank_score"], 4)
                    )

                # ANSWER GENERATION

                st.subheader(
                    "3. AI Generated Answer"
                )

                with st.spinner(
                    "Generating answer with Gemini..."
                ):

                    answer = generate_answer(
                        query,
                        final_results
                    )

                st.success(answer)

                # SOURCES

                st.subheader(
                    "4. Sources"
                )

                sources = sorted(
                    set(
                        item["source"]
                        for item in final_results
                    )
                )

                for source in sources:

                    st.write(
                        f"📄 {source}"
                    )

        except Exception as error:

            st.error(
                f"An error occurred: {error}"
            )


# ==================================================
# DATABASE INFORMATION
# ==================================================

st.sidebar.divider()

st.sidebar.subheader(
    "Database Information"
)

try:

    _, collection = load_database()

    st.sidebar.metric(
        "Total Indexed Chunks",
        collection.count()
    )

except Exception:

    st.sidebar.info(
        "Database not initialized yet."
    )
