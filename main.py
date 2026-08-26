import os
import chromadb
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext, Settings
from llama_index.core.node_parser import SentenceSplitter
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.readers.file import PyMuPDFReader

# 1. Verify the API key exists
if "GOOGLE_API_KEY" not in os.environ:
    raise ValueError("GOOGLE_API_KEY is missing from environment variables.")

# 2. Wire the Google GenAI models
Settings.llm = GoogleGenAI(model="gemini-3.6-flash")
Settings.embed_model = GoogleGenAIEmbedding(model_name="gemini-embedding-2-preview")

# 3. Initialize the Vector Database
db = chromadb.PersistentClient(path="./chroma_db")
chroma_collection = db.get_or_create_collection("textbook_index")
vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
storage_context = StorageContext.from_defaults(vector_store=vector_store)

# 4. Load and Chunk the PDF using the advanced C-based parser
print("Reading PDF and chunking...")
parser = PyMuPDFReader()
file_extractor = {".pdf": parser}
documents = SimpleDirectoryReader('./data', file_extractor=file_extractor).load_data()

text_parser = SentenceSplitter(chunk_size=500, chunk_overlap=50)
nodes = text_parser.get_nodes_from_documents(documents)

print(f"Total chunks created: {len(nodes)}")
nodes = nodes[:20] # Limit to avoid rate limits on the free tier
print(f"Limiting to {len(nodes)} chunks...")

# 5. Embed and Store
print("Embedding and storing vectors...")
index = VectorStoreIndex(nodes, storage_context=storage_context)

# 6. Build the Engine and Query
query_engine = index.as_query_engine(similarity_top_k=3)
question = input("\nAsk your textbook a question: ")
print(f"\nAsking: {question}\n")
response = query_engine.query(question)

print("--- Final LLM Answer ---")
print(response)

# ==========================================
# THE ASSIGNMENT: Printing the Retrieved Chunks
# ==========================================
print("\n--- Retrieved Source Chunks ---")
for node in response.source_nodes:
    print(f"\n[Similarity Score: {node.score}]")
    print(f"Raw Text: {node.text[:300]}...")