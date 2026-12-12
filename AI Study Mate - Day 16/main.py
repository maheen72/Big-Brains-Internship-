
import os
import tempfile
import streamlit as st
import chromadb

from dotenv import load_dotenv
from google import genai
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader


# -----------------------------------
# 1. CONFIGURATION
# -----------------------------------

load_dotenv()

API_KEY = os.getenv("GENAI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

st.set_page_config(
    page_title="AI StudyMate",
    page_icon="🎓",
    layout="wide"
)


# -----------------------------------
# 2. INITIALIZE AI AND DATABASE
# -----------------------------------

@st.cache_resource
def initialize_app():

    if not API_KEY:
        raise ValueError("Gemini API key is missing. Check your .env file.")

    client = genai.Client(api_key=API_KEY)

    embedding_model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    database = chromadb.PersistentClient(
        path="./.chroma_db"
    )

    collection = database.get_or_create_collection(
        name="ai_studymate",
        metadata={"hnsw:space": "cosine"}
    )

    return client, embedding_model, collection


# -----------------------------------
# 3. DOCUMENT PROCESSING
# -----------------------------------

def extract_text(uploaded_file):

    if uploaded_file.name.lower().endswith(".pdf"):

        with tempfile.NamedTemporaryFile(
            delete=False, suffix=".pdf"
        ) as temp_file:

            temp_file.write(uploaded_file.getvalue())
            temp_path = temp_file.name

        try:
            reader = PdfReader(temp_path)

            text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        finally:
            os.remove(temp_path)

        return text

    elif uploaded_file.name.lower().endswith(".txt"):

        return uploaded_file.getvalue().decode(
            "utf-8", errors="replace"
        )

    return ""


def split_into_chunks(text, chunk_size=800, overlap=150):

    words = text.split()
    chunks = []

    for start in range(0, len(words), chunk_size - overlap):

        chunk = " ".join(
            words[start:start + chunk_size]
        )

        if chunk.strip():
            chunks.append(chunk)

    return chunks


# -----------------------------------
# 4. STORE DOCUMENTS IN CHROMADB
# -----------------------------------

def add_document(uploaded_file, embedding_model, collection):

    text = extract_text(uploaded_file)

    if not text.strip():
        raise ValueError(
            "No readable text found in this document."
        )

    chunks = split_into_chunks(text)

    embeddings = embedding_model.encode(
        chunks,
        normalize_embeddings=True
    ).tolist()

    document_id = str(abs(hash(uploaded_file.name)))

    ids = [
        f"{document_id}_{i}"
        for i in range(len(chunks))
    ]

    metadatas = [
        {
            "filename": uploaded_file.name,
            "chunk": i
        }
        for i in range(len(chunks))
    ]

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)


# -----------------------------------
# 5. RETRIEVE RELEVANT INFORMATION
# -----------------------------------

