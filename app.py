import os
import streamlit as st
import chromadb
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext, Settings
from llama_index.core.node_parser import SentenceSplitter
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.readers.file import PyMuPDFReader

# Streamlit Page Setup
st.title("📚 Textbook Interrogator")
st.write("Ask questions directly to your local documents using a RAG pipeline.")

# 1. Check for API key in Streamlit Cloud secrets first, fallback to environment variables
if "GOOGLE_API_KEY" in st.secrets:
    os.environ["GOOGLE_API_KEY"] = st.secrets["GOOGLE_API_KEY"]

# Verify API key exists
if "GOOGLE_API_KEY" not in os.environ:
    st.error("GOOGLE_API_KEY is missing! Please configure it in your Streamlit Cloud secrets.")
    st.stop()

# 2. Configure Models
Settings.llm = GoogleGenAI(model="gemini-3.6-flash")
Settings.embed_model = GoogleGenAIEmbedding(model_name="gemini-embedding-2-preview")

# 3. Cache the vector index so it doesn't reload and re-embed on every click
@st.cache_resource
def load_index():
    # Use EphemeralClient instead of PersistentClient to avoid cloud write permissions errors
    db = chromadb.EphemeralClient()
    chroma_collection = db.get_or_create_collection("textbook_index")
    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    
    # Load and parse PDF using PyMuPDF
    parser = PyMuPDFReader()
    file_extractor = {".pdf": parser}
    documents = SimpleDirectoryReader('./data', file_extractor=file_extractor).load_data()
    
    text_parser = SentenceSplitter(chunk_size=500, chunk_overlap=50)
    nodes = text_parser.get_nodes_from_documents(documents)
    
    # Limiting to 20 chunks for free-tier stability
    nodes = nodes[:20]
    
    index = VectorStoreIndex(nodes, storage_context=storage_context)
    return index

with st.spinner("Loading document index..."):
    index = load_index()

query_engine = index.as_query_engine(similarity_top_k=3)

# 4. User Input Box
user_query = st.text_input("Ask your textbook a question:")

if user_query:
    with st.spinner("Searching textbook and generating answer..."):
        response = query_engine.query(user_query)
        
        st.subheader("Answer")
        st.write(str(response))
        
        with st.expander("View Retrieved Source Chunks (The Plumbing)"):
            for node in response.source_nodes:
                st.write(f"**Similarity Score:** {node.score}")
                st.write(f"{node.text[:300]}...")
                st.divider()