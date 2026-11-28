import os
import sys
import unittest

# Ensure project root is in path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from core.database import (
    create_conversation, list_conversations, get_conversation,
    rename_conversation, delete_conversation, add_message,
    get_messages, add_document, get_documents, is_document_already_indexed
)
from core.pdf_processor import PDFProcessor

class TestTextInterrogatorCore(unittest.TestCase):

    def test_01_conversation_lifecycle(self):
        # TEST 1: Create conversation
        conv = create_conversation("Test Research Project")
        conv_id = conv["id"]
        self.assertIsNotNone(conv_id)
        self.assertEqual(conv["title"], "Test Research Project")

        # TEST 14: Rename conversation
        rename_conversation(conv_id, "Renamed Research Project")
        fetched = get_conversation(conv_id)
        self.assertEqual(fetched["title"], "Renamed Research Project")

        # Add message
        msg = add_message(conv_id, "user", "What is the key conclusion?")
        self.assertEqual(msg["content"], "What is the key conclusion?")
        
        # Verify message retrieval
        msgs = get_messages(conv_id)
        self.assertEqual(len(msgs), 1)
        self.assertEqual(msgs[0]["role"], "user")

        # Delete conversation
        delete_conversation(conv_id)
        self.assertIsNone(get_conversation(conv_id))
        self.assertEqual(len(get_messages(conv_id)), 0)

    def test_02_pdf_validation_and_extraction(self):
        # TEST 2: Validate and extract text from sample PDF
        sample_pdf_path = os.path.join(project_root, "data", "AI_Facilitators_Handbook_X.pdf")
        if os.path.exists(sample_pdf_path):
            with open(sample_pdf_path, "rb") as f:
                pdf_bytes = f.read()

            file_hash = PDFProcessor.calculate_hash(pdf_bytes)
            self.assertTrue(len(file_hash) == 64)

            docs, meta = PDFProcessor.validate_and_extract(pdf_bytes, "Handbook_Sample.pdf")
            self.assertGreater(meta["page_count"], 0)
            self.assertGreater(meta["extracted_chars"], 0)

            # TEST 3: Chunking
            nodes = PDFProcessor.chunk_documents(docs)
            self.assertGreater(len(nodes), 0)

    def test_03_invalid_pdf_handling(self):
        # TEST 15: Corrupt PDF handling
        corrupt_bytes = b"NOT_A_REAL_PDF_DATA_STREAM"
        with self.assertRaises(ValueError):
            PDFProcessor.validate_and_extract(corrupt_bytes, "invalid.pdf")

if __name__ == "__main__":
    unittest.main()
