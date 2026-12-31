// The whole plan (workouts, diet, targets, InBody scans) lives in data/plan.json,
// which the backend reads too.
import plan from '../../../data/plan.json';

export default plan;

export const getPhase = (day) => plan.phases.find((p) => p.key === day?.phase_key) || plan.phases[0];

export const getGuide = (name) => plan.guides[name];

export const formatRange = ([low, high]) => `${low.toLocaleString('en-IN')}–${high.toLocaleString('en-IN')}`;

// Calories and macros of the meals ticked on a day
export function getMealTotals(day) {
  const totals = { kcal: 0, protein: 0, carbs: 0, fat: 0 };
  plan.diet.meals.forEach((meal) => {
    if (!day?.meals?.[meal.key]?.done) return;
    Object.keys(totals).forEach((key) => { totals[key] += meal[key]; });
  });
  return totals;
}
