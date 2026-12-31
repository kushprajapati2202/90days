import React from 'react';
import { Minus, Plus, Droplets, Moon, Footprints, ChevronRight } from 'lucide-react';
import { TbTargetArrow } from 'react-icons/tb';
import { LuBeef } from 'react-icons/lu';
import plan, { formatRange, getMealTotals } from '../utils/plan';
import NumberField from './NumberField';

const INPUT_CLASS = 'w-full bg-dark-850 border border-white/10 rounded-xl px-2.5 py-2 text-xs font-mono font-bold text-white focus:outline-none focus:border-volt';

function Tile({ icon: Icon, color, bar, label, value, goal, goalText, children }) {
  const pct = Math.min(100, Math.round(((value || 0) / goal) * 100));
  return (
    <div className="p-3 rounded-2xl bg-dark-900 border border-white/[0.06] space-y-2">
      <div className="flex items-center justify-between">
        <span className="flex items-center space-x-1.5 text-[11px] font-bold text-white font-heading">
          <Icon className={`w-3.5 h-3.5 ${color}`} />
          <span>{label}</span>
        </span>
        {pct >= 100 && <span className="text-[10px] font-black text-emerald-400">✓</span>}
      </div>
      {children}
      <div className="w-full h-1.5 rounded-full bg-dark-950 overflow-hidden">
        <div className={`h-full rounded-full ${bar}`} style={{ width: `${pct}%` }} />
      </div>
      <span className="block text-[10px] text-zinc-500 font-mono">Goal {goalText}</span>
    </div>
  );
}

// Water, steps, sleep and protein for the selected day
export default function DailyTargets({ day, onUpdateDay, onOpenDiet }) {
  const { targets } = plan;
  const water = day.water_l || 0;
  const meals = getMealTotals(day);
  const update = (values) => onUpdateDay(day.day_number, (d) => { Object.assign(d, values); });
  const addWater = (litres) => update({ water_l: Math.min(20, Math.max(0, Math.round((water + litres) * 100) / 100)) });

  return (
    <div className="p-4 rounded-2xl bg-dark-850 border border-white/[0.06] space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <TbTargetArrow className="w-4 h-4 text-volt" />
          <span className="text-xs font-bold text-white font-heading">Daily Targets</span>
        </div>
        <span className="text-[10px] font-mono text-zinc-400">Day {day.day_number}</span>
      </div>

      <div className="grid grid-cols-2 gap-2">
        <Tile icon={Droplets} color="text-cyan-400" bar="bg-cyan-400" label="Water" value={water} goal={targets.water_l[0]} goalText={`${formatRange(targets.water_l)} L`}>
          <div className="flex items-center justify-between">
            <button type="button" onClick={() => addWater(-0.25)} disabled={water === 0} aria-label="Remove 250 ml" className="w-9 h-9 rounded-xl bg-white/5 border border-white/10 text-zinc-300 flex items-center justify-center disabled:opacity-30">
              <Minus className="w-3.5 h-3.5" />
            </button>
            <span className="text-sm font-black font-mono text-white">{water} L</span>
            <button type="button" onClick={() => addWater(0.25)} aria-label="Add 250 ml" className="w-9 h-9 rounded-xl bg-cyan-400/15 border border-cyan-400/30 text-cyan-300 flex items-center justify-center">
              <Plus className="w-3.5 h-3.5" />
            </button>
          </div>
        </Tile>

        <Tile icon={LuBeef} color="text-rose-400" bar="bg-rose-400" label="Protein" value={meals.protein} goal={targets.protein_g[0]} goalText={`${formatRange(targets.protein_g)} g`}>
          <button type="button" onClick={onOpenDiet} className="w-full h-9 flex items-center justify-between text-left">
            <span className="text-sm font-black font-mono text-white">{meals.protein} g</span>
            <span className="text-[11px] font-bold text-volt flex items-center">
              Tick meals <ChevronRight className="w-3.5 h-3.5" />
            </span>
          </button>
        </Tile>

        <Tile icon={Footprints} color="text-amber-400" bar="bg-amber-400" label="Steps" value={day.actual_steps} goal={targets.steps[0]} goalText={formatRange(targets.steps)}>
          <NumberField value={day.actual_steps} onCommit={(v) => update({ actual_steps: v })} max={200000} integer placeholder="0" aria-label="Steps" className={INPUT_CLASS} />
        </Tile>

        <Tile icon={Moon} color="text-indigo-400" bar="bg-indigo-400" label="Sleep" value={day.sleep_hours} goal={targets.sleep_h[0]} goalText={`${formatRange(targets.sleep_h)} hours`}>
          <NumberField value={day.sleep_hours} onCommit={(v) => update({ sleep_hours: v })} max={24} step="0.5" placeholder="0" aria-label="Sleep hours" className={INPUT_CLASS} />
        </Tile>
      </div>
    </div>
  );
}
