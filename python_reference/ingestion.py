"""
Document Ingestion Module

This module handles the first phase of the QuizGenius AI pipeline:
DOCUMENT LOADING AND PREPROCESSING

Key Responsibilities:
1. Load documents from various file formats (PDF, TXT, DOCX, etc.)
2. Convert documents to base64 encoding for Gemini API
3. Detect and set appropriate MIME types
4. Prepare document data for downstream processing

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️  CRITICAL ARCHITECTURAL DECISION: NO CHUNKING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Traditional RAG (Retrieval-Augmented Generation) systems chunk documents:
    Document → Split into 500-word pieces → Process separately
    
    PROBLEMS with chunking:
    ❌ Breaks conceptual connections across pages
    ❌ Loses "global context" of the document
    ❌ A concept on page 5 can't reference page 190
    ❌ Results in lower-quality, disconnected questions

OUR APPROACH: Leverage Gemini's Native Long Context Window
    Document → Send ENTIRE document as one unit → Process with full context
    
    BENEFITS:
    ✅ Gemini supports 1 million+ token context window
    ✅ Typical 200-page PDF = 50K-100K tokens (well within limit)
    ✅ Preserves relationships between concepts across entire document
    ✅ AI understands how page 5 relates to page 190
    ✅ Results in higher-quality, context-aware questions

IMPLEMENTATION:
    - NO chunking logic in this module
    - Documents are loaded and encoded as complete files
    - Sent to Gemini API as single multi-modal parts
    
See ARCHITECTURE.md for detailed explanation.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import base64
from pathlib import Path
from typing import Dict, Optional
import mimetypes


class DocumentData:
    """Data class representing a processed document"""
    
    def __init__(self, filename: str, base64_content: str, mime_type: str, size_bytes: int):
        self.filename = filename
        self.base64_content = base64_content
        self.mime_type = mime_type
        self.size_bytes = size_bytes
        
    def __repr__(self):
        return f"DocumentData(filename='{self.filename}', mime_type='{self.mime_type}', size={self.size_bytes} bytes)"


class DocumentIngestion:
    """
    Handles document loading and preprocessing for the QuizGenius AI pipeline.
    
    This is PHASE 1 of the pipeline:
    User Upload → Document Ingestion → Topic Extraction → Quiz Generation
    """
    
    SUPPORTED_FORMATS = {
        '.pdf': 'application/pdf',
        '.txt': 'text/plain',
        '.doc': 'application/msword',
        '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
    }
    
    @staticmethod
    def load_document(file_path: str) -> DocumentData:
        """
        Load a document from the file system and prepare it for Gemini API.
        
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        🔑 KEY POINT: NO CHUNKING HAPPENS HERE
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        This method reads the ENTIRE document as a single unit.
        
        What we DON'T do (traditional RAG approach):
            ❌ Split document into chunks
            ❌ Create overlapping windows
            ❌ Process pieces separately
        
        What we DO (our approach):
            ✅ Read complete file into memory
            ✅ Encode entire content as base64
            ✅ Send as single unit to Gemini API
        
        Why this works:
            • Gemini's 1M+ token context window handles full documents
            • Preserves document structure and concept relationships
            • Better quality output from AI
        
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        Args:
            file_path: Path to the document file
            
        Returns:
            DocumentData object containing base64 encoded content and metadata
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file format is not supported
        """
        path = Path(file_path)
        
        # Validate file exists
        if not path.exists():
            raise FileNotFoundError(f"Document not found: {file_path}")
        
        # Detect MIME type
        mime_type = DocumentIngestion._detect_mime_type(path)
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # CRITICAL: Read ENTIRE file - NO chunking
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        with open(path, 'rb') as file:
            # Read complete file content into memory
            file_content = file.read()  # ← Entire document, not chunks
            
            # Encode to base64 for API transmission
            base64_content = base64.b64encode(file_content).decode('utf-8')
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        # Get file size
        size_bytes = path.stat().st_size
        
        print(f"✓ Loaded document: {path.name}")
        print(f"  - MIME Type: {mime_type}")
        print(f"  - Size: {size_bytes:,} bytes")
        print(f"  - Base64 Length: {len(base64_content):,} characters")
        print(f"  - Chunking: NONE (entire document preserved)")
        
        return DocumentData(
            filename=path.name,
            base64_content=base64_content,
            mime_type=mime_type,
            size_bytes=size_bytes
        )
    
    @staticmethod
    def _detect_mime_type(path: Path) -> str:
        """
        Detect the MIME type of a file based on its extension.
        
        Args:
            path: Path object for the file
            
        Returns:
            MIME type string
            
        Raises:
            ValueError: If file format is not supported
        """
        extension = path.suffix.lower()
        
        if extension in DocumentIngestion.SUPPORTED_FORMATS:
            return DocumentIngestion.SUPPORTED_FORMATS[extension]
        
        # Fallback to mimetypes library
        mime_type, _ = mimetypes.guess_type(str(path))
        if mime_type:
            return mime_type
        
        raise ValueError(
            f"Unsupported file format: {extension}. "
            f"Supported formats: {', '.join(DocumentIngestion.SUPPORTED_FORMATS.keys())}"
        )
    
    @staticmethod
    def from_base64_string(base64_str: str, filename: str, mime_type: str) -> DocumentData:
        """
        Create DocumentData from an existing base64 string.
        Useful for web uploads where the client already encoded the file.
        
        Args:
            base64_str: Base64 encoded document content
            filename: Original filename
            mime_type: MIME type of the document
            
        Returns:
            DocumentData object
        """
        # Estimate size from base64 (base64 is ~33% larger than original)
        estimated_size = int(len(base64_str) * 0.75)
        
        return DocumentData(
            filename=filename,
            base64_content=base64_str,
            mime_type=mime_type,
            size_bytes=estimated_size
        )


# Example usage
if __name__ == "__main__":
    # Example: Load a sample document
    try:
        # Replace with your actual document path
        doc = DocumentIngestion.load_document("sample_document.pdf")
        print(f"\n✓ Successfully ingested: {doc}")
    except FileNotFoundError as e:
        print(f"✗ Error: {e}")
        print("\nTo test this module, place a PDF file in the same directory and update the filename.")
