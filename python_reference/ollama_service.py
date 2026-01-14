"""
Ollama Integration Module

This module provides an alternative to Google Gemini using local Ollama models.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️  IMPORTANT: Ollama vs Gemini Trade-offs
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

BENEFITS of Ollama:
    ✅ 100% local - complete privacy
    ✅ No API costs
    ✅ Works offline
    ✅ Full control over model

LIMITATIONS of Ollama:
    ⚠️  Smaller context windows (8K-128K tokens vs Gemini's 1M+)
    ⚠️  May need chunking for large documents (>50 pages)
    ⚠️  Speed depends on your hardware (GPU recommended)
    ⚠️  Quality depends on model choice

RECOMMENDED MODELS:
    • llama3.1:70b - Best quality, needs powerful GPU
    • llama3.1:8b - Good balance, runs on most systems
    • mistral:7b - Fast, good for topic extraction
    • qwen2.5:14b - Excellent for structured output

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import requests
import json
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class OllamaConfig:
    """Configuration for Ollama service"""
    base_url: str = "http://localhost:11434"
    topic_model: str = "llama3.1:8b"  # Fast model for topic extraction
    quiz_model: str = "llama3.1:8b"   # Can use larger model if you have GPU
    timeout: int = 300  # 5 minutes timeout for large documents


class OllamaService:
    """
    Service for interacting with local Ollama models.
    
    This provides similar functionality to geminiService.ts but using
    local Ollama models instead of cloud-based Gemini.
    """
    
    def __init__(self, config: Optional[OllamaConfig] = None):
        """
        Initialize Ollama service.
        
        Args:
            config: OllamaConfig object (uses defaults if None)
        """
        self.config = config or OllamaConfig()
        self._verify_ollama_running()
    
    def _verify_ollama_running(self):
        """Check if Ollama is running and accessible"""
        try:
            response = requests.get(f"{self.config.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                print(f"✓ Ollama is running at {self.config.base_url}")
                models = response.json().get('models', [])
                print(f"  Available models: {len(models)}")
            else:
                raise ConnectionError("Ollama is not responding correctly")
        except requests.exceptions.RequestException as e:
            raise ConnectionError(
                f"Cannot connect to Ollama at {self.config.base_url}. "
                f"Make sure Ollama is running (run 'ollama serve'). Error: {e}"
            )
    
    def extract_topics_from_text(self, text_content: str) -> List[Dict[str, str]]:
        """
        Extract topics from text content using Ollama.
        
        NOTE: For large documents, you may need to implement chunking
        if the text exceeds your model's context window.
        
        Args:
            text_content: Plain text extracted from document
            
        Returns:
            List of dictionaries with 'title' and 'description' keys
        """
        print(f"\n🔍 Extracting topics using {self.config.topic_model}...")
        
        # Build prompt for topic extraction
        prompt = self._build_topic_extraction_prompt(text_content)
        
        # Call Ollama API
        response = self._call_ollama(
            model=self.config.topic_model,
            prompt=prompt,
            format="json"  # Request JSON output
        )
        
        # Parse response
        try:
            data = json.loads(response)
            sections = data.get('sections', [])
            print(f"✓ Extracted {len(sections)} topics")
            return sections
        except json.JSONDecodeError as e:
            print(f"✗ Failed to parse JSON response: {e}")
            print(f"Raw response: {response[:500]}...")
            return []
    
    def generate_quiz_from_text(
        self, 
        text_content: str, 
        selected_topics: List[str],
        question_count: int = 5
    ) -> List[Dict]:
        """
        Generate quiz questions from text content using Ollama.
        
        Args:
            text_content: Plain text extracted from document
            selected_topics: List of topic titles to focus on
            question_count: Number of questions to generate
            
        Returns:
            List of quiz question dictionaries
        """
        print(f"\n🎯 Generating {question_count} questions using {self.config.quiz_model}...")
        
        # Build prompt for quiz generation
        prompt = self._build_quiz_generation_prompt(
            text_content, 
            selected_topics, 
            question_count
        )
        
        # Call Ollama API
        response = self._call_ollama(
            model=self.config.quiz_model,
            prompt=prompt,
            format="json"
        )
        
        # Parse response
        try:
            data = json.loads(response)
            questions = data.get('questions', [])
            print(f"✓ Generated {len(questions)} questions")
            return questions
        except json.JSONDecodeError as e:
            print(f"✗ Failed to parse JSON response: {e}")
            print(f"Raw response: {response[:500]}...")
            return []
    
    def _call_ollama(
        self, 
        model: str, 
        prompt: str, 
        format: str = "json"
    ) -> str:
        """
        Make API call to Ollama.
        
        Args:
            model: Model name (e.g., "llama3.1:8b")
            prompt: Prompt text
            format: Response format ("json" or None)
            
        Returns:
            Response text from model
        """
        url = f"{self.config.base_url}/api/generate"
        
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,  # Get complete response at once
            "format": format
        }
        
        try:
            response = requests.post(
                url, 
                json=payload, 
                timeout=self.config.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            return result.get('response', '')
            
        except requests.exceptions.Timeout:
            raise TimeoutError(
                f"Ollama request timed out after {self.config.timeout} seconds. "
                f"Try using a smaller model or reducing document size."
            )
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Ollama API error: {e}")
    
    def _build_topic_extraction_prompt(self, text_content: str) -> str:
        """Build prompt for topic extraction"""
        # Truncate if too long (adjust based on your model's context window)
        max_chars = 50000  # Adjust based on model
        if len(text_content) > max_chars:
            text_content = text_content[:max_chars] + "\n\n[Document truncated due to length...]"
            print(f"⚠️  Document truncated to {max_chars} characters")
        
        return f"""Analyze the following document and identify the major topics or sections.
