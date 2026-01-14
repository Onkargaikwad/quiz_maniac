
import React, { useState } from 'react';
import { QuizQuestion } from '../types';

interface QuizViewProps {
  questions: QuizQuestion[];
  onComplete: (score: number) => void;
  onBack: () => void;
}

const QuizView: React.FC<QuizViewProps> = ({ questions, onComplete, onBack }) => {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [selectedOption, setSelectedOption] = useState<number | null>(null);
  const [isAnswered, setIsAnswered] = useState(false);
  const [score, setScore] = useState(0);

  const currentQuestion = questions[currentIndex];
  const progress = ((currentIndex + 1) / questions.length) * 100;

  const handleOptionSelect = (index: number) => {
    if (isAnswered) return;
    setSelectedOption(index);
  };

  const handleSubmit = () => {
    if (selectedOption === null) return;
    
    setIsAnswered(true);
    if (selectedOption === currentQuestion.correctAnswerIndex) {
      setScore(prev => prev + 1);
    }
  };

  const handleNext = () => {
    if (currentIndex + 1 < questions.length) {
      setCurrentIndex(prev => prev + 1);
      setSelectedOption(null);
      setIsAnswered(false);
    } else {
      onComplete(score + (selectedOption === currentQuestion.correctAnswerIndex ? 1 : 0));
    }
  };

  return (
    <div className="w-full max-w-3xl mx-auto py-8">
      {/* Quiz Header with Back Button */}
      <div className="flex items-center justify-between mb-6">
        <button 
          onClick={onBack}
          className="flex items-center gap-2 text-slate-600 hover:text-indigo-600 font-semibold transition-colors group"
        >
          <svg className="w-5 h-5 transform group-hover:-translate-x-1 transition-transform" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M15 19l-7-7 7-7" />
          </svg>
          Back to Topics
        </button>
        <div className="px-4 py-1.5 bg-indigo-50 text-indigo-700 rounded-full text-sm font-bold border border-indigo-100">
          Quiz Mode
        </div>
      </div>

      {/* Progress Bar */}
      <div className="mb-8">
        <div className="flex justify-between text-sm font-bold text-slate-700 mb-2">
          <span>Question {currentIndex + 1} of {questions.length}</span>
          <span>{Math.round(progress)}% Complete</span>
        </div>
        <div className="h-3 bg-slate-200 rounded-full overflow-hidden">
          <div 
            className="h-full bg-indigo-600 transition-all duration-500"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      {/* Question Card */}
      <div className="bg-white rounded-3xl p-8 shadow-xl border border-slate-100 mb-6">
        <h2 className="text-2xl font-bold text-slate-900 mb-8 leading-tight">
          {currentQuestion.question}
        </h2>

        <div className="space-y-4">
          {currentQuestion.options.map((option, idx) => {
            let stateStyle = "border-slate-300 bg-white hover:border-indigo-400 hover:bg-slate-50 text-slate-900";
            
            if (isAnswered) {
              if (idx === currentQuestion.correctAnswerIndex) {
                stateStyle = "border-green-600 bg-green-50 text-green-900 ring-2 ring-green-100 font-bold";
              } else if (idx === selectedOption) {
                stateStyle = "border-red-600 bg-red-50 text-red-900 ring-2 ring-red-100 font-bold";
              } else {
                stateStyle = "border-slate-200 bg-slate-50 opacity-40 text-slate-500";
              }
            } else if (selectedOption === idx) {
              stateStyle = "border-indigo-600 bg-indigo-50 text-indigo-900 ring-2 ring-indigo-200 font-bold";
            }

            return (
              <button
                key={idx}
                disabled={isAnswered}
                onClick={() => handleOptionSelect(idx)}
                className={`w-full text-left p-5 rounded-2xl border-2 transition-all flex items-center gap-4 ${stateStyle}`}
              >
                <div className={`w-9 h-9 rounded-xl flex items-center justify-center font-black text-sm flex-shrink-0 ${
                  selectedOption === idx ? 'bg-indigo-600 text-white' : 'bg-slate-200 text-slate-800 border border-slate-300'
                }`}>
                  {String.fromCharCode(65 + idx)}
                </div>
                <span className="flex-1 text-lg font-medium leading-snug">{option}</span>
                
                {isAnswered && idx === currentQuestion.correctAnswerIndex && (
                  <svg className="w-6 h-6 text-green-600 ml-auto flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={4} d="M5 13l4 4L19 7" />
                  </svg>
                )}
                {isAnswered && idx === selectedOption && idx !== currentQuestion.correctAnswerIndex && (
                  <svg className="w-6 h-6 text-red-600 ml-auto flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={4} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                )}
              </button>
            );
          })}
        </div>

        {isAnswered && (
          <div className="mt-8 p-6 bg-indigo-50/50 rounded-2xl border border-indigo-100 animate-in fade-in slide-in-from-bottom-2">
            <h4 className="font-black text-indigo-900 mb-2 flex items-center gap-2 text-base">
              <svg className="w-5 h-5 text-indigo-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              EXPLANATION
            </h4>
            <p className="text-slate-900 font-medium leading-relaxed">{currentQuestion.explanation}</p>
          </div>
        )}
      </div>

      <div className="flex justify-end">
        {!isAnswered ? (
          <button
            disabled={selectedOption === null}
            onClick={handleSubmit}
            className={`px-12 py-4 rounded-2xl font-black text-white transition-all transform active:scale-95 text-lg ${
              selectedOption === null ? 'bg-slate-300 cursor-not-allowed shadow-none' : 'bg-indigo-600 hover:bg-indigo-700 shadow-2xl shadow-indigo-200'
            }`}
          >
            Check Answer
          </button>
        ) : (
          <button
            onClick={handleNext}
            className="px-12 py-4 bg-indigo-600 hover:bg-indigo-700 text-white rounded-2xl font-black transition-all shadow-2xl shadow-indigo-200 transform active:scale-95 flex items-center gap-2 text-lg"
          >
            {currentIndex + 1 < questions.length ? 'Next Question' : 'See Results'}
            <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M14 5l7 7m0 0l-7 7m7-7H3" />
            </svg>
          </button>
        )}
      </div>
    </div>
  );
};

export default QuizView;
