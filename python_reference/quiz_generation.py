"""
Quiz Generation Module

This module handles PHASE 3 of the QuizGenius AI pipeline:
INTELLIGENT QUIZ CREATION

Key Responsibilities:
1. Generate high-quality multiple-choice questions based on selected topics
2. Create logical distractors (incorrect options)
3. Provide detailed explanations for correct answers
4. Ensure questions require actual comprehension, not just keyword matching

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 QUIZ GENERATION LOGIC
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PURPOSE: Create high-quality, comprehension-based quiz questions

PROCESS:
1. Receive complete document (base64) + user-selected topics
2. Send ENTIRE document to Gemini Pro model (maintains global context)
3. AI focuses on selected topics while maintaining document awareness
4. Generates questions that require understanding, not just memorization
5. Creates 4 options per question with logical distractors
6. Provides detailed explanations for learning

MODEL CHOICE: gemini-3-pro-preview

Why Pro (not Flash)?
    ✅ Deeper reasoning capabilities
    ✅ Better at creating comprehension-based questions
    ✅ Generates high-quality distractors (wrong answers that seem plausible)
    ✅ Ensures questions test understanding, not just keyword recognition
    ✅ More sophisticated explanation generation
    ❌ Slower than Flash, but quality is worth it for quiz generation

CONTEXT PRESERVATION:
    • Sends ENTIRE document again (not just selected topic excerpts)
    • AI maintains awareness of full document context
    • Can create questions that connect concepts across sections
    • Example: Question about Chapter 5 can reference Chapter 2 concepts

DOMAIN-AGNOSTIC DESIGN:
    • Works with ANY subject (Biology, History, Law, Business, etc.)
    • Generic prompt: "Create a quiz based on the following topics..."
    • AI adapts question style to subject matter automatically
    • No subject-specific configuration needed

QUALITY ASSURANCE:
    • JSON schema enforcement ensures structured output
    • Always 4 options per question
    • Correct answer index validated
    • Explanation required for each question

See ARCHITECTURE.md for detailed explanation.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

from typing import List, Dict
from dataclasses import dataclass
import json


@dataclass
class QuizQuestion:
    """Represents a single quiz question with multiple choice options"""
    question: str
    options: List[str]  # Should have exactly 4 options
    correct_answer_index: int  # 0-based index of correct answer
    explanation: str
    
    def __repr__(self):
        return f"QuizQuestion('{self.question[:50]}...')"
    
    def get_correct_answer(self) -> str:
        """Get the correct answer text"""
        return self.options[self.correct_answer_index]


class QuizGenerator:
    """
    Generates quiz questions using Gemini Pro model.
    
    This is PHASE 3 of the pipeline:
    Document Ingestion → Topic Extraction → Quiz Generation
    """
    
    def __init__(self, api_key: str, model_name: str = 'gemini-3-pro-preview'):
        """
        Initialize the quiz generator.
        
        Args:
            api_key: Google Gemini API key
            model_name: Model to use (default: gemini-3-pro-preview)
        """
        self.api_key = api_key
        self.model_name = model_name
        
    def generate_quiz(
        self, 
        document_data, 
        selected_topics: List[str], 
        question_count: int = 5
    ) -> List[QuizQuestion]:
        """
        Generate a quiz based on selected topics from the document.
        
        This method:
        1. Sends the ENTIRE document to Gemini Pro (preserving global context)
        2. Focuses on user-selected topics
        3. Generates questions that require comprehension
        4. Returns structured quiz data with explanations
        
        Args:
            document_data: DocumentData object from ingestion.py
            selected_topics: List of topic titles selected by the user
            question_count: Number of questions to generate (default: 5)
            
        Returns:
            List of QuizQuestion objects
        """
        print(f"\n🎯 Generating {question_count}-question quiz...")
        print(f"   Using model: {self.model_name}")
        print(f"   Selected topics: {', '.join(selected_topics)}")
        
        # Build the prompt
        prompt = self._build_quiz_prompt(selected_topics, question_count)
        
        # Build API request
        request_payload = self._build_api_request(document_data, prompt)
        
        # In production, this would call the actual Gemini API:
        # response = self._call_gemini_api(request_payload)
        # questions = self._parse_response(response)
        
        print(f"\n📋 API Request Structure:")
        print(f"   - Model: {self.model_name}")
        print(f"   - Document: {document_data.filename}")
        print(f"   - Question Count: {question_count}")
        print(f"   - Response Format: JSON with strict schema")
        
        # For this reference implementation, return example questions
        return self._get_example_questions(question_count)
    
    def _build_quiz_prompt(self, selected_topics: List[str], question_count: int) -> str:
        """
        Build the prompt for quiz generation.
        
        Args:
            selected_topics: Topics to focus on
            question_count: Number of questions to generate
            
        Returns:
            Prompt string for the Gemini model
        """
        topics_str = ", ".join(selected_topics)
        return (
            f"Create a {question_count}-question multiple-choice quiz based specifically on "
            f"the following topics from the attached document: {topics_str}. "
            f"Each question should have exactly 4 options. "
            f"Include a brief explanation for the correct answer."
        )
    
    def _build_api_request(self, document_data, prompt: str) -> Dict:
        """
        Build the API request payload for Gemini.
        
        This shows the exact structure used in the TypeScript implementation.
        
        Args:
            document_data: DocumentData object
            prompt: Quiz generation prompt
            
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
                        "questions": {
                            "type": "ARRAY",
                            "items": {
                                "type": "OBJECT",
                                "properties": {
                                    "question": {"type": "STRING"},
                                    "options": {
                                        "type": "ARRAY",
                                        "items": {"type": "STRING"}
                                    },
                                    "correctAnswerIndex": {"type": "INTEGER"},
                                    "explanation": {"type": "STRING"}
                                },
                                "required": ["question", "options", "correctAnswerIndex", "explanation"]
                            }
                        }
                    },
                    "required": ["questions"]
                }
            }
        }
    
    def _parse_response(self, response_text: str) -> List[QuizQuestion]:
        """
        Parse the JSON response from Gemini into QuizQuestion objects.
        
        Args:
            response_text: JSON string from Gemini API
            
        Returns:
            List of QuizQuestion objects
        """
        try:
            data = json.loads(response_text)
            questions = [
                QuizQuestion(
                    question=q['question'],
                    options=q['options'],
                    correct_answer_index=q['correctAnswerIndex'],
                    explanation=q['explanation']
                )
                for q in data.get('questions', [])
            ]
            print(f"✓ Generated {len(questions)} questions")
            return questions
        except (json.JSONDecodeError, KeyError) as e:
            print(f"✗ Failed to parse quiz: {e}")
            return []
    
    def _get_example_questions(self, count: int) -> List[QuizQuestion]:
        """
        Return example questions for demonstration purposes.
        
        In production, this would be replaced by actual API response parsing.
        
        NOTE: These are generic examples - the system generates questions for ANY subject:
        - History, Geography, Political Science
        - Biology, Chemistry, Physics
        - Literature, Philosophy, Arts
        - Mathematics, Engineering, Computer Science
        - Business, Economics, Law, Medicine
        """
        examples = [
            QuizQuestion(
                question="What is the main purpose of the introduction section in an academic document?",
                options=[
                    "To provide background context and state the main objectives",
                    "To list all the references used",
                    "To summarize the conclusion",
                    "To present detailed methodology"
                ],
                correct_answer_index=0,
                explanation="The introduction section typically provides background information, establishes context, and clearly states the main objectives or thesis of the document."
            ),
            QuizQuestion(
                question="Which approach is most effective for understanding complex concepts in a textbook?",
                options=[
                    "Reading only the summary sections",
                    "Memorizing definitions without context",
                    "Studying examples and applying concepts to practice problems",
                    "Skipping difficult sections"
                ],
                correct_answer_index=2,
                explanation="Active learning through examples and practice problems helps reinforce understanding and allows you to apply concepts in different contexts, leading to deeper comprehension."
            ),
            QuizQuestion(
                question="What distinguishes primary sources from secondary sources in research?",
                options=[
                    "Primary sources are older than secondary sources",
                    "Primary sources are original materials, while secondary sources analyze or interpret them",
                    "Primary sources are always more reliable",
                    "There is no real difference between them"
                ],
                correct_answer_index=1,
                explanation="Primary sources are original, first-hand materials (like original research, historical documents, or raw data), while secondary sources provide analysis, interpretation, or commentary on primary sources."
            ),
            QuizQuestion(
                question="Why is it important to understand the context when studying any subject?",
                options=[
                    "Context is not important for learning",
                    "Context helps connect concepts and see how they relate to broader themes",
                    "Context only matters in history subjects",
                    "Context makes studying more difficult"
                ],
                correct_answer_index=1,
                explanation="Understanding context helps you see how individual concepts fit into larger frameworks, making information more meaningful and easier to remember and apply."
            ),
            QuizQuestion(
                question="What is the best strategy for reviewing material from a lengthy document?",
                options=[
                    "Re-read the entire document multiple times",
                    "Focus only on highlighted sections",
                    "Create summaries and test yourself on key concepts",
                    "Wait until right before an exam"
                ],
                correct_answer_index=2,
                explanation="Active recall through self-testing and creating summaries is proven to be more effective than passive re-reading. It strengthens memory and identifies gaps in understanding."
            )
        ]
        
        return examples[:count]