def retrieve_context(question, embedding_model, collection):

    if collection.count() == 0:
        return [], []

    query_embedding = embedding_model.encode(
        [question],
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(4, collection.count())
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    return documents, metadatas


# -----------------------------------
# 6. GENERATE AI RESPONSE
# -----------------------------------

def generate_answer(question, client, embedding_model, collection):

    documents, metadatas = retrieve_context(
        question,
        embedding_model,
        collection
    )

    if not documents:
        return (
            "Please upload your study material first "
            "so I can answer questions using your notes.",
            []
        )

    context = "\n\n".join(documents)

    prompt = f"""
You are AI StudyMate, an intelligent university study assistant.

YOUR RESPONSIBILITIES:
1. Explain concepts in simple English.
2. Give clear and structured answers.
3. Use examples when helpful.
4. Use ONLY the supplied study material.
5. Never invent facts or unsupported information.
6. If the answer is not available in the supplied
   context, clearly say:
   "This information is not available in your uploaded notes."

STUDY MATERIAL:
{context}

STUDENT QUESTION:
{question}

Provide a helpful, easy-to-understand answer.
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    answer = response.text or "No response was generated."

    sources = list({
        metadata["filename"]
        for metadata in metadatas
    })

    return answer, sources


# -----------------------------------
# 7. SUMMARIZATION
# -----------------------------------

def summarize_document(client, embedding_model, collection):

    if collection.count() == 0:
        return "Please upload study material first."

    documents = collection.get(
        limit=min(20, collection.count())
    )

    context = "\n\n".join(documents["documents"])

    prompt = f"""
You are an academic study assistant.

Summarize the following study material.

Include:
1. Main topic
2. Important concepts
3. Key points
4. Simple explanations
5. Important terms for exams

Do not invent information.

STUDY MATERIAL:
{context}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text or "Summary could not be generated."


# -----------------------------------
# 8. MCQ GENERATOR
# -----------------------------------

def generate_mcqs(client, embedding_model, collection):

    if collection.count() == 0:
        return "Please upload study material first."

    documents = collection.get(
        limit=min(20, collection.count())
    )

    context = "\n\n".join(documents["documents"])

    prompt = f"""
You are an educational quiz generator.

Generate 5 multiple-choice questions
based ONLY on the following study material.

For each question:
- Provide four options (A, B, C, D).
- Identify the correct answer.
- Provide a short explanation.

Do not create questions about information
that is not present in the material.

STUDY MATERIAL:
{context}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text or "MCQs could not be generated."


# -----------------------------------
# 9. STREAMLIT USER INTERFACE
# -----------------------------------

try:

    client, embedding_model, collection = initialize_app()

except Exception as error:

    st.error(f"Initialization error: {error}")
    st.stop()


# -----------------------------------
# 10. PROFESSIONAL WELCOME DASHBOARD
# -----------------------------------

st.markdown(
"""
<style>
.main .block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

.hero-card {
    background: linear-gradient(120deg, #EFF6FF, #FFFFFF);
    border: 1px solid #DBEAFE;
    border-radius: 18px;
    padding: 35px;
    margin-bottom: 25px;
}

.hero-label {
    color: #2563EB;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 12px;
}

.hero-card h1 {
    color: #1E3A8A;
    font-size: 42px;
    font-weight: 750;
    margin: 0 0 12px 0;
}

.hero-card p {
    color: #475569;
    font-size: 17px;
    line-height: 1.7;
}

.hero-note {
    background: #DBEAFE;
    color: #1E40AF;
    padding: 12px 16px;
    border-radius: 10px;
    margin-top: 18px;
    font-size: 14px;
}
</style>

<div class="hero-card">
<div class="hero-label">
YOUR PERSONAL LEARNING COMPANION
</div>
<h1>🎓 AI StudyMate</h1>
<p>
Study smarter with your personal AI-powered
learning assistant. Upload your lecture notes,
understand difficult concepts, create summaries
and practice for your examinations.
</p>
<div class="hero-note">
✨ Upload your study materials and start learning!
</div>
</div>
""",
unsafe_allow_html=True
)

st.divider()


# -----------------------------------
# 11. PROFESSIONAL SIDEBAR
# -----------------------------------

with st.sidebar:

    st.markdown("## 📚 Study Materials")
    st.caption("Manage your learning resources")

    st.divider()

    st.markdown("### Upload Documents")

    uploaded_files = st.file_uploader(
        "Choose your study materials",
        type=["pdf", "txt"],
        accept_multiple_files=True,
        help="Upload PDF or TXT lecture notes."
    )

    # Show selected files

    if uploaded_files:

        st.markdown("**Selected Documents**")

        for file in uploaded_files:
            st.markdown(f"📄 {file.name}")

    # Process uploaded documents

    if st.button(
        "⚡ Process Study Materials",
        use_container_width=True,
        type="primary"
    ):

        if not uploaded_files:

            st.warning("Please upload a document first.")

        else:

            total_chunks = 0

            with st.spinner("Processing your study materials..."):

                try:

                    for file in uploaded_files:

                        chunks = add_document(
                            file,
                            embedding_model,
                            collection
                        )

                        total_chunks += chunks

                    st.success(
                        f"Successfully processed {len(uploaded_files)} "
                        f"document(s) and {total_chunks} chunks!"
                    )

                except Exception as error:

                    st.error(
                        f"Document processing failed: {error}"
                    )

    st.divider()

    # Knowledge statistics

    st.markdown("### 📊 Your Knowledge Base")

    total_chunks = collection.count()

    st.metric(
        label="Stored Knowledge Chunks",
        value=total_chunks
    )

    # Display processed document names

    stored_data = collection.get(
        include=["metadatas"]
    )

    stored_files = sorted({
        item["filename"]
        for item in (stored_data["metadatas"] or [])
        if item and item.get("filename")
    })

    st.markdown("### 📁 Processed Documents")

    if stored_files:

        for filename in stored_files:
            st.markdown(f"📄 {filename}")

    else:

        st.info("No documents processed yet.")

    st.divider()

    # AI model information

    st.markdown("### 🤖 AI Information")

    st.caption(f"Model: {MODEL_NAME}")

    st.caption(
        "Powered by Gemini, ChromaDB and Sentence Transformers"
    )


# -----------------------------------
# 12. MAIN APPLICATION TABS
# -----------------------------------

tab1, tab2, tab3 = st.tabs([
    "💬 Ask AI",
    "📝 Summarize",
    "📖 Practice MCQs"
])


# -----------------------------------
# TAB 1: QUESTION ANSWERING
# -----------------------------------

with tab1:

    st.header("Ask Questions About Your Notes")

    st.write(
        "Ask questions and get answers based on your uploaded study materials."
    )

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask anything about your uploaded study material..."
    )

    if question:

        st.session_state.chat_history.append(
            {"role": "user", "content": question}
        )

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("AI is thinking..."):

                try:

                    answer, sources = generate_answer(
                        question,
                        client,
                        embedding_model,
                        collection
                    )

                    st.markdown(answer)

                    if sources:

                        st.caption(
                            "Sources: " + ", ".join(sources)
                        )

                    st.session_state.chat_history.append(
                        {
                            "role": "assistant",
                            "content": answer
                        }
                    )

                except Exception as error:

                    st.error(f"AI response error: {error}")


# -----------------------------------
# TAB 2: SUMMARY
# -----------------------------------

with tab2:

    st.header("Generate Study Summary")

    st.write(
        "Create an easy-to-understand summary of your uploaded notes."
    )

    if st.button(
        "📝 Generate Summary",
        use_container_width=True,
        type="primary"
    ):

        with st.spinner("Creating your summary..."):

            try:

                summary = summarize_document(
                    client,
                    embedding_model,
                    collection
                )

                st.markdown(summary)

            except Exception as error:

                st.error(f"Summary error: {error}")


# -----------------------------------
# TAB 3: MCQ GENERATOR
# -----------------------------------

with tab3:

    st.header("Test Your Knowledge")

    st.write(
        "Generate five practice MCQs from your uploaded notes."
    )

    if st.button(
        "📖 Generate Practice MCQs",
        use_container_width=True,
        type="primary"
    ):

        with st.spinner("Generating questions..."):

            try:

                mcqs = generate_mcqs(
                    client,
                    embedding_model,
                    collection
                )

                st.markdown(mcqs)

            except Exception as error:

                st.error(f"MCQ generation error: {error}")


# -----------------------------------
# 13. FOOTER
# -----------------------------------

st.divider()

st.caption(
    "AI StudyMate | Built with Python, Gemini, "
    "ChromaDB, Sentence Transformers and Streamlit"
)
