
import React, { useState } from 'react';
import { DocumentSection } from '../types';

interface TopicSelectorProps {
  sections: DocumentSection[];
  onGenerate: (selectedTitles: string[]) => void;
  isLoading: boolean;
}

const TopicSelector: React.FC<TopicSelectorProps> = ({ sections, onGenerate, isLoading }) => {
  const [selected, setSelected] = useState<Set<string>>(new Set());

  const toggleTopic = (title: string) => {
    const next = new Set(selected);
    if (next.has(title)) next.delete(title);
    else next.add(title);
    setSelected(next);
  };

  const handleSelectAll = () => {
    if (selected.size === sections.length) {
      setSelected(new Set());
    } else {
      setSelected(new Set(sections.map(s => s.title)));
    }
  };

  return (
    <div className="w-full max-w-4xl mx-auto py-8">
      <div className="flex justify-between items-end mb-6">
        <div>
          <h2 className="text-3xl font-bold text-slate-900 mb-2">Select Topics</h2>
          <p className="text-slate-600">Choose the specific sections you'd like to be quizzed on.</p>
        </div>
        <button 
          onClick={handleSelectAll}
          className="text-indigo-600 font-medium hover:text-indigo-700 transition-colors"
        >
          {selected.size === sections.length ? 'Deselect All' : 'Select All'}
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
        {sections.map((section) => (
          <div 
            key={section.title}
            onClick={() => toggleTopic(section.title)}
            className={`cursor-pointer p-6 rounded-xl border-2 transition-all ${
              selected.has(section.title) 
                ? 'border-indigo-500 bg-indigo-50 ring-2 ring-indigo-200' 
                : 'border-slate-200 bg-white hover:border-slate-300'
            }`}
          >
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <h3 className="font-bold text-slate-800 mb-1">{section.title}</h3>
                <p className="text-sm text-slate-500 line-clamp-2">{section.description}</p>
              </div>
              <div className={`w-6 h-6 rounded-full border-2 flex items-center justify-center ml-4 ${
                selected.has(section.title) ? 'bg-indigo-500 border-indigo-500' : 'border-slate-300'
              }`}>
                {selected.has(section.title) && (
                  <svg className="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                  </svg>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="sticky bottom-8 bg-white/80 backdrop-blur-md p-6 rounded-2xl border border-slate-200 shadow-xl flex items-center justify-between">
        <div className="text-slate-600">
          <span className="font-bold text-slate-900">{selected.size}</span> topics selected
        </div>
        <button
          disabled={selected.size === 0 || isLoading}
          onClick={() => onGenerate(Array.from(selected))}
          className={`px-8 py-3 rounded-xl font-bold text-white transition-all transform active:scale-95 flex items-center gap-2 ${
            selected.size === 0 || isLoading
              ? 'bg-slate-300 cursor-not-allowed'
              : 'bg-indigo-600 hover:bg-indigo-700 shadow-lg shadow-indigo-200'
          }`}
        >
          {isLoading ? (
            <>
              <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
              Generating Quiz...
            </>
          ) : (
            'Create Quiz'
          )}
        </button>
      </div>
    </div>
  );
};

export default TopicSelector;
