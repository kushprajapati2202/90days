import logging
from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse

from app.database import check_connection, get_db
from app.models import DayUpdateModel, ProfileUpdateModel, WeightLogCreateModel
from app.plan import (
    PLAN, START_WEIGHT, TARGET_WEIGHT, TOTAL_DAYS,
    calories_burned, completion_percentage, date_label, day_number_for, target_weight,
)
from app.seeder import ensure_plan
from app.version import APP_VERSION

logger = logging.getLogger("workout_app")
router = APIRouter()
data_router = APIRouter(dependencies=[Depends(ensure_plan)])

IST = timezone(timedelta(hours=5, minutes=30))


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def find_day(db, day_number: int) -> dict:
    day = db.workout_days.find_one({"day_number": day_number}, {"_id": 0})
    if not day:
        raise HTTPException(status_code=404, detail=f"Day {day_number} not found")
    return day


def with_progress(day: dict) -> dict:
    day["completion_percentage"] = completion_percentage(day)
    return day


def save_weight(db, when: date, weight_kg: float, notes: str = "") -> dict:
    log = {
        "day_number": day_number_for(when),
        "date": when.isoformat(),
        "date_display": date_label(when),
        "weight_kg": weight_kg,
        "notes": notes,
        "time_of_day": "morning" if 4 <= datetime.now(IST).hour < 12 else "evening",
        "recorded_at": now_iso(),
    }
    db.weight_logs.update_one({"day_number": log["day_number"]}, {"$set": log}, upsert=True)
    return log


@router.get("/health")
def get_health():
    """Database connection and app version. Never changes any data."""
    return {**check_connection(), "version": APP_VERSION, "plan_version": PLAN["version"], "server_time": now_iso()}


@data_router.get("/profile")
def get_profile():
    return get_db().profile.find_one({"_id": "user_profile"}, {"_id": 0})


@data_router.put("/profile")
def update_profile(data: ProfileUpdateModel):
    fields = {**data.model_dump(exclude_unset=True), "updated_at": now_iso()}
    db = get_db()
    db.profile.update_one({"_id": "user_profile"}, {"$set": fields})
    return db.profile.find_one({"_id": "user_profile"}, {"_id": 0})


@data_router.get("/days")
def get_days():
    days = [with_progress(d) for d in get_db().workout_days.find({}, {"_id": 0}).sort("day_number", 1)]
    return {"total": len(days), "days": days}


@data_router.get("/days/{day_number}")
def get_day(day_number: int):
    return with_progress(find_day(get_db(), day_number))


@data_router.put("/days/{day_number}")
def update_day(day_number: int, data: DayUpdateModel):
    """Save the fields that were sent. A day counts as completed when every item is ticked."""
    db = get_db()
    day = find_day(db, day_number)
    fields = data.model_dump(exclude_unset=True)
    new_weight = fields.get("actual_weight_kg")
    if "actual_weight_kg" in fields and new_weight != day.get("actual_weight_kg"):
        if new_weight is None:
            db.weight_logs.delete_one({"day_number": day_number})
        else:
            save_weight(db, date.fromisoformat(day["date"]), new_weight)

    day.update(fields)
    fields["completed"] = completion_percentage(day) == 100
    fields["completed_at"] = (day.get("completed_at") or now_iso()) if fields["completed"] else None
    day.update(fields)
    db.workout_days.update_one({"day_number": day_number}, {"$set": fields})
    return {"status": "success", "day": with_progress(day)}


def progress_summary(days: list) -> dict:
    done = sum(1 for d in days if d.get("completed"))
    return {"total": len(days), "completed": done, "pct": round(done / len(days) * 100, 1) if days else 0.0}


@data_router.get("/stats")
def get_stats():
    db = get_db()
    days = list(db.workout_days.find({}, {"_id": 0}).sort("day_number", 1))
    latest = db.weight_logs.find_one(sort=[("day_number", -1)])
    current_weight = float(latest["weight_kg"]) if latest else START_WEIGHT

    longest = run = current_streak = 0
    for day in days:
        run = run + 1 if day.get("completed") else 0
        longest = max(longest, run)
        if run:
            current_streak = run

    overall = progress_summary(days)
    lost = round(START_WEIGHT - current_weight, 2)
    goal = round(START_WEIGHT - TARGET_WEIGHT, 2)
    return {
        "total_days": TOTAL_DAYS,
        "completed_days": overall["completed"],
        "remaining_days": TOTAL_DAYS - overall["completed"],
        "completion_percentage": overall["pct"],
        "total_calories_burned": sum(calories_burned(d, d.get("actual_weight_kg") or current_weight) for d in days),
        "current_streak": current_streak,
        "max_streak": longest,
        "phases": {
            p["key"]: {"name": p["name"], **progress_summary([d for d in days if d["phase_key"] == p["key"]])}
            for p in PLAN["phases"]
        },
        "weeks": {
            str(w): {"week_number": w, **progress_summary([d for d in days if d["week_number"] == w])}
            for w in sorted({d["week_number"] for d in days})
        },
        "weight_stats": {
            "start_weight_kg": START_WEIGHT,
            "target_weight_kg": TARGET_WEIGHT,
            "current_weight_kg": current_weight,
            "total_loss_kg": lost,
            "remaining_loss_kg": round(max(0.0, current_weight - TARGET_WEIGHT), 2),
            "goal_loss_kg": goal,
            "progress_percentage": min(100.0, max(0.0, round(lost / goal * 100, 1))),
        },
    }


@data_router.get("/weight-history")
def get_weight_history():
    logs = list(get_db().weight_logs.find({}, {"_id": 0}).sort("day_number", 1))
    for log in logs:
        log["target_weight_kg"] = target_weight(min(TOTAL_DAYS, max(1, log["day_number"])))
    return {"start_weight": START_WEIGHT, "target_weight": TARGET_WEIGHT, "logs": logs}


@data_router.post("/weight-log")
def create_weight_log(data: WeightLogCreateModel):
    """Log a weigh-in for a date (today in India by default), inside or outside the plan."""
    db = get_db()
    log = save_weight(db, data.date or datetime.now(IST).date(), data.weight_kg, data.notes)
    db.workout_days.update_one({"day_number": log["day_number"]}, {"$set": {"actual_weight_kg": data.weight_kg}})
    return {"status": "success", "log": log}


@data_router.delete("/weight-log/{day_number}")
def delete_weight_log(day_number: int):
    db = get_db()
    db.weight_logs.delete_one({"day_number": day_number})
    db.workout_days.update_one({"day_number": day_number}, {"$set": {"actual_weight_kg": None}})
    return {"status": "success"}


@data_router.get("/export")
def export_data():
    """Download the plan, progress and weight logs as JSON."""
    db = get_db()
    return JSONResponse(
        content={
            "exported_at": now_iso(),
            "profile": db.profile.find_one({"_id": "user_profile"}, {"_id": 0}),
            "workout_days": list(db.workout_days.find({}, {"_id": 0}).sort("day_number", 1)),
            "weight_logs": list(db.weight_logs.find({}, {"_id": 0}).sort("day_number", 1)),
        },
        headers={"Content-Disposition": "attachment; filename=90days_backup.json"},
    )


router.include_router(data_router)
