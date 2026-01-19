
import { QuizQuestion, DocumentSection, FileData } from "../types";

const OLLAMA_ENDPOINT = "http://localhost:11434/api/chat";

/**
 * FIXED MODEL: Using only llama3.1:8b for both topic extraction and quiz generation
 * This ensures consistent performance and behavior across all operations
 */
const MODEL = "llama3.1:8b" as const;

/**
 * Robust text extraction for local processing.
 * Note: For local Llama 3.1 8B to read PDFs effectively, 
 * this implementation assumes text-based input or standard encoding.
 */
const getDocumentText = (file: FileData): string => {
  try {
    // Attempt to decode the base64 content
    const decoded = atob(file.base64);
    // Remove null bytes or weird formatting that might confuse the model
    return decoded.replace(/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F-\x9F]/g, "");
  } catch (e) {
    console.warn("Base64 decoding failed, using raw data segment.");
    return "[Unable to decode text content accurately]";
  }
};

/**
 * Core function to communicate with Ollama API
 * Always uses llama3.1:8b model for all requests
 */
const callOllama = async (system: string, user: string) => {
  const response = await fetch(OLLAMA_ENDPOINT, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      model: MODEL, // llama3.1:8b - fixed model for consistency
      messages: [
        { role: "system", content: system },
        { role: "user", content: user }
      ],
      stream: false,
      format: "json"
    })
  });

  if (!response.ok) {
    throw new Error(`Ollama Connection Error: ${response.status}. Please ensure Ollama is running and OLLAMA_ORIGINS="*" is set.`);
  }

  const result = await response.json();
  const content = result.message.content;
  
  try {
    return JSON.parse(content);
  } catch (err) {
    console.error("Llama 3.1 returned invalid JSON:", content);
    throw new Error("Failed to parse AI response into valid JSON.");
  }
};

/**
 * PHASE 1: Extract distinct topics/sections from the document
 * Uses llama3.1:8b model for topic extraction
 */
export const extractTopics = async (file: FileData): Promise<DocumentSection[]> => {
  const textContent = getDocumentText(file);
  
  const systemPrompt = `You are a professional Document Analyst. 
  Your goal is to scan the provided text and identify the distinct topics, chapters, or sections available for study.
  Provide a list of these topics so a user can choose which ones to be quizzed on.
  
  You MUST return ONLY a JSON object with this exact structure:
  {
    "sections": [
      { "title": "Topic Name", "description": "Short 1-sentence summary of what this section covers" }
    ]
  }`;
  
  const userPrompt = `DOCUMENT CONTENT (Excerpt): \n\n ${textContent.substring(0, 60000)} \n\n 
  Analyze this document and list the major study topics found within it.`;

  try {
    const data = await callOllama(systemPrompt, userPrompt);
    return data.sections || [];
  } catch (error) {
    console.error("Ollama extraction error:", error);
    throw error;
  }
};

/**
 * PHASE 2: Generate quiz questions specifically for the SELECTED topics
 * Uses llama3.1:8b model for quiz generation
 */
export const generateQuiz = async (
  file: FileData, 
  selectedTopics: string[], 
  questionCount: number = 5
): Promise<QuizQuestion[]> => {
  const textContent = getDocumentText(file);
  
  const systemPrompt = `You are an Expert Educator. 
  Create a ${questionCount}-question multiple-choice quiz based ONLY on the provided document text and the SPECIFIC topics selected by the user.
  
  RULES:
  1. Only create questions about these topics: ${selectedTopics.join(", ")}.
  2. Each question must have 4 options.
  3. Identify the correct answer by its index (0-3).
  4. Provide a helpful explanation for why the answer is correct.
  
  You MUST return ONLY a JSON object with this exact structure:
  {
    "questions": [
      {
        "question": "The question text",
        "options": ["Option A", "Option B", "Option C", "Option D"],
        "correctAnswerIndex": 0,
        "explanation": "Detailed explanation..."
      }
    ]
  }`;
  
  const userPrompt = `SELECTED TOPICS TO QUIZ ON: ${selectedTopics.join(", ")}
  
  DOCUMENT CONTENT: \n\n ${textContent.substring(0, 60000)}
  
  Generate the quiz questions now based on the content related to the selected topics.`;

  try {
    const data = await callOllama(systemPrompt, userPrompt);
    return data.questions || [];
  } catch (error) {
    console.error("Ollama generation error:", error);
    throw error;
  }
};
