import React, { useState, useEffect } from 'react';
import { Check, CheckCircle2, ChevronDown, ChevronUp, Clock, Minus, Plus } from 'lucide-react';
import { TbBarbell, TbStretching, TbStretching2 } from 'react-icons/tb';
import { FaFireFlameCurved, FaPersonRunning, FaStopwatch } from 'react-icons/fa6';
import { sounds } from '../utils/sound';
import { stampActivity, toKcal } from '../utils/workout';
import { formatTimeOfDay, formatStopwatch } from '../utils/timeFormat';
import { getExerciseHistory, getNextTarget, getPreviousSet, checkSetProgress, calculateWorkoutVolume } from '../utils/progressiveOverload';
import { getPhase } from '../utils/plan';
import ChecklistSection from './ChecklistSection';
import NumberField from './NumberField';

const FIELD_CLASS = 'w-full bg-dark-850 border border-white/10 rounded-xl px-2.5 py-2 text-xs font-mono font-bold text-white focus:outline-none focus:border-volt';
const SET_INPUT_CLASS = 'w-full bg-dark-850 border border-white/10 rounded-xl px-1.5 py-2 text-sm text-center font-bold text-white focus:outline-none focus:border-volt placeholder:text-zinc-600 min-h-[38px]';

function SessionClock({ day }) {
  const [now, setNow] = useState(Date.now());
  const isActive = day.started_at && !day.completed;

  useEffect(() => {
    if (!isActive) return undefined;
    setNow(Date.now());
    const interval = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(interval);
  }, [isActive, day.started_at]);

  if (day.completed) {
    return (
      <span className="flex items-center space-x-1.5 text-emerald-400 font-bold">
        <CheckCircle2 className="w-3.5 h-3.5 fill-emerald-400/20" />
        <span>Session Completed{day.actual_duration_min ? ` • ${day.actual_duration_min} mins total` : ''}</span>
      </span>
    );
  }
  if (!isActive) {
    return (
      <span className="text-zinc-400 flex items-center space-x-1 text-[11px]">
        <Clock className="w-3.5 h-3.5 text-zinc-500" />
        <span>Timer starts on your first tick</span>
      </span>
    );
  }
  const start = new Date(day.started_at).getTime();
  let seconds = Math.max(0, (now - start) / 1000);
  // A session left open for hours shows the time up to the last activity
  if (seconds > 4 * 3600 && day.ended_at) seconds = (new Date(day.ended_at).getTime() - start) / 1000;
  return (
    <span className="flex items-center space-x-2 text-volt font-bold">
      <span className="relative inline-flex rounded-full h-2 w-2 bg-volt" />
      <span className="font-heading font-black text-[11px] tracking-wide">ACTIVE SESSION</span>
      <span className="font-mono text-white bg-dark-900 px-2 py-0.5 rounded-md border border-white/10 font-bold">
        ⏱ {formatStopwatch(seconds)}
      </span>
    </span>
  );
}

