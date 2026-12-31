"""Builds the 90 workout days from data/plan.json, the single source for the whole plan."""
import json
import re
from datetime import date, timedelta
from pathlib import Path

PLAN = json.loads((Path(__file__).resolve().parent.parent / "data" / "plan.json").read_text(encoding="utf-8"))
START_DATE = date.fromisoformat(PLAN["start_date"])
TOTAL_DAYS = PLAN["total_days"]
START_WEIGHT = PLAN["profile"]["start_weight_kg"]
TARGET_WEIGHT = PLAN["profile"]["target_weight_kg"]

# Energy cost of each item in MET-minutes; kcal = MET-minutes * 3.5 * body weight / 200.
STRENGTH_SET = 3.5 * 3      # one set including its rest
CIRCUIT_SET = 7 * 1.25
ABS_SET = 3.8 * 1
MOBILITY_ITEM = 2.8 * 2
REST_DAY_WALK = 3.5 * 80    # about 9,000 steps


def day_number_for(when: date) -> int:
    """Day 1 is the plan start. Dates before it give 0 or a negative number."""
    return (when - START_DATE).days + 1


def date_label(when: date) -> str:
    return when.strftime("%d %b")


def target_weight(day_number: int) -> float:
    progress = (day_number - 1) / (TOTAL_DAYS - 1)
    return round(START_WEIGHT - progress * (START_WEIGHT - TARGET_WEIGHT), 1)


def _sets(prescription: str) -> int:
    match = re.match(r"(?:\d+–)?(\d+)×", prescription)
    return int(match[1]) if match else 1


def _lift(name: str, target: str, note: str) -> dict:
    return {
        "name": name,
        "target": target,
        "note": note,
        "met_min": STRENGTH_SET,
        "logged_sets": [
            {"set_num": i + 1, "weight_kg": "", "reps": "", "completed": False} for i in range(_sets(target))
        ],
    }


def _drills(names: list, weekday: str, phase_index: int, met_per_set: float) -> list:
    doses = {**PLAN["doses"], **PLAN["dose_overrides"].get(weekday, {})}
    items = []
    for name in names:
        dose = doses[name][phase_index]
        met_min = REST_DAY_WALK if name == "Outdoor walk" else met_per_set * _sets(dose)
        items.append({"name": name, "prescription": dose, "met_min": round(met_min, 1), "completed": False})
    return items


def _mobility(items: list) -> list:
    return [
        {"name": name, "reps_or_time": dose, "focus": focus, "met_min": MOBILITY_ITEM, "completed": False}
        for name, dose, focus in items
    ]


def build_day(number: int) -> dict:
    when = START_DATE + timedelta(days=number - 1)
    weekday = when.strftime("%A")
    phase_index = next(i for i, p in enumerate(PLAN["phases"]) if p["days"][0] <= number <= p["days"][1])
    template = PLAN["weekdays"][weekday]
    strength = PLAN["strength"][weekday][phase_index]
    # Days 1 and 2 borrow the lighter circuits of another weekday.
    circuit_day = PLAN["easy_start"].get(str(number), weekday)
    drills = PLAN["weekdays"][circuit_day]
    mobility = PLAN["mobility"][template["mobility"]]
    return {
        "day_number": number,
        "date": when.isoformat(),
        "date_display": date_label(when),
        "weekday": weekday,
        "week_number": (number - 1) // 7 + 1,
        "phase": PLAN["phases"][phase_index]["name"],
        "phase_key": PLAN["phases"][phase_index]["key"],
        "day_type": template["focus"],
        "short": template["short"],
        "is_rest_day": not strength["lifts"],
        "target_weight_kg": target_weight(number),
        "strength_workout": strength["summary"],
        "warmup_stretches": _mobility(mobility["warmup"]),
        "parsed_exercises": [_lift(*lift) for lift in strength["lifts"]],
        "circuit": _drills(drills["circuit"], circuit_day, phase_index, CIRCUIT_SET),
        "abs": _drills(drills["abs"], circuit_day, phase_index, ABS_SET),
        "cooldown_stretches": _mobility(mobility["cooldown"]),
        "meals": {},
        "water_l": None,
        "sleep_hours": None,
        "completed": False,
        "completed_at": None,
        "started_at": None,
        "ended_at": None,
        "actual_weight_kg": None,
        "actual_steps": None,
        "actual_duration_min": None,
        "rpe_rating": None,
        "user_notes": "",
    }


def build_days() -> list:
    return [build_day(n) for n in range(1, TOTAL_DAYS + 1)]


def _progress_items(day: dict):
    """Every tickable item of a day as (item, MET-minutes)."""
    for section in ("warmup_stretches", "circuit", "abs", "cooldown_stretches"):
        for item in day.get(section) or []:
            yield item, item.get("met_min", 0)
    for lift in day.get("parsed_exercises") or []:
        for logged_set in lift.get("logged_sets") or []:
            yield logged_set, lift.get("met_min", 0)


def completion_percentage(day: dict) -> int:
    done = [bool(item.get("completed")) for item, _ in _progress_items(day)]
    if not done:
        return 0
    return 100 if all(done) else min(99, round(100 * sum(done) / len(done)))


def calories_burned(day: dict, weight_kg: float) -> int:
    met_min = sum(m for item, m in _progress_items(day) if item.get("completed"))
    return round(met_min * 3.5 * weight_kg / 200)
