import React, { useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';
import plan from '../utils/plan';

const { metrics, dates, device } = plan.inbody;
const SHORT_COUNT = 6;

// Side-by-side InBody scans
export default function InBodyCard() {
  const [showAll, setShowAll] = useState(false);
  const rows = showAll ? metrics : metrics.slice(0, SHORT_COUNT);

  return (
    <div className="p-4 rounded-2xl bg-dark-850 border border-white/[0.06]">
      <div className="flex items-center justify-between mb-3">
        <h4 className="text-xs font-bold text-white font-heading">InBody Scan Comparison</h4>
        <span className="text-[10px] text-zinc-500 font-mono">{device}</span>
      </div>
      <table className="w-full text-xs">
        <thead>
          <tr className="text-[10px] text-zinc-500 text-right">
            <th className="text-left font-bold pb-2">Metric</th>
            {dates.map((d) => <th key={d} className="font-bold pb-2 pl-2">{d}</th>)}
            <th className="font-bold pb-2 pl-2">Change</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((m) => {
            const change = Number((m.values[1] - m.values[0]).toFixed(2));
            const isGood = m.better === 'up' ? change > 0 : change < 0;
            const color = !m.better || change === 0 ? 'text-zinc-400' : isGood ? 'text-emerald-400' : 'text-rose-400';
            return (
              <tr key={m.name} className="border-t border-white/[0.04] text-right font-mono">
                <td className="text-left py-2 font-sans">
                  <span className="block text-zinc-200 font-semibold">{m.name}{m.unit && ` (${m.unit})`}</span>
                  <span className="block text-[10px] text-zinc-500">{m.range}</span>
                </td>
                <td className="text-zinc-400 pl-2">{m.values[0].toLocaleString('en-IN')}</td>
                <td className="text-white font-bold pl-2">{m.values[1].toLocaleString('en-IN')}</td>
                <td className={`font-bold pl-2 ${color}`}>{change > 0 ? `+${change}` : change}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <button type="button" onClick={() => setShowAll(!showAll)} className="mt-2 text-[11px] font-bold text-volt flex items-center space-x-1">
        <span>{showAll ? 'Show less' : `Show all ${metrics.length} metrics`}</span>
        {showAll ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
      </button>
    </div>
  );
}
