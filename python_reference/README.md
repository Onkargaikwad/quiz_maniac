# QuizGenius AI - Python Reference Implementation

This directory contains a **Python reference implementation** that mirrors the structure and flow of the main TypeScript/React QuizGenius AI application. These Python scripts are designed to help you understand the pipeline architecture and data flow.

## 📁 Project Structure

```
python_reference/
├── config.py                    # Configuration and environment setup
├── ingestion.py                 # Phase 1: Document loading and encoding
├── topic_extraction.py          # Phase 2: Topic analysis with Gemini Flash
├── quiz_generation.py           # Phase 3: Quiz creation with Gemini Pro
├── pipeline_orchestrator.py     # Main orchestrator - ties everything together
└── requirements.txt             # Python dependencies
```

## 🔄 Pipeline Flow

The QuizGenius AI application follows this workflow:

```
┌─────────────────────────────────────────────────────────────────┐
│                    QUIZGENIUS AI PIPELINE                       │
└─────────────────────────────────────────────────────────────────┘

1. DOCUMENT INGESTION (ingestion.py)
   ↓
   • User uploads document (PDF, TXT, DOCX, etc.)
   • Convert to base64 encoding
   • Detect MIME type
   • NO chunking - preserve global context
   ↓
   
2. TOPIC EXTRACTION (topic_extraction.py)
   ↓
   • Send ENTIRE document to Gemini Flash
   • Model: gemini-3-flash-preview
   • Extract major topics/sections
   • Create hierarchical topic map
   ↓
   
3. TOPIC SELECTION (UI Layer)
   ↓
   • Display extracted topics to user
   • User selects topics of interest
   • Prevents information overload
   ↓
   
4. QUIZ GENERATION (quiz_generation.py)
   ↓
   • Send ENTIRE document to Gemini Pro
   • Model: gemini-3-pro-preview
   • Focus on selected topics
   • Generate comprehension-based questions
   • Include detailed explanations
   ↓
   
5. QUIZ DELIVERY (UI Layer)
   ↓
   • Present questions to user
   • Track answers and score
   • Show explanations for learning
```

## 📚 Module Descriptions

### 1. `config.py`
**Purpose:** Environment configuration and API setup

- Loads API keys from `.env` file
- Defines model names (Flash for topics, Pro for quiz)
- Sets context window limits
- Validates configuration

### 2. `ingestion.py`
**Purpose:** Document loading and preprocessing (Phase 1)

**Key Features:**
- Supports multiple formats: PDF, TXT, DOCX, images
- Converts documents to base64 for API transmission
- Auto-detects MIME types
- **No chunking** - preserves global context using Gemini's 1M+ token window

**Main Class:** `DocumentIngestion`
- `load_document(file_path)` - Load and encode a document
- `from_base64_string()` - Create from existing base64 (for web uploads)

### 3. `topic_extraction.py`
**Purpose:** Topic analysis using Gemini Flash (Phase 2)

**Key Features:**
- Uses `gemini-3-flash-preview` for speed and efficiency
- Analyzes entire document structure
- Identifies chapters, sections, themes
- Returns structured JSON with titles and descriptions

**Main Class:** `TopicExtractor`
- `extract_topics(document_data)` - Extract topics from document
- Uses JSON schema for structured output

**Why Flash Model?**
- Highly efficient at processing large text
- Excels at structural analysis
- Fast response times for better UX

### 4. `quiz_generation.py`
**Purpose:** Quiz creation using Gemini Pro (Phase 3)

**Key Features:**
- Uses `gemini-3-pro-preview` for deeper reasoning
- Generates high-quality multiple-choice questions
- Creates logical distractors (incorrect options)
- Provides detailed explanations

**Main Class:** `QuizGenerator`
- `generate_quiz(document_data, selected_topics, question_count)` - Generate quiz

**Why Pro Model?**
- Deeper reasoning capabilities
- Ensures questions require comprehension, not just keyword matching
- Better at creating challenging distractors

### 5. `pipeline_orchestrator.py`
**Purpose:** Main application coordinator

