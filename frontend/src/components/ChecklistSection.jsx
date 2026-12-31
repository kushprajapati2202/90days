import React from 'react';
import { Check } from 'lucide-react';
import { FaStopwatch } from 'react-icons/fa6';
import { toKcal } from '../utils/workout';

const TONES = {
  amber: { badge: 'bg-amber-500/20 text-amber-300', icon: 'text-amber-400' },
  cyan: { badge: 'bg-cyan-500/20 text-cyan-300', icon: 'text-cyan-400' },
  rose: { badge: 'bg-rose-500/20 text-rose-300', icon: 'text-rose-400' },
  purple: { badge: 'bg-purple-500/20 text-purple-300', icon: 'text-purple-400' },
};

// Card with a list of tickable items: warm-up, circuit, abs or cool-down
export default function ChecklistSection({ number, title, icon: Icon, tone, items, weightKg, restSec, onRest, onToggle, onOpenGuide }) {
  if (!items || items.length === 0) return null;
  const { badge, icon } = TONES[tone];
  const kcal = toKcal(items.reduce((sum, item) => sum + (item.met_min || 0), 0), weightKg);

  return (
    <div className="p-3.5 rounded-2xl bg-dark-900 border border-white/[0.06]">
      <div className="flex items-center justify-between gap-2 mb-2.5">
        <div className="flex items-center space-x-1.5 text-xs font-bold text-white font-heading">
          <span className={`w-5 h-5 rounded-md flex items-center justify-center text-[10px] font-bold ${badge}`}>{number}</span>
          <Icon className={`w-4 h-4 ${icon}`} />
          <span>{title}</span>
        </div>
        <div className="flex items-center space-x-2 text-[10px] font-mono shrink-0">
          {restSec && (
            <button
              type="button"
              onClick={() => onRest(restSec)}
              className="px-2 py-1 rounded-lg bg-white/5 hover:bg-white/10 border border-white/10 text-rose-300 font-bold flex items-center space-x-1"
              title="Start the rest timer"
            >
              <FaStopwatch className="w-3 h-3" />
              <span>{restSec}s</span>
            </button>
          )}
          <span className="text-amber-400 font-bold">~{kcal} kcal</span>
          <span className="text-zinc-400">{items.filter((i) => i.completed).length}/{items.length} Done</span>
        </div>
      </div>

      <div className="space-y-2">
        {items.map((item, idx) => (
          <div
            key={item.name}
            className={`p-2 rounded-xl transition flex items-center justify-between gap-3 ${
              item.completed ? 'bg-emerald-500/10 border border-emerald-500/20' : 'bg-dark-850 hover:bg-white/5 border border-white/[0.04]'
            }`}
          >
            <button
              type="button"
              onClick={() => onOpenGuide(item)}
              className="flex items-center space-x-3 flex-1 min-w-0 text-left"
              title="Tap to see form guide"
            >
              <span className={`w-11 h-11 rounded-lg bg-dark-950 flex items-center justify-center shrink-0 border border-white/5 ${icon}`}>
                <Icon className="w-5 h-5" />
              </span>
              <span className="flex-1 min-w-0">
                <span className={`block text-xs truncate ${item.completed ? 'text-zinc-400 line-through' : 'text-zinc-200 font-semibold'}`}>
                  {item.name}
                </span>
                <span className="text-[10px] text-zinc-500 font-mono block">{item.prescription || item.reps_or_time}</span>
              </span>
            </button>

            <button
              type="button"
              onClick={() => onToggle(idx)}
              aria-label={`Mark ${item.name} done`}
              aria-pressed={!!item.completed}
              className={`w-10 h-10 min-w-[40px] min-h-[40px] rounded-xl flex items-center justify-center transition active:scale-90 ${
                item.completed ? 'bg-emerald-400 text-dark-950 font-bold' : 'border border-zinc-700 hover:border-zinc-500 text-transparent'
              }`}
            >
              <Check className="w-4 h-4 stroke-[3]" />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
