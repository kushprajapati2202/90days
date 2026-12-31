/**
 * Progressive Overload & Weight Memory Engine
 * Computes historical lifting performance, personal records, and progressive overload targets.
 */

/**
 * Find previous performance for a given movement prior to the current day.
 * @param {string} exerciseName - Name of the exercise
 * @param {number} currentDayNumber - Active day number
 * @param {Array} allDays - All days in the workout plan
 * @returns {Object|null} Historical lifting stats
 */
export function getExerciseHistory(exerciseName, currentDayNumber, allDays = []) {
  if (!exerciseName || !allDays || !Array.isArray(allDays) || allDays.length === 0) {
    return null;
  }

  const cleanName = exerciseName.trim().toLowerCase();
  let lastSession = null;
  let allRecordedSets = [];

  // Sort days ascending to ensure chronological evaluation
  const sortedDays = [...allDays].sort((a, b) => (a.day_number || 0) - (b.day_number || 0));

  for (const day of sortedDays) {
    // Only look at days prior to current day
    if (day.day_number >= currentDayNumber) continue;

    const exercises = day.parsed_exercises || [];
    const matched = exercises.find((e) => (e.name || '').trim().toLowerCase() === cleanName);

    if (matched && matched.logged_sets && matched.logged_sets.length > 0) {
      // Filter sets with actual recorded numeric weight or reps
      const validSets = matched.logged_sets.filter((s) => {
        const w = Number(s.weight_kg) || 0;
        const r = Number(s.reps) || 0;
        return w > 0 || r > 0;
      });

      if (validSets.length > 0) {
        lastSession = {
          day_number: day.day_number,
          date_display: day.date_display,
          day_type: day.day_type,
          sets: validSets,
        };
        allRecordedSets.push(
          ...validSets.map((s) => ({ ...s, day_number: day.day_number }))
        );
      }
    }
  }

  if (!lastSession && allRecordedSets.length === 0) {
    return null;
  }

  // Find top set from the most recent session
  let topLastSet = null;
  if (lastSession && lastSession.sets.length > 0) {
    topLastSet = lastSession.sets.reduce((prev, curr) => {
      const prevW = Number(prev.weight_kg) || 0;
      const currW = Number(curr.weight_kg) || 0;
      const prevR = Number(prev.reps) || 0;
      const currR = Number(curr.reps) || 0;
      if (currW > prevW) return curr;
      if (currW === prevW && currR > prevR) return curr;
      return prev;
    }, lastSession.sets[0]);
  }

  // Find all-time personal best across the whole challenge
  let allTimeBest = null;
  if (allRecordedSets.length > 0) {
    allTimeBest = allRecordedSets.reduce((prev, curr) => {
      const prevW = Number(prev.weight_kg) || 0;
      const currW = Number(curr.weight_kg) || 0;
      const prevR = Number(prev.reps) || 0;
      const currR = Number(curr.reps) || 0;
      if (currW > prevW) return curr;
      if (currW === prevW && currR > prevR) return curr;
      return prev;
    }, allRecordedSets[0]);
  }

  return {
    lastSession,
    topLastSet,
    allTimeBest,
  };
}

/**
 * Double progression: add reps until every set reaches the top of the range, then add weight.
 * @param {Object|null} history - Result of getExerciseHistory
 * @param {string} target - e.g. "3×8–12 each leg"
 * @returns {string|null} What to aim for today
 */
export function getNextTarget(history, target) {
  if (!history) return null;
  const range = target.match(/×(\d+)(?:–(\d+))?/);
  if (!range) return null;
  const low = Number(range[1]);
  const high = Number(range[2] || range[1]);
  const unit = target.includes('sec') ? 'seconds' : 'reps';
  const weight = Number(history.topLastSet.weight_kg) || 0;
  const topSets = history.lastSession.sets.filter((s) => (Number(s.weight_kg) || 0) === weight);
  const lowestReps = Math.min(...topSets.map((s) => Number(s.reps) || 0));
  if (lowestReps === 0) return null;
  if (lowestReps >= high) {
    return weight > 0
      ? `You reached ${high} ${unit}. Try ${weight + 2.5} kg for ${low}+ ${unit}.`
      : `You reached ${high} ${unit}. Slow the movement down or make it harder.`;
  }
  const goal = Math.min(high, Math.max(low, lowestReps + 1));
  return weight > 0 ? `Stay at ${weight} kg and aim for ${goal} ${unit} in every set.` : `Aim for ${goal} ${unit} in every set.`;
}

