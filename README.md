# Text_interrogator

# 📚 Textbook Interrogator (RAG Pipeline)

A production-ready Retrieval-Augmented Generation (RAG) web application built with Python, LlamaIndex, ChromaDB, and Google Gemini. This app allows users to query dense technical textbooks and receive precise, hallucination-free answers backed by direct source verification.

## 🚀 Live Demo
[Check out the live app here!](https://textinterrogator-7g3svf3mtiynkdxrptx8dg.streamlit.app/)

## 🏗️ Architecture & Tech Stack
- **Orchestration Framework:** LlamaIndex
- **LLM Engine:** Google Gemini (`gemini-3.6-flash`)
- **Embeddings:** Google GenAI Embeddings (`gemini-embedding-2-preview`)
- **Vector Database:** ChromaDB (Ephemeral In-Memory Client)
- **Document Parsing:** PyMuPDF (`PyMuPDFReader`)
- **Frontend UI:** Streamlit

## ⚙️ How It Works (The RAG Pipeline)
1. **Ingestion & Parsing:** Extracts raw text from complex PDF documents using C-based rendering.
2. **Chunking & Embedding:** Splits text into semantic segments (`SentenceSplitter`) and converts them into mathematical vectors.
3. **Vector Retrieval:** Performs a similarity search against user queries to extract the top context chunks.
4. **Synthesis:** Injects the retrieved context into a strict prompt template for the LLM to generate an accurate response.

