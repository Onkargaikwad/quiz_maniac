
import { GoogleGenAI, Type } from "@google/genai";
import { QuizQuestion, DocumentSection, FileData } from "../types";

export const extractTopics = async (file: FileData): Promise<DocumentSection[]> => {
  const ai = new GoogleGenAI({ apiKey: process.env.API_KEY || '' });
  
  const prompt = "Analyze this document and identify the major topics or sections. For each topic, provide a short title and a one-sentence summary of what it covers. Return as a JSON list.";
  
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
  
  const prompt = `Create a ${questionCount}-question multiple-choice quiz based specifically on the following topics from the attached document: ${selectedTopics.join(", ")}. Each question should have exactly 4 options. Include a brief explanation for the correct answer.`;
  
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
