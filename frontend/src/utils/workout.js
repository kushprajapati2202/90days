// Progress and energy maths for one workout day (same rules as app/plan.py)

const SECTIONS = ['warmup_stretches', 'circuit', 'abs', 'cooldown_stretches'];

// Every tickable item with its energy cost in MET-minutes
function getItems(day) {
  const items = [];
  SECTIONS.forEach((key) => (day?.[key] || []).forEach((item) => items.push({ item, metMin: item.met_min || 0 })));
  (day?.parsed_exercises || []).forEach((lift) =>
    (lift.logged_sets || []).forEach((set) => items.push({ item: set, metMin: lift.met_min || 0 }))
  );
  return items;
}

export const toKcal = (metMin, weightKg) => Math.round((metMin * 3.5 * weightKg) / 200);

export function getCompletion(day) {
  const items = getItems(day);
  if (items.length === 0) return 0;
  const done = items.filter(({ item }) => item.completed).length;
  return done === items.length ? 100 : Math.min(99, Math.round((done / items.length) * 100));
}

export function getDayCalories(day, weightKg) {
  const sum = (items) => toKcal(items.reduce((acc, { metMin }) => acc + metMin, 0), weightKg);
  const items = getItems(day);
  return { total: sum(items), done: sum(items.filter(({ item }) => item.completed)) };
}

export function setAllItems(day, completed) {
  getItems(day).forEach(({ item }) => { item.completed = completed; });
}

// Start the session clock on the first tick and keep it running with every later one
export function stampActivity(day) {
  const now = new Date();
  if (!day.started_at) day.started_at = now.toISOString();
  day.ended_at = now.toISOString();
  const minutes = Math.max(1, Math.round((now - new Date(day.started_at)) / 60000));
  if (minutes <= 240) day.actual_duration_min = minutes;
}
