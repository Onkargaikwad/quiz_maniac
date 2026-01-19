
# QuizGenius AI: Technical Overview

QuizGenius AI transforms lengthy documents into interactive quizzes using state-of-the-art Generative AI.

## 🏆 Recommended Model Selection

For 1,000-page documents, choosing the right model is critical for accuracy and cost-efficiency.

### ☁️ Option A: Google Gemini (Cloud) - *Best for 1,000+ Pages*
This is the **default and recommended** path for massive documents because it can "see" the entire file at once.

*   **Extraction:** `gemini-3-flash-preview` 
    *   *Reason:* Fast and inexpensive for the initial full-sweep scan.
*   **Generation:** `gemini-3-pro-preview` 
    *   *Reason:* Higher intelligence for complex question logic and educational explanations.

### 🏠 Option B: Ollama (Local) - *Best for Privacy & No Costs*
To process 1,000 pages locally, you must use a **RAG (Retrieval-Augmented Generation)** approach, as local hardware cannot fit 1,000 pages in memory simultaneously.

*   **Extraction:** `llama3.1:8b` (or `70b` for 24GB+ VRAM)
    *   *Reason:* Supports 128k context window, allowing for very large "chunks" during extraction.
*   **Generation:** `command-r:35b` 
    *   *Reason:* Specifically optimized for document reasoning and long-context accuracy.

---

## 💰 Cost Computation (1,000 Page Example)

Processing large documents incurs costs based on "Tokens." Here is a breakdown for a **1,000-page PDF** (~750,000 tokens):

| Phase | Model | Approx. Cost (Input) | Total for 1k Pages |
| :--- | :--- | :--- | :--- |
| **Topic Extraction** | Gemini 3 Flash | $0.15 / 1M tokens | ~$0.11 |
| **Quiz Generation** | Gemini 3 Pro | $2.50 / 1M tokens | ~$1.87 |
| **Total Cloud Run** | - | - | **~$1.98 USD** |
| **Ollama (Local)** | Llama 3.1 / Command R | **$0.00** | **Free (Local Hardware)** |

---

## 📄 Handling Large Documents (200+ Pages)

### 1. Native Long Context (Gemini Only)
Gemini 3 models feature a context window of 1M+ tokens. This is the "Secret Sauce." It allows the model to correlate page 5 with page 995 without losing track of the subject matter.

### 2. Full-Sweep Prompting
Our system uses "Completionist Prompting." We explicitly tell the AI: *"Do not stop after the first 10 pages. You must provide a map of the entire document through to the end."*

### 3. Semantic Chunking for Local
When using Ollama, we recommend **Semantic Chunking**. Instead of cutting the document by word count, we cut it by **Chapter/Topic boundaries**, ensuring the Local LLM doesn't get confused by "broken" context.

## 🚀 Performance Optimization
*   **Direct Multi-modal Ingestion:** The AI analyzes the PDF directly (images and text together) rather than a low-quality text-only scrape.
*   **Strict JSON Schema:** Guarantees that the output is always compatible with the QuizGenius UI.
