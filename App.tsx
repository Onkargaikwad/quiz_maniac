
import React, { useState } from 'react';
import { AppStep, FileData, DocumentSection, QuizQuestion } from './types';
import { extractTopics, generateQuiz } from './services/geminiService';
import FileUpload from './components/FileUpload';
import TopicSelector from './components/TopicSelector';
import QuizView from './components/QuizView';

const App: React.FC = () => {
  const [step, setStep] = useState<AppStep>(AppStep.UPLOAD);
  const [isLoading, setIsLoading] = useState(false);
  const [fileData, setFileData] = useState<FileData | null>(null);
  const [sections, setSections] = useState<DocumentSection[]>([]);
  const [questions, setQuestions] = useState<QuizQuestion[]>([]);
  const [finalScore, setFinalScore] = useState(0);

  const handleFileSelect = async (file: FileData) => {
    setIsLoading(true);
    setFileData(file);
    try {
      const extractedSections = await extractTopics(file);
      setSections(extractedSections);
      setStep(AppStep.SELECT_TOPICS);
    } catch (error) {
      alert("Failed to analyze the document. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleGenerateQuiz = async (selectedTitles: string[]) => {
    if (!fileData) return;
    setIsLoading(true);
    try {
      const quizQuestions = await generateQuiz(fileData, selectedTitles);
      setQuestions(quizQuestions);
      setStep(AppStep.QUIZ);
    } catch (error) {
      alert("Failed to generate quiz. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleQuizComplete = (score: number) => {
    setFinalScore(score);
    setStep(AppStep.RESULTS);
  };

  const handleBackToTopics = () => {
    setStep(AppStep.SELECT_TOPICS);
  };

  const resetApp = () => {
    setStep(AppStep.UPLOAD);
    setFileData(null);
    setSections([]);
    setQuestions([]);
    setFinalScore(0);
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between sticky top-0 z-50">
        <div className="flex items-center gap-3 cursor-pointer" onClick={resetApp}>
          <div className="w-10 h-10 bg-indigo-600 rounded-xl flex items-center justify-center shadow-lg shadow-indigo-200">
            <svg className="w-6 h-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
            </svg>
          </div>
          <h1 className="text-xl font-bold text-slate-900 tracking-tight">QuizGenius AI</h1>
        </div>
        
        <div className="flex items-center gap-6">
          <div className="hidden sm:flex items-center gap-2 text-sm text-slate-500 font-medium">
            <div className={`w-2 h-2 rounded-full ${step === AppStep.UPLOAD ? 'bg-indigo-500 animate-pulse' : 'bg-green-500'}`} />
            Upload
          </div>
          <div className="w-px h-4 bg-slate-200" />
          <div className="hidden sm:flex items-center gap-2 text-sm text-slate-500 font-medium">
            <div className={`w-2 h-2 rounded-full ${step === AppStep.SELECT_TOPICS ? 'bg-indigo-500 animate-pulse' : step === AppStep.QUIZ || step === AppStep.RESULTS ? 'bg-green-500' : 'bg-slate-300'}`} />
            Topic Selection
          </div>
          <div className="w-px h-4 bg-slate-200" />
          <div className="hidden sm:flex items-center gap-2 text-sm text-slate-500 font-medium">
            <div className={`w-2 h-2 rounded-full ${step === AppStep.QUIZ ? 'bg-indigo-500 animate-pulse' : step === AppStep.RESULTS ? 'bg-green-500' : 'bg-slate-300'}`} />
            Challenge
          </div>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 flex flex-col container mx-auto px-4 py-8">
        {step === AppStep.UPLOAD && (
          <div className="flex-1 flex flex-col items-center justify-center animate-in fade-in zoom-in duration-300">
            <div className="text-center mb-12">
              <h2 className="text-4xl sm:text-5xl font-extrabold text-slate-900 mb-6 max-w-2xl mx-auto leading-tight">
                Turn your documents into <span className="text-indigo-600">instant quizzes.</span>
              </h2>
              <p className="text-lg text-slate-600 max-w-xl mx-auto">
                Upload your lecture notes, textbooks, or research papers and let AI generate targeted questions for effective studying.
              </p>
            </div>
            <FileUpload onFileSelect={handleFileSelect} isLoading={isLoading} />
            <div className="mt-12 grid grid-cols-1 sm:grid-cols-3 gap-8 max-w-4xl w-full px-4">
              <div className="flex flex-col items-center text-center">
                <div className="w-12 h-12 bg-white rounded-2xl shadow-sm flex items-center justify-center mb-4 border border-slate-100">
                  ⚡️
                </div>
                <h4 className="font-bold text-slate-800">Quick Setup</h4>
                <p className="text-sm text-slate-500">Go from upload to quiz in under 30 seconds.</p>
              </div>
              <div className="flex flex-col items-center text-center">
                <div className="w-12 h-12 bg-white rounded-2xl shadow-sm flex items-center justify-center mb-4 border border-slate-100">
                  🎯
                </div>
                <h4 className="font-bold text-slate-800">Topic-Specific</h4>
                <p className="text-sm text-slate-500">Choose exactly which sections to focus on.</p>
              </div>
              <div className="flex flex-col items-center text-center">
                <div className="w-12 h-12 bg-white rounded-2xl shadow-sm flex items-center justify-center mb-4 border border-slate-100">
                  🧠
                </div>
                <h4 className="font-bold text-slate-800">Smart Insights</h4>
                <p className="text-sm text-slate-500">Get detailed explanations for every answer.</p>
              </div>
            </div>
          </div>
        )}

        {step === AppStep.SELECT_TOPICS && (
          <div className="animate-in slide-in-from-right-8 duration-500">
            <TopicSelector 
              sections={sections} 
              onGenerate={handleGenerateQuiz} 
              isLoading={isLoading} 
            />
          </div>
        )}

        {step === AppStep.QUIZ && (
          <div className="animate-in slide-in-from-bottom-8 duration-500">
            <QuizView 
              questions={questions} 
              onComplete={handleQuizComplete} 
              onBack={handleBackToTopics}
            />
          </div>
        )}

        {step === AppStep.RESULTS && (
          <div className="flex-1 flex flex-col items-center justify-center animate-in zoom-in fade-in duration-500">
            <div className="bg-white rounded-3xl p-12 shadow-xl border border-slate-100 text-center max-w-lg w-full">
              <div className="w-24 h-24 bg-indigo-100 text-indigo-600 rounded-full flex items-center justify-center mx-auto mb-6 text-4xl">
                {finalScore / questions.length >= 0.8 ? '🏆' : '📚'}
              </div>
              <h2 className="text-3xl font-bold text-slate-900 mb-2">Quiz Complete!</h2>
              <p className="text-slate-500 mb-8">Great job finishing the challenge on your document.</p>
              
              <div className="bg-slate-50 rounded-2xl p-8 mb-8 border border-slate-100">
                <div className="text-5xl font-black text-indigo-600 mb-1">
                  {Math.round((finalScore / questions.length) * 100)}%
                </div>
                <div className="text-slate-600 font-medium">
                  Score: {finalScore} out of {questions.length}
                </div>
              </div>

              <div className="flex flex-col sm:flex-row gap-4">
                <button 
                  onClick={resetApp}
                  className="flex-1 px-8 py-4 bg-indigo-600 hover:bg-indigo-700 text-white rounded-2xl font-bold transition-all shadow-lg shadow-indigo-100"
                >
                  New Document
                </button>
                <button 
                  onClick={() => setStep(AppStep.SELECT_TOPICS)}
                  className="flex-1 px-8 py-4 bg-white border-2 border-slate-200 hover:border-slate-300 text-slate-700 rounded-2xl font-bold transition-all"
                >
                  Try Other Topics
                </button>
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="py-6 text-center text-slate-400 text-xs border-t border-slate-100 bg-white mt-auto">
        Powered by Google Gemini AI • Built for Modern Learning
      </footer>
    </div>
  );
};

export default App;