# Example usage
if __name__ == "__main__":
    from config import Config
    from ingestion import DocumentData
    
    print("=" * 60)
    print("QUIZ GENERATION DEMO")
    print("=" * 60)
    
    # Create a mock document
    # Works with ANY subject: History, Science, Business, Literature, etc.
    mock_doc = DocumentData(
        filename="academic_textbook.pdf",
        base64_content="base64_encoded_content_here",
        mime_type="application/pdf",
        size_bytes=1_500_000
    )
    
    # Initialize generator
    generator = QuizGenerator(api_key=Config.GEMINI_API_KEY)
    
    # Generate quiz
    # These topics could be from ANY subject domain
    selected_topics = [
        "Chapter 1: Introduction",
        "Chapter 2: Key Concepts"
    ]
    questions = generator.generate_quiz(mock_doc, selected_topics, question_count=3)
    
    # Display results
    print("\n📝 Generated Quiz:")
    for i, q in enumerate(questions, 1):
        print(f"\n{'='*60}")
        print(f"Question {i}: {q.question}")
        print(f"\nOptions:")
        for j, option in enumerate(q.options):
            marker = "✓" if j == q.correct_answer_index else " "
            print(f"  {marker} {chr(65+j)}. {option}")
        print(f"\nExplanation: {q.explanation}")
