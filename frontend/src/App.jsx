import React, { useState, useEffect, useRef } from 'react';
import Navbar from './components/Navbar';
import BottomDock from './components/BottomDock';
import TodayTab from './components/TodayTab';
import WorkoutsTab from './components/WorkoutsTab';
import ProgressTab from './components/ProgressTab';
import DietTab from './components/DietTab';
import WorkoutModal from './components/WorkoutModal';
import WeightModal from './components/WeightModal';
import ExerciseGuideModal from './components/ExerciseGuideModal';
import RestTimer from './components/RestTimer';
import CelebrationModal from './components/CelebrationModal';
import { api } from './services/api';
import { sounds } from './utils/sound';
import { getCompletion, getDayCalories } from './utils/workout';
import { getIndianTodayIsoDate } from './utils/timeFormat';

const UNSAVED_KEY = '90days_v3_unsaved';

// Fields of a day that the user can change
const SAVED_FIELDS = [
  'started_at', 'ended_at', 'actual_weight_kg', 'actual_steps', 'actual_duration_min', 'rpe_rating',
  'water_l', 'sleep_hours', 'user_notes', 'meals', 'parsed_exercises', 'warmup_stretches', 'circuit', 'abs', 'cooldown_stretches',
];

function store(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch (e) {
    console.warn('Cache storage notice:', e);
  }
}

function readUnsaved() {
  try {
    return JSON.parse(localStorage.getItem(UNSAVED_KEY)) || [];
  } catch (e) {
    return [];
  }
}

// Drop the cached data of the previous plan
try {
  ['days', 'stats', 'weight'].forEach((key) => localStorage.removeItem(`90days_cache_${key}`));
} catch (e) {}

