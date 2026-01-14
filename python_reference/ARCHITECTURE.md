# QuizGenius AI - Architecture & Technical Decisions

**Document Purpose:** This document explains the key architectural decisions and technical logic for the QuizGenius AI pipeline. It is designed for technical review and understanding of the system's design.

---

## 📋 Executive Summary

QuizGenius AI transforms any PDF document (regardless of subject matter) into interactive quizzes using Google's Gemini AI models. The system is **domain-agnostic** and works with:
- Academic textbooks (Science, History, Literature, Mathematics, etc.)
- Professional documents (Business, Law, Medicine, Engineering)
- Research papers and technical documentation
- Any other educational or training materials

---

## 🏗️ System Architecture

### High-Level Pipeline Flow

```
┌────────────────────────────────────────────────────────────────┐
│                     USER UPLOADS DOCUMENT                      │
│              (Any subject: History, Biology, etc.)             │
└────────────────────────────────────────────────────────────────┘
                              ↓
┌────────────────────────────────────────────────────────────────┐
│ PHASE 1: DOCUMENT INGESTION (ingestion.py)                    │
│ ─────────────────────────────────────────────────────────────  │
│ • Load PDF/TXT/DOCX from file system                          │
│ • Convert to base64 encoding (for API transmission)           │
│ • Detect MIME type automatically                              │
│ • ⚠️ NO CHUNKING - Send entire document as-is                 │
│                                                                │
│ Output: DocumentData(base64, mimeType, filename, size)        │
└────────────────────────────────────────────────────────────────┘
                              ↓
┌────────────────────────────────────────────────────────────────┐
│ PHASE 2: TOPIC EXTRACTION (topic_extraction.py)               │
│ ─────────────────────────────────────────────────────────────  │
│ Model: gemini-3-flash-preview                                 │
│                                                                │
│ • Send ENTIRE document to Gemini Flash (1M+ token window)     │
│ • AI analyzes document structure (chapters, sections, themes) │
│ • Extract major topics with titles and descriptions           │
│ • Return structured JSON list of topics                       │
│                                                                │
│ Why Flash? Fast, efficient at structural analysis             │
│                                                                │
│ Output: List[DocumentSection(title, description)]             │
└────────────────────────────────────────────────────────────────┘
                              ↓
┌────────────────────────────────────────────────────────────────┐
│ PHASE 3: USER TOPIC SELECTION (UI Layer)                      │
│ ─────────────────────────────────────────────────────────────  │
│ • Display all extracted topics to user                        │
│ • User selects which topics to focus on                       │
│ • Prevents information overload for large documents           │
│                                                                │
│ Output: List[selected_topic_titles]                           │
└────────────────────────────────────────────────────────────────┘
                              ↓
┌────────────────────────────────────────────────────────────────┐
│ PHASE 4: QUIZ GENERATION (quiz_generation.py)                 │
│ ─────────────────────────────────────────────────────────────  │
│ Model: gemini-3-pro-preview                                   │
│                                                                │
│ • Send ENTIRE document AGAIN to Gemini Pro                    │
│ • Focus on user-selected topics                               │
│ • Generate comprehension-based multiple-choice questions      │
│ • Create logical distractors (wrong answers)                  │
│ • Provide detailed explanations for correct answers           │
│                                                                │
│ Why Pro? Deeper reasoning for high-quality questions          │
│                                                                │
│ Output: List[QuizQuestion(question, options, answer, explanation)] │
└────────────────────────────────────────────────────────────────┘
                              ↓
┌────────────────────────────────────────────────────────────────┐
│                    QUIZ DELIVERED TO USER                      │
└────────────────────────────────────────────────────────────────┘
```

---

## 🔑 Critical Architectural Decision: NO CHUNKING

### The Problem with Traditional RAG Systems

Most document processing systems use **chunking** - breaking documents into small pieces:

```
Traditional Approach (NOT used here):
Document → Split into 500-word chunks → Process each chunk separately
```

**Problems with chunking:**
- ❌ Breaks conceptual connections across pages
- ❌ A concept on page 5 can't reference information on page 190
- ❌ Loses "global context" of the document
- ❌ Results in lower-quality questions that miss relationships

### Our Solution: Leverage Gemini's Native Long Context