**Key Features:**
- Ties all phases together
- Manages pipeline state
- Demonstrates complete end-to-end flow

**Main Class:** `QuizGeniusPipeline`
- `run_complete_pipeline()` - Execute full workflow
- `display_quiz()` - Show generated quiz

## 🚀 How to Run

### Prerequisites

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up environment variables:**
Create a `.env` file in the `python_reference` directory:
```
API_KEY=your_google_gemini_api_key_here
```

### Running Individual Modules

Each module can be run independently for testing:

```bash
# Test document ingestion
python ingestion.py

# Test topic extraction
python topic_extraction.py

# Test quiz generation
python quiz_generation.py

# Run complete pipeline
python pipeline_orchestrator.py
```

### Running the Complete Pipeline

```python
from pipeline_orchestrator import QuizGeniusPipeline

# Initialize pipeline
pipeline = QuizGeniusPipeline()

# Run complete workflow
questions = pipeline.run_complete_pipeline(
    document_path="path/to/your/document.pdf",
    selected_topic_titles=["Topic 1", "Topic 2"],
    question_count=5
)

# Display quiz
pipeline.display_quiz()
```

## 🎯 Key Architecture Decisions

### 1. No Manual Chunking
**Decision:** Send entire documents to Gemini instead of chunking

**Rationale:**
- Gemini supports 1M+ token context window
- Typical 200-page document = 50K-100K tokens (well within limit)
- Preserves "global context" - relationships across pages
- Traditional chunking breaks conceptual connections

### 2. Two-Model Strategy
**Decision:** Use Flash for topics, Pro for quiz

**Rationale:**
- **Flash:** Fast structural analysis, good for topic extraction
- **Pro:** Deeper reasoning, better for quality question generation
- Balances speed and quality

### 3. Hierarchical Topic Analysis
**Decision:** Extract topics first, then let user select

**Rationale:**
- Prevents information overload
- Allows focused learning
- Better user experience for large documents

### 4. JSON Schema Enforcement
**Decision:** Use strict response schemas for API calls

**Rationale:**
- Ensures parseable, structured output
- Minimizes errors with complex documents
- Type-safe data flow

## 🔗 Relationship to Main Application

This Python reference implementation mirrors the TypeScript application:

| Python Module | TypeScript Equivalent |
|--------------|----------------------|
| `config.py` | Environment variables in Vite config |
| `ingestion.py` | `FileUpload.tsx` component |
| `topic_extraction.py` | `geminiService.ts` - `extractTopics()` |
| `quiz_generation.py` | `geminiService.ts` - `generateQuiz()` |
| `pipeline_orchestrator.py` | `App.tsx` - main application logic |

## 📖 Learning Path

To understand the application:

1. **Start with `pipeline_orchestrator.py`** - See the big picture
2. **Read `ingestion.py`** - Understand document loading
3. **Study `topic_extraction.py`** - Learn topic analysis
4. **Explore `quiz_generation.py`** - See quiz creation
5. **Review `config.py`** - Understand configuration

## 🛠️ Extending the Pipeline

### Adding New Document Formats

Edit `ingestion.py`:
```python
SUPPORTED_FORMATS = {
    '.pdf': 'application/pdf',
    '.your_format': 'mime/type',  # Add here
}
```

### Changing Question Count

```python
pipeline.run_complete_pipeline(
    document_path="doc.pdf",
    question_count=10  # Adjust here
)
```

### Using Different Models

Edit `config.py`:
```python
TOPIC_EXTRACTION_MODEL = 'your-model-name'
QUIZ_GENERATION_MODEL = 'your-model-name'
```

## 📝 Notes

- This is a **reference implementation** for understanding the architecture
- The actual production app is in TypeScript/React (parent directory)
- These Python scripts demonstrate the **data flow and API structure**
- For production use, refer to the TypeScript implementation

## 🤝 Contributing

When modifying the pipeline:
1. Keep Python reference in sync with TypeScript implementation
2. Update this README if adding new modules
3. Add comprehensive docstrings to new functions
4. Test with various document types and sizes

## 📄 License

Part of the QuizGenius AI project.
