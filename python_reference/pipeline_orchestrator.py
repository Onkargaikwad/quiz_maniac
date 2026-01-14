"""
Pipeline Orchestrator - Main Application Flow

This module ties together all phases of the QuizGenius AI pipeline:
COMPLETE END-TO-END WORKFLOW

Pipeline Phases:
1. INGESTION: Load and encode document
2. TOPIC EXTRACTION: Analyze document structure and extract topics
3. USER SELECTION: Present topics to user for selection (handled by UI)
4. QUIZ GENERATION: Create questions based on selected topics
5. QUIZ DELIVERY: Present quiz to user (handled by UI)

This orchestrator demonstrates the complete data flow and how all components
interact with each other.
"""

from typing import List, Optional
from ingestion import DocumentIngestion, DocumentData
from topic_extraction import TopicExtractor, DocumentSection
from quiz_generation import QuizGenerator, QuizQuestion
from config import Config


class QuizGeniusPipeline:
    """
    Main orchestrator for the QuizGenius AI application.
    
    This class coordinates all phases of the pipeline and manages the
    flow of data between components.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the pipeline with API credentials.
        
        Args:
            api_key: Google Gemini API key (defaults to Config.GEMINI_API_KEY)
        """
        self.api_key = api_key or Config.GEMINI_API_KEY
        self.topic_extractor = TopicExtractor(self.api_key)
        self.quiz_generator = QuizGenerator(self.api_key)
        
        # Pipeline state
        self.current_document: Optional[DocumentData] = None
        self.extracted_topics: List[DocumentSection] = []
        self.generated_quiz: List[QuizQuestion] = []
        
    def run_complete_pipeline(
        self, 
        document_path: str, 
        selected_topic_titles: Optional[List[str]] = None,
        question_count: int = 5
    ) -> List[QuizQuestion]:
        """
        Run the complete pipeline from document to quiz.
        
        This is the main entry point that demonstrates the full workflow:
        Document → Topics → Quiz
        
        Args:
            document_path: Path to the document file
            selected_topic_titles: List of topic titles to focus on (None = all topics)
            question_count: Number of questions to generate
            
        Returns:
            List of QuizQuestion objects
        """
        print("=" * 70)
        print("QUIZGENIUS AI PIPELINE - COMPLETE WORKFLOW")
        print("=" * 70)
        
        # PHASE 1: Document Ingestion
        print("\n" + "─" * 70)
        print("PHASE 1: DOCUMENT INGESTION")
        print("─" * 70)
        self.current_document = self._phase_1_ingestion(document_path)
        
        # PHASE 2: Topic Extraction
        print("\n" + "─" * 70)
        print("PHASE 2: TOPIC EXTRACTION (Gemini Flash)")
        print("─" * 70)
        self.extracted_topics = self._phase_2_topic_extraction()
        
        # PHASE 3: Topic Selection (simulated - in real app, user selects via UI)
        print("\n" + "─" * 70)
        print("PHASE 3: TOPIC SELECTION")
        print("─" * 70)
        selected_topics = self._phase_3_topic_selection(selected_topic_titles)
        
        # PHASE 4: Quiz Generation
        print("\n" + "─" * 70)
        print("PHASE 4: QUIZ GENERATION (Gemini Pro)")
        print("─" * 70)
        self.generated_quiz = self._phase_4_quiz_generation(selected_topics, question_count)
        
        # Pipeline Complete
        print("\n" + "=" * 70)
        print("✓ PIPELINE COMPLETE")
        print("=" * 70)
        print(f"Generated {len(self.generated_quiz)} questions from {len(selected_topics)} topics")
        
        return self.generated_quiz
    
    def _phase_1_ingestion(self, document_path: str) -> DocumentData:
        """
        Phase 1: Load and preprocess the document.
        
        Key Points:
        - Loads document from file system
        - Converts to base64 for API transmission
        - Detects MIME type
        - NO chunking - preserves global context
        
        Args:
            document_path: Path to document file
            
        Returns:
            DocumentData object
        """
        print("Loading document and converting to base64...")
        document = DocumentIngestion.load_document(document_path)
        print(f"✓ Document ready for processing")
        return document
    
    def _phase_2_topic_extraction(self) -> List[DocumentSection]:
        """
        Phase 2: Extract topics using Gemini Flash.
        
        Key Points:
        - Sends ENTIRE document to Gemini (1M+ token window)
        - Uses Flash model for speed and structural analysis
        - Identifies major topics, chapters, sections
        - Creates hierarchical topic map
        
        Returns:
            List of DocumentSection objects
        """
        if not self.current_document:
            raise ValueError("No document loaded. Run phase 1 first.")
        
        print("Analyzing document structure with Gemini Flash...")
        topics = self.topic_extractor.extract_topics(self.current_document)
        
        print(f"\n✓ Extracted {len(topics)} topics:")
        for i, topic in enumerate(topics, 1):
            print(f"   {i}. {topic.title}")
        
        return topics
    
    def _phase_3_topic_selection(
        self, 
        selected_titles: Optional[List[str]] = None
    ) -> List[str]:
        """
        Phase 3: Select topics for quiz generation.
        
        In the real application, this is done via the UI where the user
        sees all extracted topics and selects which ones to focus on.
        
        Key Points:
        - Prevents information overload
        - Allows focused learning
        - User controls quiz scope
        
        Args:
            selected_titles: List of topic titles to use (None = use all)
            
        Returns:
            List of selected topic titles
        """
        if not self.extracted_topics:
            raise ValueError("No topics extracted. Run phase 2 first.")
        
        if selected_titles is None:
            # Use all topics
            selected = [topic.title for topic in self.extracted_topics]
            print(f"No specific topics selected - using all {len(selected)} topics")
        else:
            # Use specified topics
            selected = selected_titles
            print(f"User selected {len(selected)} topics:")
            for title in selected:
                print(f"   • {title}")
        
        return selected
    
    def _phase_4_quiz_generation(
        self, 
        selected_topics: List[str], 
        question_count: int
    ) -> List[QuizQuestion]:
        """
        Phase 4: Generate quiz using Gemini Pro.
        
        Key Points:
        - Sends ENTIRE document again (maintains global context)
        - Focuses on user-selected topics
        - Uses Pro model for deeper reasoning
        - Generates comprehension-based questions
        - Includes explanations for learning
        
        Args:
            selected_topics: List of topic titles to focus on
            question_count: Number of questions to generate
            
        Returns:
            List of QuizQuestion objects
        """
        if not self.current_document:
            raise ValueError("No document loaded. Run phase 1 first.")
        
        print(f"Generating {question_count} questions with Gemini Pro...")
        quiz = self.quiz_generator.generate_quiz(
            self.current_document,
            selected_topics,
            question_count
        )
        
        print(f"\n✓ Generated {len(quiz)} questions")
        return quiz
    
    def display_quiz(self):
        """
        Display the generated quiz in a readable format.
        
        This is a helper method for demonstration purposes.
        In the real app, the UI handles quiz presentation.
        """
        if not self.generated_quiz:
            print("No quiz generated yet.")
            return
        
        print("\n" + "=" * 70)
        print("GENERATED QUIZ")
        print("=" * 70)
        
        for i, question in enumerate(self.generated_quiz, 1):
            print(f"\n{'─' * 70}")
            print(f"Question {i}/{len(self.generated_quiz)}")
            print(f"{'─' * 70}")
            print(f"\n{question.question}\n")
            
            for j, option in enumerate(question.options):
                marker = "→" if j == question.correct_answer_index else " "
                print(f"  {marker} {chr(65+j)}. {option}")
            
            print(f"\n💡 Explanation: {question.explanation}")


def main():
    """
    Main function demonstrating the complete pipeline.
    
    This shows how all components work together in a real scenario.
    """
    try:
        # Initialize pipeline
        pipeline = QuizGeniusPipeline()
        
        # Run complete workflow
        # Note: Replace with actual document path
        # Works with ANY subject: History, Biology, Business, Law, etc.
        questions = pipeline.run_complete_pipeline(
            document_path="sample_document.pdf",
            selected_topic_titles=[
                "Chapter 1: Introduction",
                "Chapter 2: Key Concepts"
            ],
            question_count=3
        )
        
        # Display the quiz
        pipeline.display_quiz()
        
    except FileNotFoundError:
        print("\n✗ Error: Document not found")
        print("To run this demo, place a PDF file named 'sample_document.pdf' in this directory")
    except Exception as e:
        print(f"\n✗ Pipeline error: {e}")


if __name__ == "__main__":
    main()