```
Our Approach:
Document → Send ENTIRE document to Gemini → Process with full context
```

**Why this works:**
- ✅ Gemini supports **1 million+ token context window**
- ✅ Typical 200-page PDF = 50,000-100,000 tokens (well within limit)
- ✅ Preserves relationships between concepts across the entire document
- ✅ AI understands how page 5 relates to page 190
- ✅ Results in higher-quality, context-aware questions

### Code Implementation

See `ingestion.py` - **no chunking logic exists**:

```python
# We simply load and encode the entire document
def load_document(file_path: str) -> DocumentData:
    with open(path, 'rb') as file:
        file_content = file.read()  # Read ENTIRE file
        base64_content = base64.b64encode(file_content).decode('utf-8')
    
    # Return as single unit - NO chunking
    return DocumentData(base64_content, mime_type, filename, size)
```

---

## 🤖 Two-Model Strategy

### Why Use Two Different Models?

| Phase | Model | Reason |
|-------|-------|--------|
| **Topic Extraction** | `gemini-3-flash-preview` | Fast, efficient at structural analysis. Quickly identifies chapters, sections, themes. Optimized for speed. |
| **Quiz Generation** | `gemini-3-pro-preview` | Deeper reasoning capabilities. Creates comprehension-based questions (not just keyword matching). Better at generating challenging distractors. |

**Trade-off:** Speed vs. Quality
- Flash for quick structural tasks
- Pro for quality content generation

---

## 📊 Data Flow

### Phase 1: Ingestion

```python
Input:  file_path = "biology_textbook.pdf"
        ↓
Process: Load file → Convert to base64 → Detect MIME type
        ↓
Output: DocumentData(
            base64_content="JVBERi0xLjQKJeLjz9...",
            mime_type="application/pdf",
            filename="biology_textbook.pdf",
            size_bytes=2_500_000
        )
```

### Phase 2: Topic Extraction

```python
Input:  DocumentData (from Phase 1)
        ↓
API Call to Gemini Flash:
{
    "model": "gemini-3-flash-preview",
    "contents": [
        {
            "parts": [
                {"inlineData": {"data": base64, "mimeType": "application/pdf"}},
                {"text": "Analyze this document and identify major topics..."}
            ]
        }
    ],
    "config": {
        "responseMimeType": "application/json",
        "responseSchema": { /* Structured schema */ }
    }
}
        ↓
Output: [
    DocumentSection(
        title="Cell Structure and Function",
        description="Overview of cellular components and their roles"
    ),
    DocumentSection(
        title="Genetics and DNA",
        description="Principles of heredity and molecular genetics"
    ),
    ...
]
```

### Phase 3: Topic Selection

```python
Input:  All extracted topics
        ↓
User selects: ["Cell Structure and Function", "Genetics and DNA"]
        ↓
Output: selected_topics = ["Cell Structure and Function", "Genetics and DNA"]
```

### Phase 4: Quiz Generation

```python
Input:  DocumentData + selected_topics
        ↓
API Call to Gemini Pro:
{
    "model": "gemini-3-pro-preview",
    "contents": [
        {
            "parts": [
                {"inlineData": {"data": base64, "mimeType": "application/pdf"}},
                {"text": "Create a 5-question quiz on: Cell Structure, Genetics..."}
            ]
        }
    ],
    "config": {
        "responseMimeType": "application/json",
        "responseSchema": { /* Quiz question schema */ }
    }
}
        ↓
Output: [
    QuizQuestion(
        question="What is the primary function of mitochondria?",
        options=["Energy production", "Protein synthesis", ...],
        correct_answer_index=0,
        explanation="Mitochondria are the powerhouse of the cell..."
    ),
    ...
]
```

---

## 🎯 Domain-Agnostic Design

### How It Works for ANY Subject

The prompts are intentionally **generic** and don't mention specific subjects:

**Topic Extraction Prompt:**
```
"Analyze this document and identify the major topics or sections. 
For each topic, provide a short title and a one-sentence summary 
of what it covers."
```

**Quiz Generation Prompt:**
```
"Create a {count}-question multiple-choice quiz based specifically 
on the following topics from the attached document: {topics}. 
Each question should have exactly 4 options. Include a brief 
explanation for the correct answer."
```

