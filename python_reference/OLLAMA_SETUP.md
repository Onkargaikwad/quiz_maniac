# Using Ollama with QuizGenius AI

This guide explains how to use **local Ollama models** instead of Google Gemini for complete privacy and offline operation.

---

## 🎯 Why Use Ollama?

| Benefit | Description |
|---------|-------------|
| **100% Private** | All processing happens locally on your machine |
| **No API Costs** | Completely free to use |
| **Offline** | Works without internet connection |
| **Full Control** | Choose and customize your models |

---

## ⚠️ Important Limitations

| Limitation | Impact | Solution |
|------------|--------|----------|
| **Smaller Context Window** | 8K-128K tokens vs Gemini's 1M+ | May need to chunk large documents |
| **Hardware Dependent** | Speed depends on your CPU/GPU | Use smaller models or upgrade hardware |
| **Model Quality** | Varies by model choice | Use llama3.1:70b for best results |

---

## 📋 Prerequisites

### 1. Verify Ollama Installation

```bash
# Check if Ollama is installed
ollama --version

# If not installed, download from: https://ollama.ai
```

### 2. Pull Recommended Models

```bash
# For most users (good balance of speed and quality)
ollama pull llama3.1:8b

# If you have a powerful GPU (best quality)
ollama pull llama3.1:70b

# Alternative: Fast and efficient
ollama pull mistral:7b

# Alternative: Great for structured output
ollama pull qwen2.5:14b
```

### 3. Start Ollama Server

```bash
# Start the Ollama service
ollama serve
```

Keep this terminal open while using the application.

---

## 🚀 Quick Start

### Option 1: Using Python Script

```python
from ollama_service import OllamaService, OllamaConfig

# Initialize with default settings
service = OllamaService()

# Or customize configuration
config = OllamaConfig(
    topic_model="llama3.1:8b",      # Fast for topic extraction
    quiz_model="llama3.1:70b",      # High quality for quiz generation
    timeout=600                      # 10 minutes for large docs
)
service = OllamaService(config)

# Extract text from your PDF first (use PyPDF2 or similar)
with open("document.pdf", "rb") as f:
    # Extract text using your preferred PDF library
    text_content = extract_text_from_pdf(f)  # You need to implement this

# Extract topics
topics = service.extract_topics_from_text(text_content)

# Generate quiz
topic_titles = [t['title'] for t in topics]
questions = service.generate_quiz_from_text(
    text_content,
    topic_titles[:3],  # Select first 3 topics
    question_count=5
)
```

### Option 2: Test with Sample Text

```bash
cd python_reference
python ollama_service.py
```

This will run the example in the script to verify everything works.

---

## 🔧 Configuration Options

### Model Selection

Choose models based on your hardware:

| Hardware | Recommended Model | Context Window | Speed |
|----------|------------------|----------------|-------|
| **CPU Only** | `llama3.1:8b` | 128K tokens | Moderate |
| **GPU 8GB+** | `llama3.1:70b` | 128K tokens | Fast |
| **GPU 16GB+** | `qwen2.5:72b` | 128K tokens | Very Fast |

### Custom Configuration

```python
config = OllamaConfig(
    base_url="http://localhost:11434",  # Default Ollama URL
    topic_model="mistral:7b",           # Fast model for topics
    quiz_model="llama3.1:70b",          # Quality model for quiz
    timeout=300                          # 5 minutes timeout
)
```

---

## 📊 Handling Large Documents

### Problem: Context Window Limits

Unlike Gemini (1M+ tokens), Ollama models typically support 8K-128K tokens.

**A 200-page PDF ≈ 50K-100K tokens** → May exceed some models' limits

### Solution: Smart Chunking

```python
def chunk_document(text: str, max_chars: int = 50000) -> List[str]:
    """
    Split document into manageable chunks.
    
    Args:
        text: Full document text
        max_chars: Maximum characters per chunk
        
    Returns:
        List of text chunks
    """
    chunks = []
    current_chunk = ""
    
    # Split by paragraphs to maintain context
    paragraphs = text.split('\n\n')
    
    for para in paragraphs:
        if len(current_chunk) + len(para) < max_chars:
            current_chunk += para + "\n\n"
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = para + "\n\n"
    
    if current_chunk:
        chunks.append(current_chunk)
    
    return chunks

# Use chunking for large documents
chunks = chunk_document(full_text, max_chars=40000)

# Extract topics from each chunk
all_topics = []
for i, chunk in enumerate(chunks):
    print(f"Processing chunk {i+1}/{len(chunks)}...")
    topics = service.extract_topics_from_text(chunk)
    all_topics.extend(topics)

# Deduplicate similar topics
unique_topics = deduplicate_topics(all_topics)
```

