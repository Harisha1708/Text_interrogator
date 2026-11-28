import os
import sys
import unittest

project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from core.database import (
    create_conversation, get_conversation, rename_conversation,
    delete_conversation, add_message, get_messages, add_document,
    get_documents, is_document_already_indexed
)
from core.pdf_processor import PDFProcessor
from core.rag_engine import RAGEngine
from llama_index.core.schema import TextNode

class TestFullRAGIsolation(unittest.TestCase):

    def setUp(self):
        self.rag = RAGEngine(storage_dir="./storage/test_chroma_vault")

    def test_context_isolation_between_conversations(self):
        # Create Conversation A and Conversation B
        conv_a = create_conversation("Conversation Alpha")
        conv_b = create_conversation("Conversation Beta")
        
        id_a = conv_a["id"]
        id_b = conv_b["id"]

        # Node for Conv A: Secret code is PHOENIX-99
        node_a = TextNode(
            text="The secret operational launch code for Project Alpha is PHOENIX-99.",
            extra_info={"file_name": "alpha_classified.pdf", "page_label": "1"}
        )
        # Node for Conv B: Quantum encryption protocol
        node_b = TextNode(
            text="Project Beta strictly utilizes the QUANTUM-77 cipher protocol for communications.",
            extra_info={"file_name": "beta_classified.pdf", "page_label": "4"}
        )

        # Index with separate conversation contexts
        self.rag.index_nodes([node_a], conversation_id=id_a)
        self.rag.index_nodes([node_b], conversation_id=id_b)

        # Query ChromaDB collection with exact conversation metadata filter
        res_a = self.rag.collection.get(where={"conversation_id": id_a})
        res_b = self.rag.collection.get(where={"conversation_id": id_b})

        # Conv A should find its document
        self.assertEqual(len(res_a["documents"]), 1)
        self.assertIn("PHOENIX-99", res_a["documents"][0])

        # Conv B should find only its own document and NEVER Conv A's document
        self.assertEqual(len(res_b["documents"]), 1)
        self.assertIn("QUANTUM-77", res_b["documents"][0])
        self.assertNotIn("PHOENIX-99", res_b["documents"][0])

        # Clean up
        delete_conversation(id_a)
        delete_conversation(id_b)

if __name__ == "__main__":
    unittest.main()
