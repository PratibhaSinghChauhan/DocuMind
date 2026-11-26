import html
import os
import tempfile
import uuid
from datetime import datetime
import streamlit as st
from history_db import (
    load_all_conversations_db,
    save_conversation_db,
    delete_conversation_db,
    clear_history_db,
)

from vector_store import create_vector_store, search_pdf
from llm import generate_answer
from styles import apply_custom_css

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & THEME
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="DocuMind | AI PDF Knowledge Assistant",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="auto",
)

apply_custom_css()

LOGO = """<svg xmlns="http://www.w3.org/2000/svg" width="150" height="32" viewBox="0 0 150 32">
<rect x="2" y="3" width="22" height="26" rx="4" fill="#4F46E5"/>
<path d="M7 11h12M7 16h12M7 21h8" stroke="#fff" stroke-width="2" stroke-linecap="round"/>
<text x="32" y="23" font-family="Arial, sans-serif" font-size="20" font-weight="700" fill="#14133B">Docu<tspan fill="#4F46E5">Mind</tspan></text>
</svg>"""
st.logo(LOGO, size="large")


# -----------------------------------------------------------------------------
# 2. SESSION STATE INITIALIZATION & URL SYNC
# -----------------------------------------------------------------------------
# -----------------------------------------------------------------------------
# 2. SESSION STATE INITIALIZATION
# -----------------------------------------------------------------------------
def init_session_state():
    """Initialize all required session state variables safely."""
    defaults = {
        "index": None,
        "chunks": None,
        "file_bytes": None,
        "file_name": None,
        "total_pages": 0,
        "active_conv_id": None,
        "confirm_clear_history": False,
        "uploader_version": 0,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    if "conversations" not in st.session_state:
        st.session_state.conversations = load_all_conversations_db()


init_session_state()


def navigate_to(page_name: str):
    """Switch to another page."""
    st.session_state.confirm_clear_history = False
    st.switch_page(PAGES[page_name])


# -----------------------------------------------------------------------------
# 3. HELPER FUNCTIONS (DOCUMENT & CONVERSATION MANAGEMENT)
# -----------------------------------------------------------------------------
def get_cached_doc_store() -> dict:
    """Per-session copy of the loaded document details."""
    return st.session_state.setdefault("doc_store", {})


def get_active_conversation() -> dict:
    """Return the open conversation, creating one if needed."""
    if st.session_state.active_conv_id not in st.session_state.conversations:
        start_new_conversation()
    return st.session_state.conversations[st.session_state.active_conv_id]


def append_message_to_history(question: str, answer: str, pages: list):
    """Add a Q&A turn to the open conversation and save it."""
    conv = get_active_conversation()
    now = datetime.now().strftime("%b %d, %Y • %I:%M %p")
    if not conv["messages"]:
        conv["title"] = question[:50] + ("..." if len(question) > 50 else "")
    conv["messages"].append(
        {"question": question, "answer": answer, "pages": pages, "timestamp": now}
    )
    conv["updated_at"] = now
    save_conversation_db(conv)


def process_uploaded_pdf(uploaded_file) -> bool:
    """
    Process an uploaded PDF into FAISS vector store if it isn't already loaded.
    Returns True if a valid index is ready, False on failure.
    """
    if uploaded_file is None:
        return False

    file_bytes = uploaded_file.getvalue()

    # Prevent unnecessary reprocessing of the exact same PDF
    if st.session_state.file_bytes == file_bytes and st.session_state.index is not None:
        return True

    pdf_path = None
    try:
        with st.spinner(f"Reading and indexing '{uploaded_file.name}'..."):
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
                temp_file.write(file_bytes)
                pdf_path = temp_file.name

            # Existing backend RAG pipeline call
            index, chunks = create_vector_store(pdf_path)

            if not chunks:
                st.error(
                    "No readable text was found in this PDF. It may be a scanned image without OCR text."
                )
                return False

            # Calculate total pages from preserved chunk metadata
            total_pages = max(chunk["page"] for chunk in chunks)

            # Save document state to session and persistent cache
            cached_doc = get_cached_doc_store()
            st.session_state.index = cached_doc["index"] = index
            st.session_state.chunks = cached_doc["chunks"] = chunks
            st.session_state.file_bytes = cached_doc["file_bytes"] = file_bytes
            st.session_state.file_name = cached_doc["file_name"] = uploaded_file.name
            st.session_state.total_pages = cached_doc["total_pages"] = total_pages

            # Start a fresh conversation thread for the new document
            start_new_conversation(pdf_name=uploaded_file.name)
            return True

    except Exception as e:
        st.error(f"Failed to process PDF: {str(e)}")
        return False

    finally:
        if pdf_path and os.path.exists(pdf_path):
            os.remove(pdf_path)


def remove_current_pdf():
    """Clear the currently loaded PDF and vector index."""
    cached_doc = get_cached_doc_store()
    for key in ["index", "chunks", "file_bytes", "file_name"]:
        st.session_state[key] = None
        cached_doc[key] = None
    st.session_state.total_pages = 0
    cached_doc["total_pages"] = 0
    st.session_state.active_conv_id = None
    cached_doc["active_conv_id"] = None
    # Reset the upload boxes so the removed file is not processed again
    st.session_state.uploader_version += 1


def start_new_conversation(pdf_name: str = None):
    """Create a new empty conversation session."""
    conv_id = str(uuid.uuid4())[:8]
    doc_label = pdf_name or st.session_state.file_name or "General Session"
    st.session_state.conversations[conv_id] = {
        "id": conv_id,
        "title": "New Conversation",
        "pdf_name": doc_label,
        "updated_at": datetime.now().strftime("%b %d, %Y • %I:%M %p"),
        "messages": [],
    }
    st.session_state.active_conv_id = conv_id
    get_cached_doc_store()["active_conv_id"] = conv_id
    save_conversation_db(st.session_state.conversations[conv_id])


# -----------------------------------------------------------------------------
# 5. PAGE VIEWS
# -----------------------------------------------------------------------------
HERO_ART = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 300">
<ellipse cx="250" cy="270" rx="200" ry="20" fill="#DCDFFA"/>
<rect x="60" y="40" width="170" height="220" rx="14" fill="#FFFFFF" stroke="#C7CBF5" stroke-width="2"/>
<rect x="45" y="70" width="80" height="40" rx="8" fill="#4F46E5"/>
<text x="85" y="97" text-anchor="middle" font-family="Arial, sans-serif" font-size="21" font-weight="700" fill="#FFFFFF">PDF</text>
<path d="M85 135h120M85 158h100M85 181h120M85 204h80M85 227h95" stroke="#C7CBF5" stroke-width="8" stroke-linecap="round"/>
<circle cx="218" cy="180" r="34" fill="#EEF0FF" fill-opacity="0.85" stroke="#4F46E5" stroke-width="8"/>
<path d="M194 205l-32 34" stroke="#14133B" stroke-width="12" stroke-linecap="round"/>
<path d="M355 70V48" stroke="#4F46E5" stroke-width="5"/>
<circle cx="355" cy="42" r="10" fill="#4F46E5"/>
<rect x="290" y="70" width="130" height="100" rx="42" fill="#FFFFFF" stroke="#C7CBF5" stroke-width="3"/>
<rect x="307" y="90" width="96" height="60" rx="26" fill="#14133B"/>
<path d="M325 118q9 -12 18 0M367 118q9 -12 18 0" fill="none" stroke="#8FA2FF" stroke-width="5" stroke-linecap="round"/>
<rect x="312" y="177" width="86" height="85" rx="32" fill="#FFFFFF" stroke="#C7CBF5" stroke-width="3"/>
<path d="M285 200l70 18 70 -18v55l-70 18 -70 -18z" fill="#4F46E5"/>
<path d="M355 218v55" stroke="#EEF0FF" stroke-width="3"/>
<path d="M265 55v20M255 65h20M440 190v16M432 198h16M30 195v16M22 203h16" stroke="#4F46E5" stroke-width="4" stroke-linecap="round"/>
</svg>"""


def render_hero():
    with st.container(key="hero"):
        text_col, art_col = st.columns([1.15, 1], gap="large")
        with text_col:
            st.markdown(
                '<div class="hero-title">Docu<span>Mind</span></div>'
                '<div class="hero-heading">Your AI-Powered PDF<br>Question Answering System</div>'
                '<div class="hero-subtitle">Upload any PDF, ask questions in natural language, '
                "and get instant answers with sources.</div>",
                unsafe_allow_html=True,
            )
            start_col, learn_col = st.columns(2)
            with start_col:
                if st.button("Start Chatting", type="primary", icon=":material/upload:", width="stretch"):
                    navigate_to("Chat with PDF")
            with learn_col:
                if st.button("Learn More", width="stretch"):
                    navigate_to("How It Works")
        with art_col:
            st.image(HERO_ART, width="stretch")


def render_home_page():
    render_hero()

    col_upload, col_status = st.columns([1.4, 1], gap="large")

    with col_upload:
        st.markdown(
            """
            <div class="saas-card">
                <h3>📤 Upload a PDF Document</h3>
                <p>Select a text-based PDF file (<code>.pdf</code>) to build a searchable vector index.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=["pdf"],
            key=f"home_uploader_{st.session_state.uploader_version}",
            help="Supported format: Standard text-based PDF (.pdf)",
        )

        if uploaded_file is not None:
            if process_uploaded_pdf(uploaded_file):
                st.success(f"✅ '{uploaded_file.name}' is indexed and ready for questions!")

        if st.session_state.index is not None:
            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                if st.button("💬 Start Chatting Now", width="stretch"):
                    navigate_to("Chat with PDF")
            with btn_col2:
                if st.button("🗑️ Remove Document", width="stretch"):
                    remove_current_pdf()
                    st.rerun()

    with col_status:
        st.markdown(
            """
            <div class="saas-card">
                <h3>📂 Current Workspace</h3>
                <p>View your active document metrics or jump back into your session.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.session_state.file_name:
            st.markdown(
                f"""
                <div class="saas-card" style="border-left: 5px solid #4F46E5;">
                    <h4>📄 {html.escape(st.session_state.file_name)}</h4>
                    <p><strong>Pages Extracted:</strong> {st.session_state.total_pages}</p>
                    <p><strong>Indexed Chunks:</strong> {len(st.session_state.chunks)}</p>
                    <p><strong>Status:</strong> Ready for Q&A</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div class="saas-card">
                    <h4>No Document Uploaded</h4>
                    <p>Upload a PDF on the left to extract text, generate embeddings, and start asking questions.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # Quick Feature Highlights
        st.markdown(
            """
            <div class="saas-card">
                <h4>⚡ Why DocuMind?</h4>
                <p>• <strong>Zero Hallucination Focus:</strong> Answers rely strictly on your PDF.<br>
                • <strong>Page-Level Citations:</strong> Every answer lists exact source pages.<br>
                • <strong>Fast Local Search:</strong> Powered by MiniLM embeddings & FAISS.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_chat_page():
    st.markdown("## 💬 Chat with Your PDF")

    # Top Document Control Bar
    with st.expander(
        f"📄 Document Manager — Active: {st.session_state.file_name or 'None'}",
        expanded=(st.session_state.index is None),
    ):
        up_col, info_col = st.columns([1.3, 1])
        with up_col:
            uploaded_file = st.file_uploader(
                "Upload or replace PDF",
                type=["pdf"],
                key=f"chat_uploader_{st.session_state.uploader_version}",
            )
            if uploaded_file is not None:
                process_uploaded_pdf(uploaded_file)

        with info_col:
            if st.session_state.index is not None:
                m1, m2 = st.columns(2)
                with m1:
                    st.markdown(
                        f'<div class="stat-box"><div class="stat-label">Pages</div>'
                        f'<div class="stat-value">{st.session_state.total_pages}</div></div>',
                        unsafe_allow_html=True,
                    )
                with m2:
                    st.markdown(
                        f'<div class="stat-box"><div class="stat-label">Chunks</div>'
                        f'<div class="stat-value">{len(st.session_state.chunks)}</div></div>',
                        unsafe_allow_html=True,
                    )
                st.write("")
                act1, act2 = st.columns(2)
                with act1:
                    if st.button("➕ New Chat", width="stretch"):
                        start_new_conversation()
                        st.rerun()
                with act2:
                    if st.button("🗑️ Remove PDF", width="stretch"):
                        remove_current_pdf()
                        st.rerun()
            else:
                st.warning("Upload a PDF file to enable semantic search and Q&A.")

    st.divider()

    # Check if a document is loaded
    if st.session_state.index is None:
        st.markdown(
            """
            <div class="saas-card" style="text-align:center; padding:40px;">
                <h3>📭 No PDF Loaded</h3>
                <p>Please upload a PDF document above (or on the Home page) before asking questions.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # Display Active Conversation Messages
    conv = get_active_conversation()

    if not conv["messages"]:
        st.markdown(
            f"""
            <div class="saas-card" style="text-align:center; padding:36px;">
                <h3>👋 Ready to analyze <em>{st.session_state.file_name}</em></h3>
                <p>Ask a specific question below—for example, summarize a section, extract key definitions, or verify facts from the document.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        for i, turn in enumerate(conv["messages"]):
            # User Message (Aligned Right)
            st.markdown(
                f"""
                <div class="chat-row-user">
                    <div class="chat-bubble-user">{html.escape(turn["question"])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # AI Response (Aligned Left) + Source Citations Below
            pills_html = "".join(
                [f'<span class="citation-pill">Page {p}</span>' for p in turn["pages"]]
            )
            citation_section = (
                f'<div class="citation-bar"><span class="citation-label">📌 Sources:</span>{pills_html}</div>'
                if turn["pages"]
                else ""
            )

            with st.container(key=f"ai_{i}"):
                st.markdown(turn["answer"])
                if citation_section:
                    st.markdown(citation_section, unsafe_allow_html=True)

    # Question Input Form (Supports Enter key & Ask Button)
    with st.form(key="chat_question_form", clear_on_submit=True):
        q_col, btn_col = st.columns([4.5, 1])
        with q_col:
            user_question = st.text_input(
                "Ask a question",
                placeholder="Ask anything about your uploaded PDF...",
                label_visibility="collapsed",
            )
        with btn_col:
            submitted = st.form_submit_button("Ask ✨", width="stretch")

    if submitted:
        cleaned_query = user_question.strip()
        if not cleaned_query:
            st.warning("Please enter a valid question before clicking Ask.")
        else:
            with st.spinner("Searching document chunks and generating answer..."):
                try:
                    # Step 5: Retrieve relevant chunks via existing backend
                    results = search_pdf(
                        cleaned_query,
                        st.session_state.index,
                        st.session_state.chunks,
                    )
                    # Step 6: Generate answer via Groq
                    answer, source_pages = generate_answer(cleaned_query, results)

                    # Save to conversation history & re-render
                    append_message_to_history(cleaned_query, answer, source_pages)
                    st.rerun()

                except Exception as e:
                    st.error(f"Error communicating with Groq API: {str(e)}")


def render_history_page():
    st.markdown("## 🕒 Conversation History")
    st.markdown(
        "<p>Review, reopen, or manage your previous PDF question-answering sessions.</p>",
        unsafe_allow_html=True,
    )

    # Top Action Controls
    top_col1, top_col2, _ = st.columns([1.2, 1.4, 2.4])
    with top_col1:
        if st.button("➕ Start New Chat", width="stretch"):
            start_new_conversation()
            navigate_to("Chat with PDF")

    with top_col2:
        if st.session_state.conversations:
            if st.button("🧹 Clear All History", width="stretch"):
                st.session_state.confirm_clear_history = True

    # Confirmation Box for Clearing All History
    if st.session_state.confirm_clear_history:
        st.warning("Are you sure you want to permanently delete all saved conversations?")
        c1, c2, _ = st.columns([1, 1, 3])
        with c1:
            if st.button("Yes, Delete All", width="stretch"):
                st.session_state.conversations = {}
                st.session_state.active_conv_id = None
                st.session_state.confirm_clear_history = False
                clear_history_db()
                st.rerun()
        with c2:
            if st.button("Cancel", width="stretch"):
                st.session_state.confirm_clear_history = False
                st.rerun()

    st.divider()

    # Filter out completely empty conversations unless it's the only one
    saved_convs = [
        c for c in st.session_state.conversations.values() if len(c["messages"]) > 0
    ]

    if not saved_convs:
        st.markdown(
            """
            <div class="saas-card" style="text-align:center; padding:40px;">
                <h3>No Saved Conversations Yet</h3>
                <p>Once you ask questions on the <strong>Chat with PDF</strong> page, your Q&A sessions will appear here automatically.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # Display in chronological order (most recent first; reverse list for oldest-first)
    for conv in reversed(saved_convs):
        cid = conv["id"]
        msg_count = len(conv["messages"])

        st.markdown(
            f"""
            <div class="saas-card">
                <h4>💬 {conv["title"]}</h4>
                <p>
                    <strong>📄 Document:</strong> {conv["pdf_name"]} &nbsp;|&nbsp;
                    <strong>🗓️ Date:</strong> {conv["updated_at"]} &nbsp;|&nbsp;
                    <strong>Questions:</strong> {msg_count}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Preview Q&A turns inside an expander
        with st.expander("Preview Questions & Answers"):
            for idx, m in enumerate(conv["messages"], start=1):
                pages_str = ", ".join([f"Page {p}" for p in m["pages"]]) if m["pages"] else "None"
                st.markdown(f"**Q{idx}:** {m['question']}")
                st.markdown(f"**A{idx}:** {m['answer']}")
                st.caption(f"Sources: {pages_str} • {m['timestamp']}")
                st.divider()

        btn1, btn2, _ = st.columns([1.2, 1.2, 3.6])
        with btn1:
            if st.button("📂 Reopen Chat", key=f"open_{cid}", width="stretch"):
                st.session_state.active_conv_id = cid
                navigate_to("Chat with PDF")
        with btn2:
            if st.button("🗑️ Delete", key=f"del_{cid}", width="stretch"):
                del st.session_state.conversations[cid]
                delete_conversation_db(cid)

                if st.session_state.active_conv_id == cid:
                    st.session_state.active_conv_id = None

                st.rerun()


def render_about_page():
    st.markdown("## ℹ️ About DocuMind")

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown(
            """
            <div class="saas-card">
                <h3>🎯 What is DocuMind?</h3>
                <p>
                    DocuMind is an AI-powered document intelligence assistant that turns static PDF files 
                    into interactive knowledge bases. Instead of manually scrolling through dozens of pages, 
                    you can ask natural-language questions and receive concise, verified answers.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="saas-card">
                <h3>💡 Why Was It Built & What Problem Does It Solve?</h3>
                <p>
                    Standard LLMs do not have access to your private files and often hallucinate facts when 
                    asked about specific documents. DocuMind solves this by anchoring every response directly 
                    to extracted passages from your uploaded PDF—complete with page citations.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="saas-card">
                <h3>🧠 What is Retrieval-Augmented Generation (RAG)?</h3>
                <p>
                    RAG combines information retrieval with generative AI. Rather than relying solely on 
                    pre-trained memory, the system first searches your document for the most semantically 
                    relevant paragraphs and passes only that verified context to the LLM to synthesize an answer.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="saas-card">
                <h3>🛠️ Core Technology Stack</h3>
                <p>
                    • <strong>Frontend:</strong> Python & Streamlit<br>
                    • <strong>PDF Parsing:</strong> PyPDF (page-aware text extraction)<br>
                    • <strong>Embeddings:</strong> Sentence Transformers (<code>all-MiniLM-L6-v2</code>)<br>
                    • <strong>Vector Database:</strong> FAISS (Facebook AI Similarity Search)<br>
                    • <strong>LLM Inference:</strong> Groq API (<code>openai/gpt-oss-20b</code>)
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_how_it_works_page():
    st.markdown("## ⚙️ How DocuMind Works")
    st.markdown(
        "<p>Follow the 7-stage Retrieval-Augmented Generation (RAG) pipeline from PDF upload to final answer.</p>",
        unsafe_allow_html=True,
    )

    # Visual Flow Banner
    st.markdown(
        """
        <div class="saas-card" style="text-align:center; background-color:#EEF0FF; border-color:#C7CBF5; line-height:1.9;">
            <strong style="font-size:15px; color:#14133B;">
                📄 PDF Upload → 📝 Text Extraction → 🧩 Chunking → 
                🔢 Embeddings → 🔍 FAISS Search → ⚡ Groq LLM → ✅ Cited Answer
            </strong>
        </div>
        """,
        unsafe_allow_html=True,
    )

    steps = [
        (
            "Stage 1 • PDF Upload",
            "You upload a PDF document through the interface. DocuMind stores it temporarily in memory so your files stay private.",
        ),
        (
            "Stage 2 • Page-Aware Text Extraction (PyPDF)",
            "PyPDF reads the document page by page, extracting raw text while tagging every section with its exact page number.",
        ),
        (
            "Stage 3 • Overlapping Text Chunking",
            "Long pages are split into smaller 500-character chunks with a 50-character overlap so sentences aren't cut off mid-thought.",
        ),
        (
            "Stage 4 • Vector Embeddings (Sentence Transformers)",
            "Each text chunk is converted into a dense numerical vector using the all-MiniLM-L6-v2 model to capture its semantic meaning.",
        ),
        (
            "Stage 5 • FAISS Vector Search",
            "When you ask a question, your query is embedded into the same vector space, and FAISS retrieves the closest matching chunks.",
        ),
        (
            "Stage 6 • Grounded Prompting (Groq API)",
            "The retrieved passages and your question are sent to Groq (openai/gpt-oss-20b) with strict instructions to answer only from the text.",
        ),
        (
            "Stage 7 • AI Answer & Page Citations",
            "DocuMind renders a clear, readable response alongside exact page badges so you can verify the source in seconds.",
        ),
    ]

    for title, desc in steps:
        st.markdown(
            f"""
            <div class="pipeline-step">
                <div class="pipeline-number">{title}</div>
                <p style="margin-top:6px;">{desc}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


# -----------------------------------------------------------------------------
# 6. NAVIGATION
# Top navbar on wide screens; Streamlit moves it into the sidebar on small ones.
# -----------------------------------------------------------------------------
PAGES = {
    "Home": st.Page(render_home_page, title="Home", icon=":material/home:", default=True),
    "Chat with PDF": st.Page(render_chat_page, title="Chat with PDF", icon=":material/chat:", url_path="chat"),
    "History": st.Page(render_history_page, title="History", icon=":material/schedule:", url_path="history"),
    "About": st.Page(render_about_page, title="About", icon=":material/info:", url_path="about"),
    "How It Works": st.Page(render_how_it_works_page, title="How It Works", icon=":material/help:", url_path="how-it-works"),
}

st.navigation(list(PAGES.values()), position="top").run()