/**
 * Get previous session stats for a specific set index (e.g. Set 1, Set 2).
 */
export function getPreviousSet(history, setIndex) {
  if (!history || !history.lastSession || !history.lastSession.sets) {
    return null;
  }
  const sets = history.lastSession.sets;
  if (sets[setIndex]) {
    return sets[setIndex];
  }
  // If user is doing more sets than last time, fallback to the top set
  return history.topLastSet || sets[sets.length - 1] || null;
}

/**
 * Compare current set against previous performance and all-time best to detect personal records or overload gains.
 */
export function checkSetProgress(currentWeight, currentReps, prevWeight, prevReps, allTimeBest = null) {
  const cW = Number(currentWeight) || 0;
  const cR = Number(currentReps) || 0;
  const pW = Number(prevWeight) || 0;
  const pR = Number(prevReps) || 0;

  if (cW <= 0 && cR <= 0) return null;

  // Check against all-time personal best first
  if (allTimeBest) {
    const atW = Number(allTimeBest.weight_kg) || 0;
    const atR = Number(allTimeBest.reps) || 0;
    if (atW > 0 && (cW > atW || (cW === atW && cR > atR))) {
      const diff = +(cW - atW).toFixed(1);
      return {
        isPR: true,
        isAllTimePR: true,
        label: diff > 0 ? `+${diff}kg ALL-TIME PR 🏆` : `+${cR - atR}r ALL-TIME PR 🏆`,
        type: 'all_time_pr',
      };
    }
  }

  if (pW <= 0 && pR <= 0) return null;

  const weightDiff = +(cW - pW).toFixed(1);
  const repsDiff = cR - pR;

  // Weight progression (e.g. +2.5 kg with matched or better reps)
  if (weightDiff > 0 && repsDiff >= 0) {
    return {
      isPR: true,
      isAllTimePR: false,
      label: `+${weightDiff} kg 🏆`,
      type: 'weight',
    };
  }

  // Weight progression with slightly fewer reps (still an overload if weight jumped)
  if (weightDiff >= 2.5 && repsDiff >= -2) {
    return {
      isPR: true,
      isAllTimePR: false,
      label: `+${weightDiff} kg 🔥`,
      type: 'weight',
    };
  }

  // Repetition progression at same weight
  if (weightDiff === 0 && repsDiff > 0) {
    return {
      isPR: true,
      isAllTimePR: false,
      label: `+${repsDiff} rep${repsDiff > 1 ? 's' : ''} ⚡`,
      type: 'reps',
    };
  }

  // Matched previous best
  if (weightDiff === 0 && repsDiff === 0 && cW > 0) {
    return {
      isPR: false,
      isAllTimePR: false,
      label: 'Matched ✓',
      type: 'matched',
    };
  }

  return null;
}

/**
 * Calculate total strength workout tonnage / volume in kg.
 * Computes both completed volume and total projected volume.
 * @param {Object} day - Day object with parsed_exercises
 * @returns {Object} { totalCompletedVolumeKg, totalProjectedVolumeKg }
 */
export function calculateWorkoutVolume(day) {
  if (!day || !day.parsed_exercises || !Array.isArray(day.parsed_exercises)) {
    return { totalCompletedVolumeKg: 0, totalProjectedVolumeKg: 0 };
  }

  let completedVol = 0;
  let projectedVol = 0;

  day.parsed_exercises.forEach((ex) => {
    if (ex.logged_sets && Array.isArray(ex.logged_sets)) {
      ex.logged_sets.forEach((s) => {
        const w = Number(s.weight_kg) || 0;
        const r = Number(s.reps) || 0;
        const setVol = w * r;
        projectedVol += setVol;
        if (s.completed) {
          completedVol += setVol;
        }
      });
    }
  });

  return {
    totalCompletedVolumeKg: Math.round(completedVol),
    totalProjectedVolumeKg: Math.round(projectedVol),
  };
}