### Examples Across Domains

| Subject | Topics Extracted | Quiz Generated |
|---------|-----------------|----------------|
| **Biology** | Cell Structure, Genetics, Evolution | Questions on cellular processes, DNA, natural selection |
| **History** | World War I, Cold War, Industrial Revolution | Questions on historical events, causes, impacts |
| **Business** | Marketing Strategies, Financial Analysis, Operations | Questions on business concepts, case studies |
| **Law** | Constitutional Law, Contract Law, Torts | Questions on legal principles, precedents |

**The AI adapts to the content automatically** - no subject-specific configuration needed.

---

## 🔒 JSON Schema Enforcement

### Why Use Strict Schemas?

```python
"responseSchema": {
    "type": "OBJECT",
    "properties": {
        "questions": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "question": {"type": "STRING"},
                    "options": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "correctAnswerIndex": {"type": "INTEGER"},
                    "explanation": {"type": "STRING"}
                },
                "required": ["question", "options", "correctAnswerIndex", "explanation"]
            }
        }
    }
}
```

**Benefits:**
- ✅ Guaranteed parseable JSON output
- ✅ Type-safe data structures
- ✅ Minimizes errors with complex documents
- ✅ No need for error-prone text parsing

---

## 📈 Scalability Considerations

### Document Size Limits

| Document Size | Token Count (approx) | Status |
|---------------|---------------------|--------|
| 50 pages | 12,500 - 25,000 | ✅ Excellent |
| 100 pages | 25,000 - 50,000 | ✅ Excellent |
| 200 pages | 50,000 - 100,000 | ✅ Good |
| 500 pages | 125,000 - 250,000 | ✅ Supported |
| 1000+ pages | 250,000+ | ⚠️ May need optimization |

**For extremely large documents (>1M tokens):**
- Extract Table of Contents first
- Let user select specific chapters
- Process only selected chapters

---

## 🛠️ Technology Stack

### Python Reference Implementation
- **Language:** Python 3.8+
- **AI SDK:** `google-generativeai`
- **Environment:** `python-dotenv` for config
- **Data Handling:** Native Python dataclasses

### Production TypeScript Implementation
- **Framework:** React + TypeScript
- **Build Tool:** Vite
- **AI SDK:** `@google/genai`
- **Styling:** Vanilla CSS (no framework dependencies)

---

## 🔄 Error Handling Strategy

Each phase includes error handling:

```python
try:
    data = JSON.parse(response.text)
    return data.sections
except (json.JSONDecodeError, KeyError) as e:
    print(f"Failed to parse: {e}")
    return []  # Graceful degradation
```

**Philosophy:** Fail gracefully, provide feedback, allow retry.

---

## 📝 Code Organization

```
python_reference/
├── config.py                 # Environment & API configuration
├── ingestion.py              # Phase 1: Document loading (NO chunking)
├── topic_extraction.py       # Phase 2: Topic analysis (Gemini Flash)
├── quiz_generation.py        # Phase 3: Quiz creation (Gemini Pro)
├── pipeline_orchestrator.py  # Main coordinator - ties everything together
├── requirements.txt          # Python dependencies
└── ARCHITECTURE.md          # This document
```

**Each module is self-contained** with clear responsibilities and can be tested independently.

---

## 🚀 Future Enhancements

Potential improvements without changing core architecture:

1. **Caching:** Cache topic extraction results for same document
2. **Batch Processing:** Generate quizzes for multiple documents
3. **Difficulty Levels:** Add easy/medium/hard question generation
4. **Question Types:** Support true/false, fill-in-blank, etc.
5. **Multi-language:** Support documents in different languages

---

## 📞 Key Takeaways for Management

1. **No Chunking = Better Quality:** We leverage Gemini's 1M+ token window to preserve document context
2. **Domain-Agnostic:** Works with ANY subject without configuration
3. **Two-Model Strategy:** Flash for speed (topics), Pro for quality (quiz)
4. **Scalable:** Handles documents up to 200+ pages efficiently
5. **Production-Ready:** TypeScript implementation mirrors this Python reference

---

**Document Version:** 1.0  
**Last Updated:** 2026-01-14  
**Author:** QuizGenius AI Development Team
