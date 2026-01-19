
import { GoogleGenAI, Type } from "@google/genai";
import { QuizQuestion, DocumentSection, FileData } from "../types";

export const extractTopics = async (file: FileData): Promise<DocumentSection[]> => {
  const ai = new GoogleGenAI({ apiKey: process.env.API_KEY || '' });
  
  // Explicitly instructing the model to scan the whole document
  const prompt = `Analyze the ENTIRE provided document from the first page to the very last page. 
  Do not limit your analysis to the beginning; ensure you identify major topics, themes, and sections from the middle and end of the document as well.
  Provide a comprehensive list of the major topics found throughout the full breadth of the material.
  For each topic, provide a short title and a one-sentence summary. 
  Return as a JSON list.`;
  
  const response = await ai.models.generateContent({
    model: 'gemini-3-flash-preview',
    contents: [
      {
        parts: [
          { inlineData: { data: file.base64, mimeType: file.mimeType } },
          { text: prompt }
        ]
      }
    ],
    config: {
      responseMimeType: "application/json",
      responseSchema: {
        type: Type.OBJECT,
        properties: {
          sections: {
            type: Type.ARRAY,
            items: {
              type: Type.OBJECT,
              properties: {
                title: { type: Type.STRING },
                description: { type: Type.STRING }
              },
              required: ["title", "description"]
            }
          }
        },
        required: ["sections"]
      }
    }
  });

  try {
    const data = JSON.parse(response.text || '{}');
    return data.sections || [];
  } catch (error) {
    console.error("Failed to parse topics:", error);
    return [];
  }
};

export const generateQuiz = async (
  file: FileData, 
  selectedTopics: string[], 
  questionCount: number = 5
): Promise<QuizQuestion[]> => {
  const ai = new GoogleGenAI({ apiKey: process.env.API_KEY || '' });
  
  // Forceful prompt for full document context usage
  const prompt = `You are an expert educator. Your task is to create a high-quality ${questionCount}-question multiple-choice quiz based on the following topics: ${selectedTopics.join(", ")}.
  
  INSTRUCTIONS:
  1. Use the ATTACHED COMPLETE DOCUMENT as your sole source of truth.
  2. Ensure you pull information from throughout the entire document where these topics are discussed (check early, middle, and late pages).
  3. The questions should test deep understanding, not just surface-level facts.
  4. Each question must have exactly 4 options.
  5. Provide a clear, educational explanation for the correct answer.
  
  Return the result in the specified JSON format.`;
  
  const response = await ai.models.generateContent({
    model: 'gemini-3-pro-preview',
    contents: [
      {
        parts: [
          { inlineData: { data: file.base64, mimeType: file.mimeType } },
          { text: prompt }
        ]
      }
    ],
    config: {
      responseMimeType: "application/json",
      responseSchema: {
        type: Type.OBJECT,
        properties: {
          questions: {
            type: Type.ARRAY,
            items: {
              type: Type.OBJECT,
              properties: {
                question: { type: Type.STRING },
                options: { 
                  type: Type.ARRAY, 
                  items: { type: Type.STRING } 
                },
                correctAnswerIndex: { type: Type.INTEGER },
                explanation: { type: Type.STRING }
              },
              required: ["question", "options", "correctAnswerIndex", "explanation"]
            }
          }
        },
        required: ["questions"]
      }
    }
  });

  try {
    const data = JSON.parse(response.text || '{}');
    return data.questions || [];
  } catch (error) {
    console.error("Failed to parse quiz:", error);
    return [];
  }
};