export default function App() {
  const [activeTab, setActiveTab] = useState('today');

  // Instant-load from local storage cache on refresh / visit
  const [allDays, setAllDays] = useState(() => {
    try {
      const saved = localStorage.getItem('90days_v3_days');
      return saved ? JSON.parse(saved) : [];
    } catch (e) {
      return [];
    }
  });

  const [stats, setStats] = useState(() => {
    try {
      const saved = localStorage.getItem('90days_v3_stats');
      return saved ? JSON.parse(saved) : null;
    } catch (e) {
      return null;
    }
  });

  const [weightHistory, setWeightHistory] = useState(() => {
    try {
      const saved = localStorage.getItem('90days_v3_weight');
      return saved ? JSON.parse(saved) : [];
    } catch (e) {
      return [];
    }
  });

  const [isLoading, setIsLoading] = useState(() => {
    try {
      const saved = localStorage.getItem('90days_v3_days');
      return !saved || JSON.parse(saved).length === 0;
    } catch (e) {
      return true;
    }
  });

  const [loadError, setLoadError] = useState(null);
  const [saveFailed, setSaveFailed] = useState(false);

  // Latest days for the save queue, which runs outside of rendering
  const daysRef = useRef(allDays);
  const unsavedRef = useRef(new Set(readUnsaved()));
  const saveTimersRef = useRef({});
  const saveChainRef = useRef(Promise.resolve());

  const applyDays = (days) => {
    daysRef.current = days;
    setAllDays(days);
    store('90days_v3_days', days);
  };

  const refreshStats = async () => {
    const [statsRes, weightRes] = await Promise.all([api.getStats(), api.getWeightHistory()]);
    setStats(statsRes);
    setWeightHistory(weightRes.logs);
    store('90days_v3_stats', statsRes);
    store('90days_v3_weight', weightRes.logs);
  };

  // Modals
  const [openWorkoutNumber, setOpenWorkoutNumber] = useState(null);
  const [celebratedDayNumber, setCelebratedDayNumber] = useState(null);
  const [selectedDayNumber, setSelectedDayNumber] = useState(null);
  const [selectedExerciseGuide, setSelectedExerciseGuide] = useState(null);
  const [isWeightModalOpen, setIsWeightModalOpen] = useState(false);

  // Rest Timer State
  const [isTimerOpen, setIsTimerOpen] = useState(false);
  const [timerSeconds, setTimerSeconds] = useState(90);
  const [isTimerRunning, setIsTimerRunning] = useState(false);
  const timerIntervalRef = useRef(null);

  // Load initial data with silent background refresh
  const loadData = async (silent = false) => {
    try {
      if (!silent) setIsLoading(true);
      setLoadError(null);
      const { days } = await api.getDays();
      // Keep changes that never reached the server and send them now
      const local = new Map(daysRef.current.map((d) => [d.day_number, d]));
      applyDays(days.map((d) => (unsavedRef.current.has(d.day_number) && local.get(d.day_number)) || d));
      unsavedRef.current.forEach((dayNumber) => queueSave(dayNumber));
      refreshStats().catch((e) => console.warn('Stats refresh failed:', e));
    } catch (err) {
      console.error('Failed to load application data:', err);
      // Only display block error if there is zero cached data to show
      if (allDays.length === 0) {
        setLoadError(err.message || 'Unable to connect to service.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    // If cached data exists, load silently in background without showing a spinner
    const hasCached = allDays && allDays.length > 0;
    loadData(hasCached);
  }, []);

  // Timer Tick logic
  useEffect(() => {
    if (isTimerRunning) {
      timerIntervalRef.current = setInterval(() => {
        setTimerSeconds((prev) => {
          if (prev <= 1) {
            clearInterval(timerIntervalRef.current);
            setIsTimerRunning(false);
            sounds.playTimerDone();
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    } else {
      if (timerIntervalRef.current) clearInterval(timerIntervalRef.current);
    }

    return () => {
      if (timerIntervalRef.current) clearInterval(timerIntervalRef.current);
    };
  }, [isTimerRunning]);

  const launchRestTimer = (seconds = 90) => {
    setTimerSeconds(seconds);
    setIsTimerRunning(true);
    setIsTimerOpen(true);
  };

  const handleToggleTimerRun = () => {
    if (timerSeconds <= 0) setTimerSeconds(90);
    setIsTimerRunning(!isTimerRunning);
  };

  const handleResetTimer = () => {
    setIsTimerRunning(false);
    setTimerSeconds(90);
  };

  const handleSetTimerPreset = (sec) => {
    setTimerSeconds(sec);
    setIsTimerRunning(true);
  };

  // Today's workout: the day the user picked, else today's date in India, else the first open day
  const todayIso = getIndianTodayIsoDate();
  const todayDay =
    allDays.find((d) => d.day_number === selectedDayNumber) ||
    allDays.find((d) => d.date === todayIso) ||
    allDays.find((d) => !d.completed) ||
    allDays[0] ||
    null;

  const markUnsaved = (dayNumber, isUnsaved) => {
    if (isUnsaved) unsavedRef.current.add(dayNumber);
    else unsavedRef.current.delete(dayNumber);
    store(UNSAVED_KEY, [...unsavedRef.current]);
  };

  const saveDay = (dayNumber, options) => {
    clearTimeout(saveTimersRef.current[dayNumber]);
    // One save at a time, so an older version can never overwrite a newer one
    saveChainRef.current = saveChainRef.current.then(async () => {
      const day = daysRef.current.find((d) => d.day_number === dayNumber);
      if (!day || !unsavedRef.current.has(dayNumber)) return;
      try {
        await api.updateDay(dayNumber, Object.fromEntries(SAVED_FIELDS.map((f) => [f, day[f] ?? null])), options);
        // Changes made while saving have their own save queued
        if (daysRef.current.find((d) => d.day_number === dayNumber) === day) markUnsaved(dayNumber, false);
        setSaveFailed(false);
        refreshStats().catch(() => {});
      } catch (e) {
        setSaveFailed(true);
      }
    });
  };

  const queueSave = (dayNumber) => {
    clearTimeout(saveTimersRef.current[dayNumber]);
    saveTimersRef.current[dayNumber] = setTimeout(() => saveDay(dayNumber), 600);
  };

  const saveAllUnsaved = (options) => unsavedRef.current.forEach((dayNumber) => saveDay(dayNumber, options));

  // Save at once when the app goes to the background, and again when the phone is back online
  useEffect(() => {
    const handleHide = () => {
      if (document.visibilityState === 'hidden') saveAllUnsaved({ keepalive: true });
    };
    const handleOnline = () => saveAllUnsaved();
    document.addEventListener('visibilitychange', handleHide);
    window.addEventListener('online', handleOnline);
    return () => {
      document.removeEventListener('visibilitychange', handleHide);
      window.removeEventListener('online', handleOnline);
    };
  }, []);

  // The only way to change a day: show it at once, then save it in the background
  const updateDay = (dayNumber, mutate) => {
    const current = daysRef.current.find((d) => d.day_number === dayNumber);
    if (!current) return;
    const next = structuredClone(current);
    mutate(next);
    next.completion_percentage = getCompletion(next);
    next.completed = next.completion_percentage === 100;
    if (next.completed && !current.completed) setCelebratedDayNumber(dayNumber);
    markUnsaved(dayNumber, true);
    applyDays(daysRef.current.map((d) => (d.day_number === dayNumber ? next : d)));
    queueSave(dayNumber);
  };

  const handleDeleteWeightLog = async (dayNumber) => {
    try {
      await api.deleteWeightLog(dayNumber);
      await loadData(true);
    } catch (e) {
      console.error('Delete weight log failed:', e);
    }
  };

  const openWorkout = allDays.find((d) => d.day_number === openWorkoutNumber) || null;
  const celebratedDay = allDays.find((d) => d.day_number === celebratedDayNumber) || null;
  const currentWeight = stats?.weight_stats?.current_weight_kg;

  return (
    <div className="min-h-screen bg-dark-900 text-slate-100 flex flex-col font-sans">
      {/* 1. TOP HEADER APP BAR */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        stats={stats}
        onOpenWeightModal={() => setIsWeightModalOpen(true)}
        onToggleTimer={() => setIsTimerOpen(!isTimerOpen)}
        timerRemaining={timerSeconds}
        isTimerRunning={isTimerRunning}
      />

      {/* 2. MAIN WORKSPACE VIEW */}
      <main className="flex-1 max-w-7xl w-full mx-auto p-3 sm:p-6 pb-4 md:pb-8">
        {saveFailed && (
          <div role="alert" className="mb-3 p-3 rounded-2xl bg-rose-500/10 border border-rose-500/30 text-rose-200 text-xs flex items-center justify-between gap-3">
            <span>Your last changes are kept on this phone but not saved online yet.</span>
            <button type="button" onClick={() => saveAllUnsaved()} className="px-3 py-1.5 rounded-lg bg-rose-500/20 font-bold shrink-0">Retry</button>
          </div>
        )}
        {isLoading ? (
          <div className="py-24 text-center">
            <div className="w-10 h-10 border-2 border-volt border-t-transparent rounded-full animate-spin mx-auto mb-4" />
            <h3 className="text-sm font-bold text-white font-heading">Loading Your 90-Day Plan</h3>
            <p className="text-xs text-zinc-400 mt-1">Syncing your workouts, weights, and daily targets...</p>
          </div>
        ) : loadError ? (
          <div className="py-12 px-4 max-w-md mx-auto text-center bg-dark-850 rounded-3xl border border-rose-500/30 shadow-2xl">
            <div className="w-10 h-10 rounded-2xl bg-rose-500/10 text-rose-400 flex items-center justify-center mx-auto mb-3 font-bold text-lg">
              !
            </div>
            <h3 className="text-base font-bold text-white font-heading mb-1">Unable to Load Plan</h3>
            <p className="text-xs text-zinc-400 mb-4">Please check your internet connection and try again.</p>
            <button
              onClick={() => loadData()}
              className="px-5 py-2.5 rounded-xl bg-volt text-dark-950 font-black text-xs hover:bg-[#b8e600] active:scale-95 transition"
            >
              Reload Training Plan
            </button>
          </div>
        ) : (
          <>
            <div className={activeTab === 'today' ? 'block' : 'hidden'}>
              <TodayTab
                todayDay={todayDay}
                allDays={allDays}
                stats={stats}
                weightHistory={weightHistory}
                onOpenWeightModal={() => setIsWeightModalOpen(true)}
                onOpenDiet={() => setActiveTab('diet')}
                onSelectDay={(d) => setSelectedDayNumber(d.day_number)}
                onUpdateDay={updateDay}
                onLaunchRestTimer={launchRestTimer}
                onOpenExerciseGuide={(ex) => setSelectedExerciseGuide(ex)}
              />
            </div>

            <div className={activeTab === 'workouts' ? 'block' : 'hidden'}>
              <WorkoutsTab
                allDays={allDays}
                stats={stats}
                onOpenWorkoutModal={(d) => setOpenWorkoutNumber(d.day_number)}
              />
            </div>

            <div className={activeTab === 'progress' ? 'block' : 'hidden'}>
              <ProgressTab
                stats={stats}
                weightHistory={weightHistory}
                onOpenWeightModal={() => setIsWeightModalOpen(true)}
                onDeleteWeightLog={handleDeleteWeightLog}
              />
            </div>

            <div className={activeTab === 'diet' ? 'block' : 'hidden'}>
              <DietTab day={todayDay} onUpdateDay={updateDay} />
            </div>
          </>
        )}
      </main>

      {/* 3. MOBILE BOTTOM DOCK (4 SEGMENTS) */}
      <BottomDock activeTab={activeTab} setActiveTab={setActiveTab} />

      {/* 5. WORKOUT EXECUTION MODAL */}
      <WorkoutModal
        day={openWorkout}
        onClose={() => setOpenWorkoutNumber(null)}
        onUpdateDay={updateDay}
        onLaunchRestTimer={launchRestTimer}
        onOpenExerciseGuide={(ex) => setSelectedExerciseGuide(ex)}
        stats={stats}
        allDays={allDays}
      />

      {/* 4. REST TIMER FLOATING CARD (Rendered after WorkoutModal so it stays on top) */}
      <RestTimer
        isOpen={isTimerOpen}
        onClose={() => setIsTimerOpen(false)}
        secondsLeft={timerSeconds}
        isRunning={isTimerRunning}
        onToggleRun={handleToggleTimerRun}
        onReset={handleResetTimer}
        onSetPreset={handleSetTimerPreset}
      />

      {/* 6. WEIGH-IN MODAL */}
      <WeightModal
        isOpen={isWeightModalOpen}
        onClose={() => setIsWeightModalOpen(false)}
        currentWeight={currentWeight}
        onWeightLogged={() => loadData(true)}
      />

      {/* 7. EXERCISE FORM GUIDE MODAL */}
      <ExerciseGuideModal
        exercise={selectedExerciseGuide}
        onClose={() => setSelectedExerciseGuide(null)}
      />

      {/* 8. 100% COMPLETION */}
      <CelebrationModal
        isOpen={!!celebratedDay}
        onClose={() => setCelebratedDayNumber(null)}
        day={celebratedDay}
        stats={stats}
        caloriesBurned={getDayCalories(celebratedDay, celebratedDay?.actual_weight_kg || currentWeight || 90).done}
      />

    </div>
  );
}

