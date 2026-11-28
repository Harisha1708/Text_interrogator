import os
import json
import streamlit as st
from core.config import AppConfig
from core.database import (
    create_conversation, list_conversations, get_conversation,
    rename_conversation, delete_conversation, add_message,
    get_messages, add_document, get_documents, is_document_already_indexed
)
from core.pdf_processor import PDFProcessor
from core.rag_engine import RAGEngine
from ui.styles import CUSTOM_CSS
from ui.components import render_brand, render_document_badges, render_citations

# Streamlit Page Config
st.set_page_config(
    page_title="Text Interrogator 2.0",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply UI CSS Styles
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Initialize RAG Engine singleton
def get_rag_engine():
    if "rag_engine_instance" not in st.session_state:
        st.session_state["rag_engine_instance"] = RAGEngine()
    return st.session_state["rag_engine_instance"]

rag_engine = get_rag_engine()

# Session State Initialization
if "active_conv_id" not in st.session_state:
    conversations = list_conversations()
    if conversations:
        st.session_state["active_conv_id"] = conversations[0]["id"]
    else:
        new_conv = create_conversation("First Document Interrogation")
        st.session_state["active_conv_id"] = new_conv["id"]

# --- SIDEBAR: Brand, New Chat, Conversation Management & Upload ---
render_brand()

if st.sidebar.button("➕ New Conversation", use_container_width=True, type="primary"):
    new_c = create_conversation("New Conversation")
    st.session_state["active_conv_id"] = new_c["id"]
    st.rerun()

st.sidebar.markdown("---")

# Conversations Selector with Search Filter
all_conversations = list_conversations()
conv_search = st.sidebar.text_input("🔍 Search Conversations", placeholder="Filter by title...", label_visibility="collapsed")
filtered_convs = [c for c in all_conversations if not conv_search or conv_search.lower() in c["title"].lower()]

# Dropdown Switcher for clean UX without button squeeze
conv_options = {c["id"]: c["title"] for c in filtered_convs}
curr_active = st.session_state["active_conv_id"]

if curr_active in conv_options:
    selected_idx = list(conv_options.keys()).index(curr_active)
else:
    selected_idx = 0 if conv_options else None

if conv_options:
    selected_conv_id = st.sidebar.selectbox(
        "Active Conversation:",
        options=list(conv_options.keys()),
        format_func=lambda cid: f"💬 {conv_options[cid]}",
        index=selected_idx
    )
    if selected_conv_id != st.session_state["active_conv_id"]:
        st.session_state["active_conv_id"] = selected_conv_id
        st.rerun()

# Conversation Management Panel (Rename & Delete)
active_id = st.session_state["active_conv_id"]
active_conv = get_conversation(active_id)
if not active_conv:
    new_c = create_conversation("New Conversation")
    st.session_state["active_conv_id"] = new_c["id"]
    active_conv = new_c
    active_id = new_c["id"]

with st.sidebar.expander("⚙️ Manage Active Conversation"):
    new_title = st.text_input("Rename Title:", value=active_conv["title"])
    col_m1, col_m2 = st.columns(2)
    with col_m1:
        if st.button("Save Title", use_container_width=True):
            if new_title.strip():
                rename_conversation(active_id, new_title.strip())
                st.rerun()
    with col_m2:
        if st.button("🗑️ Delete", use_container_width=True):
            delete_conversation(active_id)
            remaining = list_conversations()
            st.session_state["active_conv_id"] = remaining[0]["id"] if remaining else create_conversation()["id"]
            st.rerun()

# Document Upload Section in Sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("<p style='font-size: 11.5px; font-weight: 700; color: #94a3b8; text-transform: uppercase;'>📂 Upload Documents</p>", unsafe_allow_html=True)

uploaded_files = st.sidebar.file_uploader(
    "Upload PDF files",
    type=["pdf"],
    accept_multiple_files=True,
    key=f"uploader_{active_id}",
    help="Upload one or multiple PDF documents. Isolated strictly to this conversation."
)

if uploaded_files:
    unindexed = [f for f in uploaded_files if not is_document_already_indexed(active_id, PDFProcessor.calculate_hash(f.getvalue()))]
    if st.sidebar.button("⚡ Index Documents", type="primary", use_container_width=True) or len(unindexed) > 0:
        for up_file in uploaded_files:
            file_bytes = up_file.getvalue()
            file_hash = PDFProcessor.calculate_hash(file_bytes)
            if is_document_already_indexed(active_id, file_hash):
                continue
            with st.sidebar.status(f"Indexing '{up_file.name}'...", expanded=True) as status:
                try:
                    docs, meta = PDFProcessor.validate_and_extract(file_bytes, up_file.name)
                    nodes = PDFProcessor.chunk_documents(docs)
                    rag_engine.index_nodes(nodes, conversation_id=active_id)

                    storage_dir = "./storage/uploaded_pdfs"
                    os.makedirs(storage_dir, exist_ok=True)
                    save_path = os.path.join(storage_dir, f"{active_id}_{up_file.name}")
                    with open(save_path, "wb") as f:
                        f.write(file_bytes)

                    add_document(
                        conv_id=active_id,
                        file_name=up_file.name,
                        storage_path=save_path,
                        file_hash=file_hash,
                        file_size=len(file_bytes),
                        page_count=meta["page_count"]
                    )
                    status.update(label=f"✓ '{up_file.name}' indexed!", state="complete")
                except Exception as e:
                    status.update(label=f"❌ Error: {str(e)}", state="error")
                    st.sidebar.error(str(e))
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.caption("⚡ Text Interrogator 2.0 | Isolated Local Vault")

# --- MAIN CHAT STAGE ---

# Top Header Bar
col_h1, col_h2 = st.columns([0.72, 0.28])
with col_h1:
    st.markdown(f"<h3 style='margin: 0; padding-bottom: 2px; font-weight: 700; color: #f8fafc;'>💬 {active_conv['title']}</h3>", unsafe_allow_html=True)
with col_h2:
    backend_type = AppConfig.get_database_backend().upper()
    st.markdown(f"<div style='text-align: right;'><span class='status-pill'>● {backend_type} VAULT ONLINE</span></div>", unsafe_allow_html=True)

# Active Documents & Metadata Inspection Section
active_docs = get_documents(active_id)
if active_docs:
    st.markdown("**📁 Indexed Documents in this Context:**")
    render_document_badges(active_docs)
    
    # Feature 1: Document Inspector Modal / Expander
    with st.expander("🔍 Inspect Document Details & Extraction Stats"):
        for doc in active_docs:
            col_d1, col_d2, col_d3 = st.columns([0.5, 0.25, 0.25])
            with col_d1:
                st.markdown(f"**{doc['file_name']}**")
            with col_d2:
                st.caption(f"Pages: {doc['page_count']} | Size: {round(doc['file_size']/1024, 1)} KB")
            with col_d3:
                st.caption(f"Status: {doc['status'].upper()}")

# Render Conversation Messages
messages = get_messages(active_id)

# Toolbar Actions (Clear Chat & Export Conversation)
col_tb1, col_tb2 = st.columns([0.7, 0.3])
with col_tb2:
    if len(messages) > 0:
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            # Feature 2: Export Chat Transcript
            chat_export = json.dumps(messages, indent=2)
            st.download_button(
                "📥 Export",
                data=chat_export,
                file_name=f"{active_conv['title'].replace(' ', '_')}_transcript.json",
                mime="application/json",
                use_container_width=True
            )
        with col_btn2:
            # Feature 3: Clear Chat
            if st.button("🧹 Clear", key="clear_chat_btn", use_container_width=True):
                from core.database import get_connection
                conn = get_connection()
                conn.cursor().execute("DELETE FROM messages WHERE conversation_id = ?", (active_id,))
                conn.commit()
                conn.close()
                st.rerun()

preset_query = None
if not messages:
    st.markdown("""
    <div style='text-align: center; padding: 28px 20px; color: #94a3b8;'>
        <div style='font-size: 34px; margin-bottom: 8px;'>⚡</div>
        <h3 style='color: #f8fafc; margin-bottom: 4px;'>Ready to Interrogate</h3>
        <p style='font-size: 13px;'>Choose a quick starter question or type your prompt below:</p>
    </div>
    """, unsafe_allow_html=True)
    
    col_q1, col_q2, col_q3 = st.columns(3)
    with col_q1:
        if st.button("📋 Summarize Document", use_container_width=True):
            preset_query = "Summarize the key information in this document into clear bullet points."
    with col_q2:
        if st.button("🔍 Key Skills & Strengths", use_container_width=True):
            preset_query = "What are the primary technical skills, tools, and domain strengths highlighted?"
    with col_q3:
        if st.button("💡 Overview of Experience", use_container_width=True):
            preset_query = "Provide a concise chronological overview of the work experience."
else:
    for msg in messages:
        if msg["role"] == "user":
            with st.chat_message("user"):
                st.write(msg["content"])
        else:
            with st.chat_message("assistant"):
                st.write(msg["content"])
                if msg.get("citations"):
                    render_citations(msg["citations"])

# Chat Input at bottom
prompt = st.chat_input("Ask a question about your uploaded documents...") or preset_query
if prompt:
    with st.chat_message("user"):
        st.write(prompt)
    add_message(active_id, "user", prompt)

    if len(messages) == 0 or active_conv["title"] == "New Conversation":
        new_title = prompt[:35] + ("..." if len(prompt) > 35 else "")
        rename_conversation(active_id, new_title)

    with st.chat_message("assistant"):
        with st.spinner("Searching document index and synthesizing answer..."):
            docs_in_conv = get_documents(active_id)
            if not docs_in_conv:
                answer = "I couldn't find sufficient information to answer this question in your uploaded documents. Please upload one or more PDF files to this conversation first."
                citations = []
                st.warning(answer)
            else:
                import time
                start_t = time.time()
                rag_result = rag_engine.query_conversation(prompt, conversation_id=active_id)
                elapsed = round(time.time() - start_t, 2)
                answer = rag_result["answer"]
                citations = rag_result["citations"]
                st.caption(f"⚡ *Response generated in {elapsed}s via local engine*")
                st.write(answer)
                if citations:
                    render_citations(citations)

    add_message(active_id, "assistant", answer, citations=citations)
    st.rerun()
