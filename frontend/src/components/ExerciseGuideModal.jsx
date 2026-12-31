import React, { useEffect } from 'react';
import { X, ExternalLink } from 'lucide-react';
import { TbActivity } from 'react-icons/tb';
import { FaDumbbell } from 'react-icons/fa6';
import { getGuide } from '../utils/plan';

export default function ExerciseGuideModal({ exercise, onClose }) {
  useEffect(() => {
    if (!exercise) return undefined;
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [exercise, onClose]);

  if (!exercise) return null;

  const guide = getGuide(exercise.name);
  const muscles = guide?.muscles || (exercise.focus ? [exercise.focus] : []);
  const videoUrl = `https://www.youtube.com/results?search_query=${encodeURIComponent(`${exercise.name} proper form`)}`;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={`${exercise.name} form guide`}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
      className="fixed inset-0 z-[60] bg-black/85 backdrop-blur-md flex items-center justify-center p-3 sm:p-4 animate-in fade-in duration-200"
    >
      <div className="w-full max-w-lg bg-dark-850 border border-white/[0.1] rounded-3xl max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
        <div className="p-3.5 sm:p-4 border-b border-white/[0.08] bg-dark-900 flex items-center justify-between shrink-0">
          <div className="space-y-1 min-w-0 pr-2">
            {exercise.target && <span className="px-1.5 py-0.5 rounded text-[10px] font-black bg-volt text-dark-950">{exercise.target}</span>}
            <h3 className="text-sm sm:text-base font-bold text-white font-heading">{exercise.name}</h3>
            {exercise.note && <p className="text-[11px] text-zinc-400">{exercise.note}</p>}
          </div>
          <button
            onClick={onClose}
            className="w-10 h-10 flex items-center justify-center text-zinc-400 hover:text-white rounded-xl hover:bg-white/5 transition shrink-0"
            aria-label="Close"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          <div className="p-3.5 rounded-2xl bg-dark-900 border border-white/[0.06] space-y-2.5">
            {guide && (
              <div className="flex items-center justify-between gap-3 text-xs pb-2 border-b border-white/[0.04]">
                <span className="text-zinc-400 font-bold flex items-center space-x-1 shrink-0">
                  <FaDumbbell className="w-3.5 h-3.5" />
                  <span>Equipment</span>
                </span>
                <span className="text-white font-semibold text-right">{guide.equipment}</span>
              </div>
            )}
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 block mb-1.5">Works On</span>
              <div className="flex flex-wrap gap-1.5">
                {muscles.map((m, i) => (
                  <span
                    key={m}
                    className={`px-2.5 py-0.5 rounded-md text-[11px] font-bold border ${
                      i === 0 ? 'bg-volt/15 text-volt border-volt/30' : 'bg-white/5 text-zinc-300 border-white/5'
                    }`}
                  >
                    {m}
                  </span>
                ))}
              </div>
            </div>
          </div>

          {guide && (
            <div className="p-3.5 rounded-2xl bg-dark-900 border border-white/[0.06] space-y-2.5">
              <div className="flex items-center space-x-1.5">
                <TbActivity className="w-4 h-4 text-volt" />
                <h4 className="text-xs font-bold text-white font-heading uppercase tracking-wider">How To Do It</h4>
              </div>
              <ul className="space-y-2">
                {guide.cues.map((cue, i) => (
                  <li key={cue} className="text-xs text-zinc-300 flex items-start space-x-2.5 leading-relaxed">
                    <span className="text-volt font-black shrink-0">{i + 1}.</span>
                    <span>{cue}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        <div className="p-3 sm:p-4 border-t border-white/[0.08] bg-dark-900 shrink-0">
          <a
            href={videoUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="w-full py-2.5 px-4 rounded-xl text-xs font-bold bg-volt text-dark-950 hover:bg-volt-light flex items-center justify-center space-x-2 transition shadow-md shadow-volt/20"
          >
            <span>Watch Form Videos on YouTube</span>
            <ExternalLink className="w-3.5 h-3.5" />
          </a>
        </div>
      </div>
    </div>
  );
}
