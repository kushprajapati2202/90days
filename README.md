# 90DAYS PRO

Tracker for a 90-day weight loss plan: 92.4 kg to 80 kg, 1 January to 31 March 2027, pure vegetarian, 6 gym days a week.

## Features

- **Today**: the day's workout, weigh-in against the day's target weight, and daily targets for water, steps, sleep and protein
- **Workout logger**: warm-up, strength sets, cardio circuit, abs and cool-down, with rest timers set to the phase, personal records and a suggestion for the next load
- **Workouts**: all 90 days with search and filters
- **Progress**: weight chart with the planned line, phase milestones and InBody scan comparison
- **Diet**: meals to tick off with calories and macros, swaps for each weekday, grocery checklist and food rules
- Installs as a phone app. Changes made offline are kept on the phone and saved when it is back online.

## The plan

Everything about the plan is in `data/plan.json`. The backend builds the 90 days from it (`app/plan.py`) and the frontend imports it.

**Changing `version` in that file resets the tracker.** On the next start the old days, weights and profile are copied to the `archive_*` collections and a fresh plan is loaded. Leave `version` alone if you only edit text that the frontend shows (diet, guides, InBody).

## Run it

```bash
pip install -r requirements.txt
cp .env.example .env    # then add your MongoDB connection string
python run.py           # http://localhost:8000
```

After changing the frontend, run `npm run build`. It writes to `static/`, which is what gets served. If the file names in `static/assets` change, update them in `frontend/public/sw.js` and build again.

## API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Database connection and versions (read only) |
| GET, PUT | `/api/profile` | Profile and stocked groceries |
| GET | `/api/days`, `/api/days/{day}` | Workout days |
| PUT | `/api/days/{day}` | Save sets, ticks, meals, habits and notes |
| GET | `/api/stats` | Completion, streaks, phases, weeks and weight progress |
| GET | `/api/weight-history` | Weigh-ins with the target for each day |
| POST | `/api/weight-log` | Log a weigh-in for a date |
| DELETE | `/api/weight-log/{day}` | Delete a weigh-in |
| GET | `/api/export` | Download everything as JSON |

## Release

`python3 scripts/bump_version.py patch|minor|major "what changed"` updates the version everywhere, including the changelog shown in the app.
