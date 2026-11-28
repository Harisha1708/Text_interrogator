"""Modern, polished CSS for Text Interrogator 2.0 with ChatGPT-like dark styling."""

CUSTOM_CSS = """
<style>
/* Main Background and Typography */
.stApp {
    background-color: #0b0f19;
    color: #f1f5f9;
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
    background-color: #0d1322 !important;
    border-right: 1px solid #1e293b !important;
}

/* Brand Card */
.brand-card {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.9) 100%);
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 14px;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 12px;
}
.brand-avatar {
    width: 42px;
    height: 42px;
    border-radius: 10px;
    background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
}
.brand-info-title {
    font-size: 15px;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.2;
}
.brand-info-sub {
    font-size: 11px;
    color: #94a3b8;
    letter-spacing: 0.5px;
}

/* Active Conversation Card */
.active-conv-card {
    background: linear-gradient(135deg, rgba(37, 99, 235, 0.15) 0%, rgba(15, 23, 42, 0.6) 100%);
    border: 1px solid #3b82f6;
    border-radius: 10px;
    padding: 10px 14px;
    margin-bottom: 8px;
    font-size: 13.5px;
    font-weight: 600;
    color: #ffffff;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

/* Document Chip Pill */
.doc-pill {
    background: rgba(59, 130, 246, 0.12);
    border: 1px solid rgba(59, 130, 246, 0.35);
    color: #93c5fd;
    padding: 5px 12px;
    border-radius: 16px;
    font-size: 12px;
    font-weight: 500;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    margin-right: 8px;
    margin-bottom: 8px;
}

/* Status Pill */
.status-pill {
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.3);
    color: #34d399;
    padding: 4px 10px;
    border-radius: 12px;
    font-size: 11px;
    font-weight: 600;
}

/* Chat Message Card */
div[data-testid="stChatMessage"] {
    background-color: #111827 !important;
    border: 1px solid #1f2937 !important;
    border-radius: 12px !important;
    padding: 16px 20px !important;
    margin-bottom: 14px !important;
}

/* Citations Container */
.citation-container {
    background-color: #0b0f19;
    border: 1px solid #1e293b;
    border-left: 3px solid #3b82f6;
    border-radius: 8px;
    padding: 10px 14px;
    margin-top: 10px;
    font-size: 12px;
}
.citation-head {
    display: flex;
    justify-content: space-between;
    color: #60a5fa;
    font-weight: 600;
    margin-bottom: 4px;
}
.citation-body {
    color: #94a3b8;
    font-style: italic;
    line-height: 1.45;
}

/* Quick Action Suggestion Cards */
.starter-card {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 10px;
    padding: 14px;
    text-align: left;
    transition: all 0.2s ease;
    cursor: pointer;
}
.starter-card:hover {
    border-color: #3b82f6;
    background: #1e293b;
}
.starter-title {
    font-size: 13px;
    font-weight: 600;
    color: #f1f5f9;
    margin-bottom: 4px;
}
.starter-desc {
    font-size: 11.5px;
    color: #94a3b8;
}

/* Document Inspector Card */
.doc-inspect-card {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
</style>
"""
