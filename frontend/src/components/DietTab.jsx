import React, { useEffect, useState } from 'react';
import { Check, ShoppingCart, Repeat, Lightbulb } from 'lucide-react';
import { LuSalad } from 'react-icons/lu';
import { api } from '../services/api';
import { sounds } from '../utils/sound';
import plan, { formatRange, getMealTotals } from '../utils/plan';

const { targets, diet } = plan;

const MACROS = [
  { key: 'kcal', label: 'Calories', unit: 'kcal', range: targets.kcal, text: 'text-volt', bar: 'bg-volt' },
  { key: 'protein', label: 'Protein', unit: 'g', range: targets.protein_g, text: 'text-rose-400', bar: 'bg-rose-400' },
  { key: 'carbs', label: 'Carbs', unit: 'g', range: targets.carbs_g, text: 'text-amber-400', bar: 'bg-amber-400' },
  { key: 'fat', label: 'Fats', unit: 'g', range: targets.fat_g, text: 'text-cyan-400', bar: 'bg-cyan-400' },
];

export default function DietTab({ day, onUpdateDay }) {
  const [stocked, setStocked] = useState([]);
  const [groceryError, setGroceryError] = useState(false);

  useEffect(() => {
    api.getProfile().then((profile) => setStocked(profile?.grocery_stocked || [])).catch(() => {});
  }, []);

  if (!day) return null;

  const totals = getMealTotals(day);
  const swaps = diet.swaps[day.weekday];
  const doneCount = diet.meals.filter((m) => day.meals?.[m.key]?.done).length;

  const toggleMeal = (key, field) => {
    if (field === 'done') sounds.playSetCheck();
    onUpdateDay(day.day_number, (d) => {
      const meal = d.meals?.[key] || {};
      d.meals = { ...d.meals, [key]: { ...meal, [field]: !meal[field] } };
    });
  };

  const toggleStocked = async (key) => {
    const previous = stocked;
    const next = stocked.includes(key) ? stocked.filter((k) => k !== key) : [...stocked, key];
    setStocked(next);
    try {
      await api.updateProfile({ grocery_stocked: next });
      setGroceryError(false);
    } catch (e) {
      setStocked(previous);
      setGroceryError(true);
    }
  };

  return (
    <div className="space-y-4 max-w-3xl mx-auto animate-in fade-in duration-300">
      {/* 1. TODAY'S MACROS */}
      <div className="p-4 sm:p-6 rounded-3xl bg-dark-850 border border-white/[0.08] shadow-2xl">
        <div className="flex items-start justify-between gap-3 mb-4">
          <div>
            <span className="text-[10px] font-black tracking-widest uppercase text-volt">Pure-Vegetarian Diet Plan</span>
            <h2 className="text-2xl sm:text-3xl font-black font-heading text-white tracking-tight">Eat for Day {day.day_number}</h2>
            <p className="text-xs text-zinc-400">{day.weekday}, {day.date_display} • {doneCount}/{diet.meals.length} meals eaten</p>
          </div>
          <div className="w-11 h-11 rounded-2xl bg-volt/15 border border-volt/30 text-volt flex items-center justify-center shrink-0">
            <LuSalad className="w-5 h-5" />
          </div>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
          {MACROS.map((m) => (
            <div key={m.key} className="p-3 rounded-2xl bg-dark-900 border border-white/[0.06]">
              <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-500 block">{m.label}</span>
              <span className={`text-base font-black font-heading ${m.text}`}>{totals[m.key].toLocaleString('en-IN')} {m.unit}</span>
              <div className="w-full h-1.5 rounded-full bg-dark-950 overflow-hidden my-1.5">
                <div className={`h-full rounded-full ${m.bar}`} style={{ width: `${Math.min(100, (totals[m.key] / m.range[0]) * 100)}%` }} />
              </div>
              <span className="text-[10px] text-zinc-500 font-mono">of {formatRange(m.range)}</span>
            </div>
          ))}
        </div>
        <p className="text-[11px] text-zinc-400 mt-3">
          Also today: {formatRange(targets.water_l)} L water and at most {targets.oil_tsp[1]} tsp oil or ghee.
        </p>
      </div>

      {/* 2. MEALS */}
      <div className="p-3.5 rounded-2xl bg-dark-900 border border-white/[0.06] space-y-2">
        <h3 className="text-xs font-bold text-white font-heading mb-1">Today's Meals</h3>
        {diet.meals.map((meal) => {
          const state = day.meals?.[meal.key] || {};
          const swap = swaps[meal.key];
          const isSwapped = state.swap && swap;
          return (
            <div
              key={meal.key}
              className={`p-3 rounded-xl flex items-start justify-between gap-3 border ${
                state.done ? 'bg-emerald-500/10 border-emerald-500/20' : 'bg-dark-850 border-white/[0.04]'
              }`}
            >
              <div className="flex-1 min-w-0 space-y-1">
                <div className="flex items-baseline space-x-2">
                  <span className="text-xs font-bold text-white font-heading">{meal.name}</span>
                  <span className="text-[10px] font-mono text-zinc-500">{meal.time}</span>
                </div>
                <p className={`text-xs leading-relaxed ${state.done ? 'text-zinc-400' : 'text-zinc-200'}`}>{isSwapped ? swap : meal.food}</p>
                <p className="text-[10px] font-mono text-amber-400 font-bold">
                  {isSwapped && '≈ '}{meal.kcal} kcal • {meal.protein}g protein • {meal.carbs}g carbs • {meal.fat}g fat
                </p>
                {!isSwapped && <p className="text-[11px] text-zinc-500">{meal.tip}</p>}
                {swap && (
                  <button
                    type="button"
                    onClick={() => toggleMeal(meal.key, 'swap')}
                    className="mt-1 px-2.5 py-1.5 rounded-lg text-[10px] font-bold text-volt bg-volt/10 border border-volt/25 inline-flex items-center space-x-1"
                  >
                    <Repeat className="w-3 h-3" />
                    <span>{isSwapped ? 'Back to standard meal' : `${day.weekday} swap: ${swap}`}</span>
                  </button>
                )}
              </div>
              <button
                type="button"
                onClick={() => toggleMeal(meal.key, 'done')}
                aria-label={`Mark ${meal.name} eaten`}
                aria-pressed={!!state.done}
                className={`w-10 h-10 min-w-[40px] rounded-xl flex items-center justify-center transition active:scale-90 ${
                  state.done ? 'bg-emerald-400 text-dark-950' : 'border border-zinc-700 hover:border-zinc-500 text-transparent'
                }`}
              >
                <Check className="w-4 h-4 stroke-[3]" />
              </button>
            </div>
          );
        })}
        <p className="text-[10px] text-zinc-500 px-1">≈ Swaps count with the numbers of the meal they replace. Weigh your portions for exact values.</p>
      </div>

      {/* 3. GROCERY CHECKLIST */}
      <div className="p-3.5 rounded-2xl bg-dark-900 border border-white/[0.06] space-y-2">
        <div className="flex items-center justify-between mb-1">
          <h3 className="text-xs font-bold text-white font-heading flex items-center space-x-1.5">
            <ShoppingCart className="w-4 h-4 text-cyan-400" />
            <span>Weekly Grocery Checklist</span>
          </h3>
          <span className="text-[10px] font-mono text-zinc-400">{stocked.length}/{diet.grocery.length} Stocked</span>
        </div>
        {groceryError && <p className="text-[11px] text-rose-300">Couldn't save the checklist. Please try again.</p>}
        {diet.grocery.map((g) => {
          const isStocked = stocked.includes(g.key);
          return (
            <button
              key={g.key}
              type="button"
              onClick={() => toggleStocked(g.key)}
              aria-pressed={isStocked}
              className={`w-full p-2.5 rounded-xl flex items-center justify-between gap-3 text-left border ${
                isStocked ? 'bg-emerald-500/10 border-emerald-500/20' : 'bg-dark-850 border-white/[0.04]'
              }`}
            >
              <span className="min-w-0">
                <span className="block text-xs font-bold text-white">{g.name}</span>
                <span className="block text-[11px] text-zinc-400">{g.items}</span>
              </span>
              <span className={`w-6 h-6 rounded-lg flex items-center justify-center shrink-0 ${isStocked ? 'bg-emerald-400 text-dark-950' : 'border border-zinc-700 text-transparent'}`}>
                <Check className="w-3.5 h-3.5 stroke-[3]" />
              </span>
            </button>
          );
        })}
      </div>

      {/* 4. RULES */}
      <div className="p-3.5 rounded-2xl bg-dark-900 border border-white/[0.06]">
        <h3 className="text-xs font-bold text-white font-heading flex items-center space-x-1.5 mb-2.5">
          <Lightbulb className="w-4 h-4 text-amber-400" />
          <span>Food Rules</span>
        </h3>
        <ul className="space-y-2.5">
          {diet.rules.map((r) => (
            <li key={r.title} className="text-xs text-zinc-300 leading-relaxed">
              <span className="text-white font-bold">{r.title}.</span> {r.text}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
