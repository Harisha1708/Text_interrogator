import hashlib
import pymupdf  # modern PyMuPDF import
from typing import List, Dict, Any, Tuple
from llama_index.core.schema import Document
from llama_index.core.node_parser import SentenceSplitter

class PDFProcessor:
    """Handles PDF validation, hashing, PyMuPDF extraction, and LlamaIndex chunking."""

    @staticmethod
    def calculate_hash(file_bytes: bytes) -> str:
        """Returns SHA-256 hash to prevent duplicate document indexing."""
        return hashlib.sha256(file_bytes).hexdigest()

    @staticmethod
    def validate_and_extract(file_bytes: bytes, file_name: str) -> Tuple[List[Document], Dict[str, Any]]:
        """
        Validates PDF integrity and extracts page-by-page text using PyMuPDF.
        Detects scanned PDFs, password protection, and empty content.
        """
        try:
            doc = pymupdf.open(stream=file_bytes, filetype="pdf")
        except Exception as e:
            raise ValueError(f"Corrupted or invalid PDF file: {str(e)}")

        if doc.is_encrypted:
            doc.close()
            raise ValueError("The PDF is password protected. Please unlock it before uploading.")

        try:
            page_count = len(doc)
        except Exception as e:
            doc.close()
            raise ValueError(f"Corrupted or incomplete PDF file: {str(e)}")

        if page_count == 0:
            doc.close()
            raise ValueError("The PDF contains no pages.")

        documents: List[Document] = []
        total_text_length = 0

        for page_idx in range(page_count):
            page = doc.load_page(page_idx)
            text = page.get_text("text").strip()
            total_text_length += len(text)

            # Metadata attached to every LlamaIndex Document
            meta = {
                "file_name": file_name,
                "page_label": str(page_idx + 1),
                "page_number": page_idx + 1,
                "total_pages": page_count
            }

            if text:
                documents.append(Document(text=text, extra_info=meta))

        doc.close()

        # Check for potential scanned document (low extracted text per page)
        is_scanned = (total_text_length / max(page_count, 1)) < 25.0

        metadata = {
            "file_name": file_name,
            "page_count": page_count,
            "extracted_chars": total_text_length,
            "is_scanned": is_scanned,
            "has_text": total_text_length > 0
        }

        if total_text_length == 0:
            raise ValueError(
                "No readable text could be extracted from this PDF. "
                "It appears to be a scanned image or empty document requiring OCR."
            )

        return documents, metadata

    @staticmethod
    def chunk_documents(documents: List[Document], chunk_size: int = 500, chunk_overlap: int = 50):
        """Splits documents into nodes using LlamaIndex SentenceSplitter."""
        splitter = SentenceSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        nodes = splitter.get_nodes_from_documents(documents)
        return nodes
