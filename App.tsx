
import React, { useState } from 'react';
import { AppStep, FileData, DocumentSection, QuizQuestion } from './types';
import { extractTopics, generateQuiz } from './services/ollamaService';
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
      if (extractedSections.length === 0) {
        alert("Llama could not find distinct topics in this document. Try a different file or check Ollama logs.");
        setIsLoading(false);
        return;
      }
      setSections(extractedSections);
      setStep(AppStep.SELECT_TOPICS);
    } catch (error) {
      console.error(error);
      alert("Error: Could not reach Ollama. \n\n1. Ensure Ollama is running.\n2. Start with: OLLAMA_ORIGINS=\"*\" ollama serve");
    } finally {
      setIsLoading(false);
    }
  };

  const handleGenerateQuiz = async (selectedTitles: string[]) => {
    if (!fileData) return;
    setIsLoading(true);
    try {
      const quizQuestions = await generateQuiz(fileData, selectedTitles);
      if (quizQuestions.length === 0) {
        alert("Llama failed to generate questions for these topics. Try selecting more general topics.");
        return;
      }
      setQuestions(quizQuestions);
      setStep(AppStep.QUIZ);
    } catch (error) {
      alert("Failed to generate quiz. Please check if Llama 3.1:8b is correctly installed in Ollama.");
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
    <div className="min-h-screen bg-[#F1F5F9] flex flex-col font-['Inter']">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 px-8 py-5 flex items-center justify-between sticky top-0 z-50">
        <div className="flex items-center gap-4 cursor-pointer group" onClick={resetApp}>
          <div className="w-11 h-11 bg-indigo-600 rounded-xl flex items-center justify-center shadow-lg shadow-indigo-100 group-hover:scale-105 transition-transform">
            <svg className="w-6 h-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
          </div>
          <div>
            <h1 className="text-xl font-black text-slate-900 tracking-tight leading-none">QuizGenius <span className="text-indigo-600">Local</span></h1>
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-[0.2em]">Inference by Llama 3.1:8b</span>
          </div>
        </div>
        
        <div className="flex items-center gap-8">
          <nav className="hidden md:flex items-center gap-8 text-sm font-bold">
            <span className={`${step === AppStep.UPLOAD ? 'text-indigo-600' : 'text-slate-400'}`}>1. Upload</span>
            <div className="w-1.5 h-1.5 rounded-full bg-slate-200" />
            <span className={`${step === AppStep.SELECT_TOPICS ? 'text-indigo-600' : 'text-slate-400'}`}>2. Select Topics</span>
            <div className="w-1.5 h-1.5 rounded-full bg-slate-200" />
            <span className={`${step === AppStep.QUIZ ? 'text-indigo-600' : 'text-slate-400'}`}>3. Quiz</span>
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 flex flex-col max-w-6xl mx-auto w-full px-6 py-10">
        {step === AppStep.UPLOAD && (
          <div className="flex-1 flex flex-col items-center justify-center animate-in fade-in slide-in-from-bottom-4 duration-500">
            <div className="text-center mb-10">
              <div className="inline-block px-4 py-1.5 bg-indigo-50 text-indigo-700 rounded-full text-xs font-bold mb-4">
                100% PRIVATE & LOCAL
              </div>
              <h2 className="text-4xl sm:text-6xl font-black text-slate-900 mb-6 leading-[1.1]">
                Master any document with <br/>
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-600 to-violet-600">Local AI Intelligence.</span>
              </h2>
              <p className="text-lg text-slate-500 max-w-2xl mx-auto font-medium">
                Upload your study material. Llama 3.1 8B will extract key sections, let you choose your focus, and generate a customized challenge.
              </p>
            </div>
            
            <FileUpload onFileSelect={handleFileSelect} isLoading={isLoading} />
            
            <div className="mt-12 grid grid-cols-1 sm:grid-cols-3 gap-6 max-w-3xl w-full">
              {[
                { label: 'Privacy First', desc: 'Data never leaves your machine' },
                { label: 'No Limits', desc: 'Generate unlimited quizzes for free' },
                { label: 'Fast Inference', desc: 'Powered by your local hardware' }
              ].map((feature, i) => (
                <div key={i} className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
                  <div className="font-bold text-slate-900 mb-1">{feature.label}</div>
                  <div className="text-slate-500 text-sm font-medium">{feature.desc}</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {step === AppStep.SELECT_TOPICS && (
          <div className="animate-in fade-in slide-in-from-right-4 duration-500">
            <TopicSelector 
              sections={sections} 
              onGenerate={handleGenerateQuiz} 
              isLoading={isLoading} 
            />
          </div>
        )}

        {step === AppStep.QUIZ && (
          <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
            <QuizView 
              questions={questions} 
              onComplete={handleQuizComplete} 
              onBack={handleBackToTopics}
            />
          </div>
        )}

        {step === AppStep.RESULTS && (
          <div className="flex-1 flex flex-col items-center justify-center animate-in zoom-in fade-in duration-500">
            <div className="bg-white rounded-[2.5rem] p-12 shadow-2xl shadow-indigo-100/50 border border-slate-100 text-center max-w-xl w-full">
              <div className="w-28 h-28 bg-indigo-50 text-indigo-600 rounded-3xl flex items-center justify-center mx-auto mb-8 text-5xl shadow-inner rotate-3">
                {finalScore / questions.length >= 0.8 ? '🎉' : '📖'}
              </div>
              <h2 className="text-4xl font-black text-slate-900 mb-3 tracking-tight">Challenge Over!</h2>
              <p className="text-slate-500 font-medium mb-10 italic">"Knowledge is power, but testing is proof."</p>
              
              <div className="bg-slate-50 rounded-3xl p-10 mb-10 border border-slate-100 relative overflow-hidden">
                <div className="relative z-10">
                  <div className="text-7xl font-black text-indigo-600 mb-2">
                    {Math.round((finalScore / questions.length) * 100)}%
                  </div>
                  <div className="text-slate-400 font-bold uppercase tracking-widest text-sm">
                    Final Accuracy
                  </div>
                </div>
                <div className="absolute top-0 right-0 p-4 opacity-5">
                   <svg className="w-32 h-32" fill="currentColor" viewBox="0 0 24 24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>
                </div>
              </div>

              <div className="flex flex-col sm:flex-row gap-4">
                <button 
                  onClick={resetApp}
                  className="flex-1 px-8 py-5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-2xl font-black transition-all shadow-xl shadow-indigo-200 active:scale-95"
                >
                  Try New File
                </button>
                <button 
                  onClick={() => setStep(AppStep.SELECT_TOPICS)}
                  className="flex-1 px-8 py-5 bg-white border-2 border-slate-200 hover:border-indigo-600 hover:text-indigo-600 text-slate-600 rounded-2xl font-black transition-all active:scale-95"
                >
                  Change Topics
                </button>
              </div>
            </div>
          </div>
        )}
      </main>

      <footer className="py-8 text-center text-slate-400 text-[11px] font-bold uppercase tracking-[0.3em] border-t border-slate-200 bg-white">
        Llama 3.1:8b Inference Engine • 0ms Latency (Local) • Secure & Encrypted
      </footer>
    </div>
  );
};

export default App;
