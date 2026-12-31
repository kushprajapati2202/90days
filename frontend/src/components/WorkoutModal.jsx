import React, { useEffect, useRef } from 'react';
import { X } from 'lucide-react';
import { FaFireFlameCurved, FaStopwatch } from 'react-icons/fa6';
import { getDayCalories, setAllItems, stampActivity } from '../utils/workout';
import { getPhase } from '../utils/plan';
import InteractiveWorkoutSection from './InteractiveWorkoutSection';

// Any day of the plan in a dialog, with the same logger as the Today tab
export default function WorkoutModal({ day, onClose, onUpdateDay, onLaunchRestTimer, onOpenExerciseGuide, stats, allDays }) {
  const touchStartYRef = useRef(null);

  useEffect(() => {
    if (!day) return undefined;
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [day, onClose]);

  if (!day) return null;

  const restSec = getPhase(day).strength_rest_sec;
  const pct = day.completion_percentage || 0;
  const cal = getDayCalories(day, day.actual_weight_kg || stats?.weight_stats?.current_weight_kg || 90);

  const handleTouchEnd = (e) => {
    if (touchStartYRef.current !== null && e.changedTouches[0].clientY - touchStartYRef.current > 80) onClose();
    touchStartYRef.current = null;
  };

  const handleMarkAll = (e) => {
    const { checked } = e.target;
    onUpdateDay(day.day_number, (d) => {
      setAllItems(d, checked);
      if (checked) stampActivity(d);
    });
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={`Day ${day.day_number} workout`}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
      className="fixed inset-0 z-50 bg-black/85 backdrop-blur-md flex items-end sm:items-center justify-center p-0 sm:p-4 animate-in fade-in duration-200"
    >
      <div className="w-full sm:max-w-2xl bg-dark-850 border border-white/[0.1] rounded-t-3xl sm:rounded-3xl max-h-[92vh] sm:max-h-[88vh] flex flex-col shadow-2xl overflow-hidden">
        <div
          onTouchStart={(e) => { touchStartYRef.current = e.touches[0].clientY; }}
          onTouchEnd={handleTouchEnd}
          className="sm:hidden w-full py-2.5 flex items-center justify-center shrink-0"
          title="Swipe down to dismiss"
        >
          <div className="w-12 h-1.5 bg-white/30 rounded-full" />
        </div>

        <div className="p-3.5 sm:p-4 border-b border-white/[0.08] bg-dark-900 shrink-0 space-y-2">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center space-x-2.5 min-w-0">
              <span className="px-2.5 py-1 rounded-lg text-xs font-black font-heading bg-volt text-dark-950 shrink-0">DAY {day.day_number}</span>
              <div className="min-w-0">
                <h2 className="text-xs sm:text-sm font-bold text-white font-heading line-clamp-1">{day.day_type}</h2>
                <span className="text-[10px] text-zinc-400 font-mono">
                  {day.weekday}, {day.date_display} • Week {day.week_number} • Target {day.target_weight_kg} kg
                </span>
              </div>
            </div>
            <div className="flex items-center space-x-2 shrink-0">
              <button
                onClick={() => onLaunchRestTimer(restSec)}
                className="px-3 py-2 rounded-xl bg-dark-800 hover:bg-dark-750 text-rose-400 text-xs font-bold border border-white/5 flex items-center space-x-1.5 min-h-[38px] active:scale-95 transition"
                title="Launch Rest Timer"
              >
                <FaStopwatch className="w-4 h-4" />
                <span className="font-mono">{restSec}s</span>
              </button>
              <button
                onClick={onClose}
                className="w-10 h-10 flex items-center justify-center text-zinc-400 hover:text-white rounded-xl hover:bg-white/5 transition"
                aria-label="Close dialog"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
          </div>

          <div className="pt-1">
            <div className="flex items-center justify-between text-[11px] font-mono font-bold mb-1">
              <span className="text-zinc-400">
                Progress: <span className={pct === 100 ? 'text-volt' : 'text-white'}>{pct}% Done</span>
              </span>
              <span className="text-amber-400 flex items-center space-x-1">
                <FaFireFlameCurved className="w-3.5 h-3.5" />
                <span>{cal.done} / {cal.total} kcal</span>
              </span>
            </div>
            <div className="w-full h-2 rounded-full bg-dark-950 border border-white/[0.06] overflow-hidden">
              <div
                className="h-full rounded-full bg-gradient-to-r from-volt to-emerald-400 transition-all duration-300"
                style={{ width: `${Math.max(pct > 0 ? 4 : 0, pct)}%` }}
              />
            </div>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-4">
          <InteractiveWorkoutSection
            key={day.day_number}
            day={day}
            onUpdateDay={onUpdateDay}
            onLaunchRestTimer={onLaunchRestTimer}
            onOpenExerciseGuide={onOpenExerciseGuide}
            stats={stats}
            allDays={allDays}
          />
        </div>

        <div className="p-3 sm:p-4 border-t border-white/[0.08] bg-dark-900 flex items-center justify-between gap-3 shrink-0 pb-[calc(0.75rem+env(safe-area-inset-bottom,0px))]">
          <label className="flex items-center space-x-2 cursor-pointer select-none">
            <input
              type="checkbox"
              checked={!!day.completed}
              onChange={handleMarkAll}
              className="w-4 h-4 rounded bg-dark-800 border-zinc-600 text-volt focus:ring-0 cursor-pointer"
            />
            <span className="text-xs font-black text-white font-heading">Mark Completed</span>
          </label>
          <button onClick={onClose} className="px-4 py-2 rounded-xl text-xs font-bold bg-volt text-dark-950 hover:bg-[#b8e600] active:scale-95 transition">
            Done
          </button>
        </div>
      </div>
    </div>
  );
}
