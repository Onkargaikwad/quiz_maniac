
export interface QuizQuestion {
  question: string;
  options: string[];
  correctAnswerIndex: number;
  explanation: string;
}

export interface QuizData {
  title: string;
  questions: QuizQuestion[];
}

export interface DocumentSection {
  title: string;
  description: string;
}

export enum AppStep {
  UPLOAD = 'UPLOAD',
  SELECT_TOPICS = 'SELECT_TOPICS',
  QUIZ = 'QUIZ',
  RESULTS = 'RESULTS'
}

export interface FileData {
  base64: string;
  mimeType: string;
  name: string;
}
