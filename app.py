import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
import fitz
import os
from docx import Document

# ---------- LOAD ENV VARIABLES ----------

load_dotenv()

# ---------- OPENROUTER CLIENT ----------

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

# ---------- PAGE CONFIG ----------

st.set_page_config(
    page_title="Enterprise Multi-Modal RAG",
    layout="wide"
)

# ---------- CUSTOM CSS ----------

st.markdown("""
<style>

.main {
    background-color: #0E1117;
    color: white;
}

.stApp {
    background: linear-gradient(to right, #141E30, #243B55);
}

/* ---------- GLOBAL TEXT ---------- */

html, body, [class*="css"] {
    color: white !important;
}

/* ---------- TITLE ---------- */

.title {
    font-size: 50px;
    font-weight: bold;
    color: #00FFD1;
    text-align: center;
    margin-bottom: 10px;
}

.subtitle {
    text-align: center;
    color: white;
    font-size: 24px;
    font-weight: bold;
    margin-bottom: 35px;
}

/* ---------- BUTTON ---------- */

.stButton>button {
    background: linear-gradient(90deg, #00FFD1, #00BFFF);
    color: black;
    font-size: 18px;
    border-radius: 14px;
    padding: 12px 25px;
    border: none;
    font-weight: bold;
    width: 100%;
}

.stButton>button:hover {
    background: linear-gradient(90deg, #00BFFF, #00FFD1);
    color: white;
}

/* ---------- BOXES ---------- */

.answer-box {
    background-color: #1E293B;
    padding: 25px;
    border-radius: 18px;
    border-left: 6px solid #00FFD1;
    margin-top: 25px;
    color: white;
    font-size: 18px;
}

.citation-box {
    background-color: #111827;
    padding: 15px;
    border-radius: 12px;
    margin-top: 15px;
    color: white;
    font-size: 16px;
}

.upload-box {
    background-color: rgba(31,41,55,0.85);
    padding: 25px;
    border-radius: 18px;
    margin-bottom: 25px;
}

/* ---------- FILE UPLOADER ---------- */

div[data-testid="stFileUploader"] {
    color: white !important;
}

div[data-testid="stFileUploaderFile"] {
    background-color: #1E293B !important;
    border-radius: 10px;
    padding: 10px;
}

div[data-testid="stFileUploaderFileName"] {
    color: white !important;
    font-weight: bold;
}

/* ---------- LABELS ---------- */

label {
    color: white !important;
    font-weight: bold !important;
    font-size: 18px !important;
}

</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------

st.markdown(
    '<div class="title">📚 Enterprise Multi-Modal RAG System</div>',
    unsafe_allow_html=True
)

st.markdown(
    '''
    <div class="subtitle">
    🤖 AI-Powered Semantic Search & Intelligent Document Q&A
    </div>
    ''',
    unsafe_allow_html=True
)

# ---------- SIDEBAR ----------

st.sidebar.title("📊 System Dashboard")

st.sidebar.metric("AI Model", "GPT-4o-mini")
st.sidebar.metric("Documents Supported", "PDF / DOCX")
st.sidebar.metric("Processing", "Semantic AI Retrieval")

st.sidebar.markdown("---")

st.sidebar.write("### 🚀 Features")
st.sidebar.write("✅ Multi File Upload")
st.sidebar.write("✅ Persistent File Storage")
st.sidebar.write("✅ Smart Retrieval")
st.sidebar.write("✅ AI Document Q&A")
st.sidebar.write("✅ Semantic Search")
st.sidebar.write("✅ OpenRouter Integration")

# ---------- SESSION STATE ----------

if "stored_files" not in st.session_state:
    st.session_state.stored_files = []

# ---------- FILE UPLOAD ----------

st.markdown('<div class="upload-box">', unsafe_allow_html=True)

new_files = st.file_uploader(
    "Upload PDF / DOCX Files",
    type=["pdf", "docx","png","jpg"],
    accept_multiple_files=True
)

query = st.text_input("Ask a question")

st.markdown('</div>', unsafe_allow_html=True)

# ---------- STORE FILES ----------

if new_files:

    existing_names = [
        file.name
        for file in st.session_state.stored_files
    ]

    for file in new_files:

        if file.name not in existing_names:
            st.session_state.stored_files.append(file)

# ---------- SHOW FILES ----------

st.success(
    f"📂 Total Files Uploaded: "
    f"{len(st.session_state.stored_files)}"
)

for file in st.session_state.stored_files:

    st.markdown(
        f"""
        <div style="
            background-color:#1E293B;
            color:white;
            padding:10px;
            border-radius:10px;
            margin-top:8px;
            font-weight:bold;
        ">
        ✅ {file.name}
        </div>
        """,
        unsafe_allow_html=True
    )

# ---------- CLEAR BUTTON ----------

if st.button("🗑 Clear All Files"):

    st.session_state.stored_files = []

    st.rerun()

# ---------- SUBMIT BUTTON ----------

if st.button("🚀 Submit Query"):

    if st.session_state.stored_files and query:

        documents = []

        # ---------- PROCESS FILES ----------

        for uploaded_file in st.session_state.stored_files:

            text = ""

            try:

                # ---------- PDF ----------

                if uploaded_file.type == "application/pdf":

                    uploaded_file.seek(0)

                    pdf_bytes = uploaded_file.read()

                    doc = fitz.open(
                        stream=pdf_bytes,
                        filetype="pdf"
                    )

                    for page in doc:

                        page_text = page.get_text()

                        if page_text:
                            text += page_text

                # ---------- DOCX ----------

                elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":

                    document = Document(uploaded_file)

                    for para in document.paragraphs:
                        text += para.text + "\n"

                # ---------- SKIP EMPTY ----------

                if not text.strip():
                    continue

                # ---------- STORE DOCUMENT ----------

                documents.append({
                    "name": uploaded_file.name,
                    "content": text
                })

            except Exception as e:

                st.error(
                    f"Error processing "
                    f"{uploaded_file.name}: {str(e)}"
                )

        # ---------- CHECK DOCUMENTS ----------

        if not documents:

            st.warning("No readable documents found.")
            st.stop()

        # ---------- SMART RETRIEVAL ----------

        query_words = [
            word.lower()
            for word in query.split()
            if len(word) > 2
        ]

        relevant_docs = []

        for doc in documents:

            content_lower = doc["content"].lower()

            score = 0

            for word in query_words:

                if word in content_lower:
                    score += 1

            if score >= 1:

                relevant_docs.append({
                    "name": doc["name"],
                    "content": doc["content"],
                    "score": score
                })

        # ---------- SORT ----------

        relevant_docs = sorted(
            relevant_docs,
            key=lambda x: x["score"],
            reverse=True
        )

        # ---------- FINAL CONTEXT ----------

        final_context = ""

        for doc in relevant_docs[:10]:

            final_context += (
                f"\n\n===== FILE: {doc['name']} =====\n\n"
            )

            final_context += doc["content"][:15000]

        # ---------- FALLBACK ----------

        if not final_context:

            for doc in documents[:3]:

                final_context += (
                    f"\n\n===== FILE: {doc['name']} =====\n\n"
                )

                final_context += doc["content"][:10000]

        # ---------- PREVIEW ----------

        st.markdown(
            f"""
            <div style="
                background-color:#1E293B;
                color:white;
                padding:20px;
                border-radius:15px;
                margin-top:20px;
                font-size:16px;
                max-height:300px;
                overflow:auto;
            ">
            <h3>📄 Retrieved Relevant Context</h3>
            <p>{final_context[:5000]}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # ---------- AI PROCESSING ----------

        with st.spinner(
            "🤖 AI is analyzing documents..."
        ):

            try:

                response = client.chat.completions.create(

                    model="openai/gpt-4o-mini",

                    messages=[

                        {
                            "role": "system",
                            "content": """
                            You are an enterprise AI assistant.

                            STRICT RULES:
                            - Answer ONLY using provided documents
                            - Mention source file names
                            - If answer exists, provide it clearly
                            - Avoid saying information not found unless truly missing
                            """
                        },

                        {
                            "role": "user",
                            "content": f"""
                            DOCUMENTS:
                            {final_context}

                            QUESTION:
                            {query}

                            Give a detailed answer from the documents.
                            Mention source file names.
                            """
                        }
                    ],

                    temperature=0.2

                )

                answer = (
                    response
                    .choices[0]
                    .message
                    .content
                )

            except Exception as e:

                st.error(f"AI Error: {str(e)}")
                st.stop()

        # ---------- SUCCESS ----------

        st.success(
            f"✅ Successfully Processed "
            f"{len(st.session_state.stored_files)} Files"
        )

        # ---------- ANSWER ----------

        st.markdown(
            f"""
            <div class="answer-box">
            <h2>🤖 Generated Answer</h2>
            <p>{answer}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # ---------- SOURCE FILES ----------

        file_names = ", ".join(
            [
                file.name
                for file in st.session_state.stored_files
            ]
        )

        st.markdown(
            f"""
            <div class="citation-box">
            📄 Source Documents: {file_names}
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.warning(
            "⚠️ Please upload files and enter a query."
        )