---

## 🔄 Hybrid Approach (Recommended)

Use both Gemini and Ollama based on document size and privacy needs:

```python
def get_ai_service(document_size: int, privacy_mode: bool):
    """
    Choose AI service based on requirements.
    
    Args:
        document_size: Size of document in bytes
        privacy_mode: Whether privacy is required
        
    Returns:
        Appropriate AI service
    """
    # Large documents (>50 pages) → Use Gemini for better context handling
    # Unless privacy is critical
    if document_size > 1_000_000 and not privacy_mode:
        return GeminiService()
    
    # Privacy-sensitive or smaller documents → Use Ollama
    return OllamaService()
```

---

## 🎨 PDF Text Extraction

Ollama works with **text**, not binary PDFs. You need to extract text first:

### Using PyPDF2

```bash
pip install PyPDF2
```

```python
import PyPDF2

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from PDF file"""
    text = ""
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            text += page.extract_text() + "\n\n"
    return text
```

### Using pdfplumber (Better for complex PDFs)

```bash
pip install pdfplumber
```

```python
import pdfplumber

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from PDF with better formatting"""
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n\n"
    return text
```

---

## 🧪 Testing Your Setup

### 1. Verify Ollama is Running

```bash
curl http://localhost:11434/api/tags
```

Should return a list of available models.

### 2. Test Topic Extraction

```bash
cd python_reference
python -c "from ollama_service import OllamaService; s = OllamaService(); print('✓ Ollama is working!')"
```

### 3. Run Full Example

```bash
python ollama_service.py
```

---

## 📈 Performance Comparison

| Metric | Gemini (Cloud) | Ollama (Local) |
|--------|----------------|----------------|
| **Speed (50-page doc)** | 5-10 seconds | 30-120 seconds |
| **Context Window** | 1M+ tokens | 8K-128K tokens |
| **Cost** | ~$0.01-0.10 per doc | Free |
| **Privacy** | Data sent to Google | 100% local |
| **Internet Required** | Yes | No |
| **Quality** | Excellent | Good to Excellent* |

*Quality depends on model choice and hardware

---

## 🛠️ Troubleshooting

### Error: "Cannot connect to Ollama"

**Solution:**
```bash
# Make sure Ollama is running
ollama serve

# Check if port 11434 is available
netstat -an | grep 11434
```

### Error: "Model not found"

**Solution:**
```bash
# Pull the required model
ollama pull llama3.1:8b
```

### Slow Performance

**Solutions:**
1. Use a smaller model: `mistral:7b` instead of `llama3.1:70b`
2. Reduce document size by chunking
3. Upgrade hardware (add GPU)
4. Reduce `question_count` parameter

### Out of Memory

**Solutions:**
1. Use quantized models (e.g., `llama3.1:8b-q4_0`)
2. Reduce context window by chunking documents
3. Close other applications
4. Use a smaller model

---

## 📚 Recommended Models by Use Case

### For Topic Extraction (Speed Priority)
- `mistral:7b` - Fast and efficient
- `llama3.1:8b` - Good balance

### For Quiz Generation (Quality Priority)
- `llama3.1:70b` - Best quality (needs GPU)
- `qwen2.5:14b` - Great structured output
- `llama3.1:8b` - Good for most use cases

### For Both (Balanced)
- `llama3.1:8b` - Best all-around choice
- `mistral:7b` - If speed is critical

---

## 🔗 Additional Resources

- **Ollama Documentation:** https://ollama.ai/docs
- **Model Library:** https://ollama.ai/library
- **GitHub:** https://github.com/ollama/ollama

---

## ✅ Summary

**Use Ollama when:**
- ✅ Privacy is critical (medical, legal, confidential documents)
- ✅ Working offline
- ✅ Want to avoid API costs
- ✅ Documents are <50 pages

**Use Gemini when:**
- ✅ Documents are very large (100+ pages)
- ✅ Need fastest processing
- ✅ Don't have powerful local hardware
- ✅ Privacy is not a concern

**Best Approach:** Support both and let users choose!
