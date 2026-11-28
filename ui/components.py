import streamlit as st
from typing import List, Dict, Any

def render_brand():
    """Renders the top branding card in the sidebar."""
    st.sidebar.markdown("""
    <div class="brand-card">
        <div class="brand-avatar">📚</div>
        <div>
            <div class="brand-info-title">TEXT INTERROGATOR</div>
            <div class="brand-info-sub">AI Document Intelligence 2.0</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_document_badges(documents: List[Dict[str, Any]]):
    """Renders badge pills for uploaded documents in the active conversation."""
    if not documents:
        return
    badges_html = "".join([
        f'<span class="doc-pill">📄 <strong>{doc["file_name"]}</strong> ({doc["page_count"]} pages • {round(doc["file_size"]/1024, 1)} KB)</span>'
        for doc in documents
    ])
    st.markdown(badges_html, unsafe_allow_html=True)

def render_citations(citations: List[Dict[str, Any]]):
    """Renders expandable verification cards showing exact citations."""
    if not citations:
        return
    with st.expander(f"📚 Grounded Citations ({len(citations)} source chunks verified)"):
        for c in citations:
            score_txt = f"Relevance: {c.get('score', 'N/A')}"
            st.markdown(f"""
            <div class="citation-container">
                <div class="citation-head">
                    <span>📌 {c.get('file_name', 'Document')} — Page {c.get('page', 'Unknown')}</span>
                    <span>{score_txt}</span>
                </div>
                <div class="citation-body">"{c.get('excerpt', '')}"</div>
            </div>
            """, unsafe_allow_html=True)