For each topic, provide a short title and a one-sentence summary of what it covers.

Return your response as a JSON object with this exact structure:
{{
  "sections": [
    {{
      "title": "Topic Title Here",
      "description": "One-sentence description here."
    }}
  ]
}}

Document:
{text_content}

Remember: Return ONLY valid JSON, no additional text."""
    
    def _build_quiz_generation_prompt(
        self, 
        text_content: str, 
        selected_topics: List[str],
        question_count: int
    ) -> str:
        """Build prompt for quiz generation"""
        # Truncate if too long
        max_chars = 50000
        if len(text_content) > max_chars:
            text_content = text_content[:max_chars] + "\n\n[Document truncated due to length...]"
            print(f"⚠️  Document truncated to {max_chars} characters")
        
        topics_str = ", ".join(selected_topics)
        
        return f"""Create a {question_count}-question multiple-choice quiz based specifically on the following topics from the document: {topics_str}.

Requirements:
- Each question must have exactly 4 options
- Include a brief explanation for the correct answer
- Questions should test comprehension, not just memorization

Return your response as a JSON object with this exact structure:
{{
  "questions": [
    {{
      "question": "Question text here?",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correctAnswerIndex": 0,
      "explanation": "Explanation of why this answer is correct."
    }}
  ]
}}

Document:
{text_content}

Remember: Return ONLY valid JSON, no additional text."""


# Example usage
if __name__ == "__main__":
    # Initialize service
    service = OllamaService()
    
    # Example text (in real use, extract from PDF)
    sample_text = """
    Chapter 1: Introduction to Biology
    
    Biology is the scientific study of life and living organisms. It encompasses
    various fields including molecular biology, ecology, and evolution. The cell
    is the basic unit of life, and all living things are composed of cells.
    
    Chapter 2: Cell Structure
    
    Cells contain various organelles that perform specific functions. The nucleus
    contains genetic material, mitochondria produce energy, and the cell membrane
    controls what enters and exits the cell.
    """
    
    # Extract topics
    topics = service.extract_topics_from_text(sample_text)
    print("\nExtracted Topics:")
    for topic in topics:
        print(f"  • {topic['title']}: {topic['description']}")
    
    # Generate quiz
    if topics:
        topic_titles = [t['title'] for t in topics]
        questions = service.generate_quiz_from_text(
            sample_text, 
            topic_titles[:2],  # Use first 2 topics
            question_count=2
        )
        
        print("\nGenerated Quiz:")
        for i, q in enumerate(questions, 1):
            print(f"\n{i}. {q['question']}")
            for j, opt in enumerate(q['options']):
                marker = "✓" if j == q['correctAnswerIndex'] else " "
                print(f"   {marker} {chr(65+j)}. {opt}")
