"""
Topic Extraction Module

This module handles PHASE 2 of the QuizGenius AI pipeline:
HIERARCHICAL TOPIC ANALYSIS

Key Responsibilities:
1. Send the entire document to Gemini Flash model
2. Extract major topics/sections from the document
3. Return structured topic data with titles and descriptions

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 TOPIC EXTRACTION LOGIC
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PURPOSE: Create a "Topic Map" of the document for user selection

PROCESS:
1. Receive complete document (base64 encoded) from ingestion phase
2. Send ENTIRE document to Gemini Flash model
3. AI analyzes document structure:
   - Identifies chapters, sections, subsections
   - Detects thematic shifts and topic boundaries
   - Recognizes headers and structural elements
4. Returns structured JSON with topic titles and descriptions

MODEL CHOICE: gemini-3-flash-preview

Why Flash (not Pro)?
    ✅ Highly efficient at processing large amounts of text quickly
    ✅ Excels at structural analysis (finding patterns, headers, themes)
    ✅ Fast response times (better user experience)
    ✅ Cost-effective for this type of task
    ❌ Not needed: Deep reasoning (that's for quiz generation)

DOMAIN-AGNOSTIC DESIGN:
    • Works with ANY subject matter (History, Science, Business, etc.)
    • No subject-specific prompts or logic
    • AI adapts to content automatically
    • Generic prompt: "Analyze this document and identify major topics..."

BENEFITS:
    • Prevents information overload for large documents
    • User can focus on specific areas of interest
    • Enables targeted quiz generation
    • Better learning experience

See ARCHITECTURE.md for detailed explanation.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

from typing import List, Dict
from dataclasses import dataclass
import json

# Note: In production, use the actual Google GenAI SDK
# from google.generativeai import GenerativeModel
# For this reference implementation, we'll show the structure


@dataclass
class DocumentSection:
    """Represents a topic/section extracted from the document"""
    title: str
    description: str
    
    def __repr__(self):
        return f"Section('{self.title}')"


class TopicExtractor:
    """
    Extracts topics from documents using Gemini Flash model.
    
    This is PHASE 2 of the pipeline:
    Document Ingestion → Topic Extraction → Quiz Generation
    """
    
    def __init__(self, api_key: str, model_name: str = 'gemini-3-flash-preview'):
        """
        Initialize the topic extractor.
        
        Args:
            api_key: Google Gemini API key
            model_name: Model to use (default: gemini-3-flash-preview)
        """
        self.api_key = api_key
        self.model_name = model_name
        
    def extract_topics(self, document_data) -> List[DocumentSection]:
        """
        Extract topics from a document using Gemini Flash.
        
        This method:
        1. Sends the ENTIRE document to Gemini (leveraging 1M+ token window)
        2. Asks the model to identify major topics/sections
        3. Returns structured data with titles and descriptions
        
        Args:
            document_data: DocumentData object from ingestion.py
            
        Returns:
            List of DocumentSection objects
        """
        print(f"\n🔍 Extracting topics from '{document_data.filename}'...")
        print(f"   Using model: {self.model_name}")
        
        # Prepare the prompt
        prompt = self._build_extraction_prompt()
        
        # Prepare the API request
        request_payload = self._build_api_request(document_data, prompt)
        
        # In production, this would call the actual Gemini API:
        # response = self._call_gemini_api(request_payload)
        # sections = self._parse_response(response)
        
        print(f"\n📋 API Request Structure:")
        print(f"   - Model: {self.model_name}")
        print(f"   - Document: {document_data.filename} ({document_data.mime_type})")
        print(f"   - Base64 Length: {len(document_data.base64_content):,} chars")
        print(f"   - Response Format: JSON with structured schema")
        
        # For this reference implementation, return example structure
        return self._get_example_sections()
    
    def _build_extraction_prompt(self) -> str:
        """
        Build the prompt for topic extraction.
        
        Returns:
            Prompt string for the Gemini model
        """
        return (
            "Analyze this document and identify the major topics or sections. "
            "For each topic, provide a short title and a one-sentence summary of what it covers. "
            "Return as a JSON list."
        )
    
    def _build_api_request(self, document_data, prompt: str) -> Dict:
        """
        Build the API request payload for Gemini.
        
        This shows the exact structure used in the TypeScript implementation.
        
        Args:
            document_data: DocumentData object
            prompt: Extraction prompt
            
        Returns:
            Dictionary representing the API request
        """
        return {
            "model": self.model_name,
            "contents": [
                {
                    "parts": [
                        {
                            "inlineData": {
                                "data": document_data.base64_content,
                                "mimeType": document_data.mime_type
                            }
                        },
                        {
                            "text": prompt
                        }
                    ]
                }
            ],
            "config": {
                "responseMimeType": "application/json",
                "responseSchema": {
                    "type": "OBJECT",
                    "properties": {
                        "sections": {
                            "type": "ARRAY",
                            "items": {
                                "type": "OBJECT",
                                "properties": {
                                    "title": {"type": "STRING"},
                                    "description": {"type": "STRING"}
                                },
                                "required": ["title", "description"]
                            }
                        }
                    },
                    "required": ["sections"]
                }
            }
        }
    
    def _parse_response(self, response_text: str) -> List[DocumentSection]:
        """
        Parse the JSON response from Gemini into DocumentSection objects.
        
        Args:
            response_text: JSON string from Gemini API
            
        Returns:
            List of DocumentSection objects
        """
        try:
            data = json.loads(response_text)
            sections = [
                DocumentSection(
                    title=section['title'],
                    description=section['description']
                )
                for section in data.get('sections', [])
            ]
            print(f"✓ Extracted {len(sections)} topics")
            return sections
        except (json.JSONDecodeError, KeyError) as e:
            print(f"✗ Failed to parse topics: {e}")
            return []
    
    def _get_example_sections(self) -> List[DocumentSection]:
        """
        Return example sections for demonstration purposes.
        
        In production, this would be replaced by actual API response parsing.
        
        NOTE: These are generic examples - the actual system works with ANY subject:
        - Science (Biology, Chemistry, Physics)
        - History, Geography, Literature
        - Mathematics, Engineering
        - Business, Law, Medicine
        - And any other academic or professional content
        """
        return [
            DocumentSection(
                title="Chapter 1: Introduction",
                description="Overview of core concepts and foundational principles covered in this document."
            ),
            DocumentSection(
                title="Chapter 2: Key Concepts",
                description="Detailed explanation of main theories, methodologies, and frameworks."
            ),
            DocumentSection(
                title="Chapter 3: Practical Applications",
                description="Real-world examples and case studies demonstrating the concepts in action."
            ),
            DocumentSection(
                title="Chapter 4: Advanced Topics",
                description="In-depth exploration of complex subjects and specialized areas."
            ),
        ]


# Example usage
if __name__ == "__main__":
    from config import Config
    from ingestion import DocumentIngestion, DocumentData
    
    # Example: Extract topics from a document
    print("=" * 60)
    print("TOPIC EXTRACTION DEMO")
    print("=" * 60)
    
    # Create a mock document for demonstration
    # This could be ANY subject: History, Biology, Law, Business, etc.
    mock_doc = DocumentData(
        filename="academic_document.pdf",
        base64_content="base64_encoded_content_here",
        mime_type="application/pdf",
        size_bytes=1_500_000
    )
    
    # Initialize extractor
    extractor = TopicExtractor(api_key=Config.GEMINI_API_KEY)
    
    # Extract topics
    sections = extractor.extract_topics(mock_doc)
    
    # Display results
    print("\n📚 Extracted Topics:")
    for i, section in enumerate(sections, 1):
        print(f"\n{i}. {section.title}")
        print(f"   {section.description}")