export default function InteractiveWorkoutSection({ day, onUpdateDay, onLaunchRestTimer, onOpenExerciseGuide, stats, allDays = [] }) {
  const [collapsedExercises, setCollapsedExercises] = useState({});
  if (!day) return null;

  const phase = getPhase(day);
  const lifts = day.parsed_exercises || [];
  const userWeight = day.actual_weight_kg || stats?.weight_stats?.current_weight_kg || 90;
  const volume = calculateWorkoutVolume(day);
  const allLiftsDone = lifts.length > 0 && lifts.every((lift) => lift.logged_sets.every((s) => s.completed));

  const update = (mutate) => onUpdateDay(day.day_number, mutate);

  // Any tick or logged number also runs the session clock
  const logActivity = (mutate) => update((d) => {
    mutate(d);
    stampActivity(d);
  });

  const toggleItem = (section) => (idx) => {
    sounds.playSetCheck();
    logActivity((d) => { d[section][idx].completed = !d[section][idx].completed; });
  };

  const toggleSet = (exIdx, setIdx) => {
    if (!lifts[exIdx].logged_sets[setIdx].completed) sounds.playSetCheck();
    logActivity((d) => {
      const set = d.parsed_exercises[exIdx].logged_sets[setIdx];
      set.completed = !set.completed;
    });
  };

  const setValues = (exIdx, setIdx, values) =>
    logActivity((d) => { Object.assign(d.parsed_exercises[exIdx].logged_sets[setIdx], values); });

  const copyLastSession = (exIdx, history) => logActivity((d) => {
    d.parsed_exercises[exIdx].logged_sets.forEach((set, i) => {
      const past = getPreviousSet(history, i);
      set.weight_kg = Number(past?.weight_kg) || '';
      set.reps = Number(past?.reps) || '';
    });
  });

  const addSet = (exIdx) => update((d) => {
    const sets = d.parsed_exercises[exIdx].logged_sets;
    sets.push({ set_num: sets.length + 1, weight_kg: '', reps: '', completed: false });
  });

  const removeSet = (exIdx) => update((d) => { d.parsed_exercises[exIdx].logged_sets.pop(); });

  const openGuide = (item) => onOpenExerciseGuide({ name: item.name, target: item.target || item.prescription || item.reps_or_time, note: item.note, focus: item.focus });

  const sections = [
    { key: 'warmup_stretches', title: 'Dynamic Warm-Up', icon: TbStretching2, tone: 'amber' },
    { key: 'parsed_exercises' },
    { key: 'circuit', title: day.is_rest_day ? 'Outdoor Steps' : 'Cardio Circuit', icon: FaPersonRunning, tone: 'cyan', restSec: day.is_rest_day ? null : phase.circuit_rest_sec },
    { key: 'abs', title: 'Abs Circuit', icon: FaFireFlameCurved, tone: 'rose', restSec: phase.circuit_rest_sec },
    { key: 'cooldown_stretches', title: day.is_rest_day ? 'Full-Body Stretch' : 'Cool-Down Stretches', icon: TbStretching, tone: 'purple' },
  ].filter((s) => (day[s.key] || []).length > 0);

  const renderStrength = (number) => (
    <div key="strength" className="p-3.5 rounded-2xl bg-dark-900 border border-white/[0.06] space-y-3">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center space-x-1.5 text-xs font-bold text-white font-heading">
          <span className="w-5 h-5 rounded-md bg-volt/20 text-volt flex items-center justify-center text-[10px] font-bold">{number}</span>
          <TbBarbell className="w-4 h-4 text-volt" />
          <span>Strength Training</span>
        </div>
        <div className="flex items-center space-x-2 shrink-0">
          {volume.totalCompletedVolumeKg > 0 && (
            <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-cyan-500/15 text-cyan-400 border border-cyan-500/25" title="Total completed tonnage lifted">
              {volume.totalCompletedVolumeKg.toLocaleString()} kg
            </span>
          )}
          <button
            type="button"
            onClick={() => onLaunchRestTimer(phase.strength_rest_sec)}
            className="px-2 py-1 rounded-lg bg-white/5 hover:bg-white/10 border border-white/10 text-rose-300 text-[10px] font-mono font-bold flex items-center space-x-1"
            title="Start the rest timer"
          >
            <FaStopwatch className="w-3 h-3" />
            <span>{phase.strength_rest_sec}s</span>
          </button>
          <span className="text-[10px] font-mono text-zinc-400">{lifts.length} Lifts</span>
        </div>
      </div>

      <p className="text-[11px] text-zinc-400">{phase.name}: {phase.strength}</p>

      {allLiftsDone && !day.completed && (
        <div className="p-2.5 rounded-xl bg-amber-500/10 border border-amber-500/25 text-amber-300 text-xs">
          <span className="font-bold">⚡ All main lifts completed!</span>{' '}
          <span className="text-zinc-300 text-[11px]">Finish the remaining sections to reach 100%.</span>
        </div>
      )}

      {lifts.map((ex, exIdx) => {
        const sets = ex.logged_sets;
        const history = getExerciseHistory(ex.name, day.day_number, allDays);
        const nextTarget = getNextTarget(history, ex.target);
        const isDone = sets.every((s) => s.completed);
        const isCollapsed = collapsedExercises[exIdx];
        const isTimed = ex.target.includes('sec');
        const unit = isTimed ? 's' : 'r';
        const describe = (set) => `${Number(set.weight_kg) > 0 ? `${set.weight_kg}kg × ` : ''}${set.reps || 0}${unit}`;

        return (
          <div key={ex.name} className="rounded-2xl bg-dark-850/90 border border-white/[0.06] overflow-hidden transition">
            <div className="p-3 flex items-center justify-between gap-2 border-b border-white/[0.04]">
              <button type="button" onClick={() => openGuide(ex)} className="flex items-center space-x-3 flex-1 min-w-0 text-left" title="Tap to see form guide">
                <span className="w-12 h-12 rounded-xl bg-dark-950 flex items-center justify-center shrink-0 text-volt border border-white/5">
                  <TbBarbell className="w-5 h-5" />
                </span>
                <span className="flex-1 min-w-0">
                  <span className="flex items-center space-x-2">
                    <span className="text-xs font-bold text-white truncate font-heading">{ex.name}</span>
                    {isDone && <span className="px-1.5 py-0.5 rounded text-[9px] font-black bg-emerald-500/20 text-emerald-400 shrink-0">DONE ✓</span>}
                  </span>
                  {ex.note && <span className="block text-[10px] text-zinc-400 mt-0.5">{ex.note}</span>}
                  <span className="flex flex-wrap items-center gap-x-2 gap-y-0.5 text-[10px] text-zinc-400 font-mono mt-0.5">
                    <span>Target: {ex.target}</span>
                    {history && <span className="text-volt font-bold">⚡ Last: {describe(history.topLastSet)}</span>}
                    {history && <span className="text-amber-400 font-bold">🏆 PR: {describe(history.allTimeBest)}</span>}
                    <span className="text-amber-400 font-bold">~{toKcal(ex.met_min * sets.length, userWeight)} kcal</span>
                  </span>
                </span>
              </button>

              <div className="flex items-center space-x-1.5 shrink-0">
                <button
                  type="button"
                  onClick={() => setCollapsedExercises((prev) => ({ ...prev, [exIdx]: !prev[exIdx] }))}
                  aria-label={isCollapsed ? 'Show sets' : 'Hide sets'}
                  className="p-1 rounded-lg text-zinc-400 hover:text-white"
                >
                  {isCollapsed ? <ChevronDown className="w-4 h-4" /> : <ChevronUp className="w-4 h-4" />}
                </button>
              </div>
            </div>

            {!isCollapsed && (
              <div className="p-3 space-y-2">
                {history && (
                  <div className="flex items-center justify-between gap-2 bg-cyan-500/10 border border-cyan-500/20 rounded-lg px-2.5 py-1.5">
                    <span className="text-[11px] text-cyan-300">{nextTarget && `🎯 ${nextTarget}`}</span>
                    <button
                      type="button"
                      onClick={() => copyLastSession(exIdx, history)}
                      title="Fill all sets from the previous session"
                      className="px-2 py-1 rounded-lg text-[10px] font-bold text-volt bg-volt/10 hover:bg-volt/20 border border-volt/25 transition active:scale-95 shrink-0"
                    >
                      ⚡ Copy Last
                    </button>
                  </div>
                )}
                <div className="grid grid-cols-12 gap-2 text-[10px] font-bold text-zinc-500 uppercase tracking-wider px-1">
                  <div className="col-span-2">Set</div>
                  <div className="col-span-4 text-center">Weight (kg)</div>
                  <div className="col-span-4 text-center">{isTimed ? 'Seconds' : 'Reps'}</div>
                  <div className="col-span-2 text-center">Done</div>
                </div>

                {sets.map((set, setIdx) => {
                  const prevSet = getPreviousSet(history, setIdx);
                  const progress = checkSetProgress(set.weight_kg, set.reps, prevSet?.weight_kg, prevSet?.reps, history?.allTimeBest);
                  return (
                    <div
                      key={setIdx}
                      className={`grid grid-cols-12 gap-2 items-center p-2 rounded-xl transition ${
                        set.completed ? 'bg-emerald-500/10 border border-emerald-500/20' : 'bg-dark-900 border border-white/[0.04]'
                      }`}
                    >
                      <div className="col-span-2 flex flex-col justify-center">
                        <span className="w-5 h-5 rounded-md bg-white/5 text-zinc-300 flex items-center justify-center text-[10px] font-mono font-bold">{setIdx + 1}</span>
                        {prevSet && (
                          <button
                            type="button"
                            onClick={() => setValues(exIdx, setIdx, { weight_kg: prevSet.weight_kg, reps: prevSet.reps })}
                            className="mt-1 px-1 py-0.5 rounded text-[8px] font-mono font-bold bg-volt/15 text-volt hover:bg-volt/25 border border-volt/30 transition active:scale-95 text-left truncate"
                            title="Copy last session's numbers into this set"
                          >
                            👻 {Number(prevSet.weight_kg) > 0 ? `${prevSet.weight_kg}k` : `${prevSet.reps}${unit}`}
                          </button>
                        )}
                      </div>
                      <input
                        type="number"
                        step="0.5"
                        min="0"
                        inputMode="decimal"
                        aria-label={`${ex.name} set ${setIdx + 1} weight`}
                        value={set.weight_kg ?? ''}
                        onChange={(e) => setValues(exIdx, setIdx, { weight_kg: e.target.value })}
                        onFocus={(e) => e.target.select()}
                        placeholder={prevSet?.weight_kg ? String(prevSet.weight_kg) : '–'}
                        className={`col-span-4 ${SET_INPUT_CLASS}`}
                      />
                      <input
                        type="number"
                        min="0"
                        inputMode="numeric"
                        aria-label={`${ex.name} set ${setIdx + 1} ${isTimed ? 'seconds' : 'reps'}`}
                        value={set.reps ?? ''}
                        onChange={(e) => setValues(exIdx, setIdx, { reps: e.target.value })}
                        onFocus={(e) => e.target.select()}
                        placeholder={prevSet?.reps ? String(prevSet.reps) : ex.target.replace(/^.*?×/, '').match(/^[\d–]+/)?.[0]}
                        className={`col-span-4 ${SET_INPUT_CLASS}`}
                      />
                      <div className="col-span-2 flex flex-col items-center justify-center space-y-0.5">
                        <button
                          type="button"
                          onClick={() => toggleSet(exIdx, setIdx)}
                          aria-label={`${ex.name} set ${setIdx + 1} done`}
                          aria-pressed={!!set.completed}
                          className={`w-10 h-10 min-w-[40px] min-h-[40px] rounded-xl flex items-center justify-center transition active:scale-90 ${
                            set.completed ? 'bg-emerald-400 text-dark-950 font-bold' : 'bg-white/5 border border-zinc-700 text-zinc-500 hover:text-white'
                          }`}
                        >
                          <Check className="w-3.5 h-3.5 stroke-[3]" />
                        </button>
                        {progress && (
                          <span className={`text-[8px] leading-tight px-1 py-0.5 rounded font-mono font-black uppercase text-center ${
                            progress.isPR ? 'bg-amber-400 text-dark-950' : 'bg-white/10 text-zinc-400'
                          }`}>
                            {progress.label}
                          </span>
                        )}
                      </div>
                    </div>
                  );
                })}

                <div className="flex items-center justify-end space-x-2">
                  {sets.length > 1 && (
                    <button type="button" onClick={() => removeSet(exIdx)} className="px-2.5 py-1.5 rounded-lg text-[10px] font-bold text-zinc-400 hover:text-white bg-white/5 border border-white/10 flex items-center space-x-1">
                      <Minus className="w-3 h-3" />
                      <span>Remove set</span>
                    </button>
                  )}
                  <button type="button" onClick={() => addSet(exIdx)} className="px-2.5 py-1.5 rounded-lg text-[10px] font-bold text-volt bg-volt/10 border border-volt/25 flex items-center space-x-1">
                    <Plus className="w-3 h-3" />
                    <span>Add set</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );

  return (
    <div className="space-y-4">
      <div className="p-3.5 rounded-2xl bg-dark-850 border border-white/[0.08] flex items-center justify-between text-xs flex-wrap gap-2">
        <SessionClock day={day} />
        {day.started_at && (
          <span className="text-zinc-400 text-[11px] font-mono">
            Started {formatTimeOfDay(day.started_at)}
            {day.ended_at && ` • Last activity ${formatTimeOfDay(day.ended_at)}`}
          </span>
        )}
      </div>

      {sections.map(({ key, ...section }, i) => (key === 'parsed_exercises' ? renderStrength(i + 1) : (
        <ChecklistSection
          key={key}
          {...section}
          number={i + 1}
          items={day[key]}
          weightKg={userWeight}
          onRest={onLaunchRestTimer}
          onToggle={toggleItem(key)}
          onOpenGuide={openGuide}
        />
      )))}

      <div className="p-3.5 rounded-2xl bg-dark-900 border border-white/[0.06] space-y-3">
        <h4 className="text-xs font-bold text-white font-heading">Session Vitals & Notes</h4>
        <div className="grid grid-cols-3 gap-2">
          <label className="block text-[10px] font-bold text-zinc-400 uppercase">
            <span className="block mb-1">Weight (kg)</span>
            <NumberField value={day.actual_weight_kg} onCommit={(v) => update((d) => { d.actual_weight_kg = v; })} min={30} max={300} step="0.05" placeholder={String(day.target_weight_kg)} className={FIELD_CLASS} />
          </label>
          <label className="block text-[10px] font-bold text-zinc-400 uppercase">
            <span className="block mb-1">Effort (1–10)</span>
            <NumberField value={day.rpe_rating} onCommit={(v) => update((d) => { d.rpe_rating = v; })} min={1} max={10} step="0.5" placeholder="7" className={FIELD_CLASS} />
          </label>
          <label className="block text-[10px] font-bold text-zinc-400 uppercase">
            <span className="block mb-1">Time (min)</span>
            <NumberField value={day.actual_duration_min} onCommit={(v) => update((d) => { d.actual_duration_min = v; })} max={1440} integer placeholder={day.is_rest_day ? '20' : '120'} className={FIELD_CLASS} />
          </label>
        </div>
        <label className="block text-[10px] font-bold text-zinc-400 uppercase">
          <span className="block mb-1">Joint Comfort & Notes</span>
          <textarea
            rows="2"
            value={day.user_notes || ''}
            onChange={(e) => update((d) => { d.user_notes = e.target.value; })}
            placeholder="e.g. Joints felt great, increased load on incline press..."
            className="w-full bg-dark-850 border border-white/10 rounded-xl p-2.5 text-xs text-white normal-case font-normal focus:outline-none focus:border-volt"
          />
        </label>
      </div>
    </div>
  );
}
