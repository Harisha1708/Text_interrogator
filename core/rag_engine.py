import os
from typing import List, Dict, Any, Optional
from llama_index.core import VectorStoreIndex, StorageContext, Settings, PromptTemplate
from llama_index.core.schema import NodeWithScore
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from core.config import AppConfig

# Safe import for ChromaVectorStore across all environments
try:
    import chromadb
    from llama_index.vector_stores.chroma import ChromaVectorStore
    HAS_CHROMA = True
except Exception:
    HAS_CHROMA = False

# Grounding prompt template ensuring zero hallucination
GROUNDED_QA_PROMPT = PromptTemplate(
    "You are Text Interrogator, an advanced AI document intelligence assistant.\n"
    "Your objective is to provide precise, accurate, and completely grounded answers based strictly on the provided context.\n\n"
    "---------------------\n"
    "CONTEXT INFORMATION:\n"
    "{context_str}\n"
    "---------------------\n\n"
    "INSTRUCTIONS:\n"
    "1. Answer the query using ONLY the provided context above.\n"
    "2. If the context does not contain enough information to answer the question, state exactly:\n"
    "'I couldn't find sufficient information to answer this question in your uploaded documents.'\n"
    "3. Never speculate, assume, or fabricate facts, page numbers, or citations.\n"
    "4. Format your answer with clear bullet points and bold headings where appropriate.\n\n"
    "Query: {query_str}\n"
    "Answer: "
)

class RAGEngine:
    """Manages LlamaIndex vector store indexing, metadata filtering, and grounded synthesis."""

    def __init__(self, storage_dir: str = "./storage/chroma_db"):
        self.storage_dir = storage_dir
        os.makedirs(self.storage_dir, exist_ok=True)
        self.chroma_client = chromadb.PersistentClient(path=self.storage_dir)
        # Dedicated 768-dim collection for local nomic-embed-text
        self.collection = self.chroma_client.get_or_create_collection("text_interrogator_local_vault")
        self.setup_models()

    def setup_models(self):
        # 1. First priority: Check if Google API Key is provided (ideal for Cloud deployment)
        api_key = AppConfig.get_google_api_key()
        if api_key:
            os.environ["GOOGLE_API_KEY"] = api_key
            Settings.llm = GoogleGenAI(model="gemini-3.6-flash")
            Settings.embed_model = GoogleGenAIEmbedding(model_name="gemini-embedding-2-preview")
            print("Running in Google Gemini Cloud Mode")
            return

        # 2. Second priority: If running locally on your laptop, try Ollama
        try:
            import ollama
            # Test if local Ollama daemon is reachable
            ollama.list()
            from core.local_models import LocalOllamaLLM, LocalOllamaEmbedding
            Settings.llm = LocalOllamaLLM(model_name="phi3:mini")
            Settings.embed_model = LocalOllamaEmbedding(model_name="nomic-embed-text")
            print("Running in 100% Offline Local Mode with Ollama (phi3:mini + nomic-embed-text)")
        except Exception:
            # Fallback to Mock in test/unconnected environments
            from llama_index.core.embeddings.mock_embed_model import MockEmbedding
            from llama_index.core.llms.mock import MockLLM
            Settings.embed_model = MockEmbedding(embed_dim=768)
            Settings.llm = MockLLM()

    def index_nodes(self, nodes: List[Any], conversation_id: str):
        """Indexes parsed nodes into ChromaDB tagged with conversation_id metadata."""
        if not nodes:
            return

        # Ensure conversation_id is embedded in every node metadata
        for node in nodes:
            if not hasattr(node, "metadata") or node.metadata is None:
                node.metadata = {}
            node.metadata["conversation_id"] = conversation_id

        vector_store = ChromaVectorStore(chroma_collection=self.collection)
        storage_context = StorageContext.from_defaults(vector_store=vector_store)
        
        # Build / append to vector store index
        VectorStoreIndex(nodes, storage_context=storage_context)

    def query_conversation(self, query: str, conversation_id: str, similarity_top_k: int = 2) -> Dict[str, Any]:
        """Queries the vector index strictly filtered by conversation_id."""
        vector_store = ChromaVectorStore(chroma_collection=self.collection)
        index = VectorStoreIndex.from_vector_store(vector_store=vector_store)

        # Retrieve top-2 most relevant chunks to significantly accelerate inference speed
        retriever = index.as_retriever(
            similarity_top_k=similarity_top_k,
            vector_store_kwargs={
                "where": {"conversation_id": conversation_id}
            }
        )

        from llama_index.core.query_engine import RetrieverQueryEngine

        query_engine = RetrieverQueryEngine.from_args(
            retriever=retriever,
            text_qa_template=GROUNDED_QA_PROMPT
        )

        response = query_engine.query(query)

        # Extract structured citations
        citations = []
        if hasattr(response, "source_nodes"):
            for node_score in response.source_nodes:
                node = node_score.node
                score = round(node_score.score, 3) if node_score.score is not None else 0.0
                file_name = node.extra_info.get("file_name", "Document") if hasattr(node, "extra_info") else "Document"
                page = node.extra_info.get("page_label", "Unknown") if hasattr(node, "extra_info") else "Unknown"
                
                citations.append({
                    "file_name": file_name,
                    "page": page,
                    "score": score,
                    "excerpt": node.get_content()[:280] + "..." if len(node.get_content()) > 280 else node.get_content()
                })

        return {
            "answer": str(response),
            "citations": citations
        }
