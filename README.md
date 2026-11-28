# 📚 TEXT INTERROGATOR 2.0
### AI-Powered Document Intelligence & Grounded Multi-Turn RAG

**Text Interrogator 2.0** transforms standard static document querying into an enterprise-grade, conversational knowledge engine inspired by ChatGPT. Users can upload multiple PDF documents per conversation, maintain independent conversation histories, and ask questions with 100% grounded answers backed by source citations.

---

## 🚀 Key Features

- **ChatGPT-Style Multi-Conversation Interface:** Create, switch between, rename, and delete independent conversations with persistent history.
- **Dynamic Multi-PDF Ingestion:** Drag-and-drop multiple PDF files directly into any conversation.
- **Strict Context Isolation:** Each conversation maintains an isolated vector retrieval context—queries in Conversation A never retrieve chunks from Conversation B.
- **Fast C-Based PDF Extraction:** PyMuPDF extraction with built-in password detection, corruption checks, and OCR warning triggers.
- **Grounded Synthesis & Anti-Hallucination:** Answers strictly prioritize uploaded document contents and refuse to fabricate facts or citations.
- **Direct Source Verification:** Collapsible citations show exact document names, page numbers, similarity scores, and excerpts.
- **Dual Persistent Architecture:** Out-of-the-box local persistence (SQLite + ChromaDB) with seamless cloud scaling (Supabase PostgreSQL + pgvector + Supabase Storage).

---

## 🛠️ Tech Stack

- **Orchestration:** [LlamaIndex](https://www.llamaindex.ai/)
- **LLM Engine:** Google Gemini (`gemini-3.6-flash`)
- **Embedding Model:** Google GenAI Embeddings (`gemini-embedding-2-preview`)
- **Document Parsing:** PyMuPDF (`pymupdf`)
- **Vector Storage:** ChromaDB & Supabase pgvector
- **Database:** SQLite & Supabase PostgreSQL
- **Frontend UI:** Streamlit

---

## 💻 Local Installation & Setup

### 1. Clone the repository & install dependencies:
```bash
git clone https://github.com/your-username/Text_interrogator.git
cd Text_interrogator
pip install -r requirements.txt
```

### 2. Configure Environment:
Copy `.env.example` to `.env` or configure Streamlit secrets:
```bash
cp .env.example .env
```
Add your Google Gemini API key:
```env
GOOGLE_API_KEY=AIzaSy...
```

### 3. Run the application:
```bash
streamlit run app.py
```

---

## 🧪 Testing

Run the included verification and context isolation test suites:
```bash
python test_suite.py
python test_isolation.py
```

---

## ☁️ Streamlit Community Cloud Deployment

1. Push this repository to GitHub.
2. In [Streamlit Community Cloud](https://share.streamlit.io), connect your repository and select `app.py` as the entry point.
3. In **App Settings > Secrets**, configure:
```toml
GOOGLE_API_KEY = "your-google-api-key"
```
4. Deploy!
