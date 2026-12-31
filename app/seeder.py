"""Loads the plan from data/plan.json into MongoDB.

When the plan version in data/plan.json changes, the old days, weights and profile
are copied to archive_* collections and replaced by a fresh plan.
"""
import logging
import threading
import time
from datetime import date, datetime, timedelta, timezone

from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

from app.database import get_db, init_indexes
from app.plan import PLAN, build_days, date_label, day_number_for

logger = logging.getLogger("workout_app")

VERSION = PLAN["version"]
CLAIM_ID = f"seed-{VERSION}"
CLAIM_TIMEOUT = timedelta(seconds=60)

_ready = False
_lock = threading.Lock()


def _is_current(db) -> bool:
    profile = db.profile.find_one({"_id": "user_profile"}, {"plan_version": 1})
    return bool(profile) and profile.get("plan_version") == VERSION


def _claim(db) -> bool:
    """Let only one server do the reset, even when several start at once."""
    now = datetime.now(timezone.utc)
    try:
        db.plan_meta.insert_one({"_id": CLAIM_ID, "claimed_at": now.isoformat()})
        return True
    except DuplicateKeyError:
        # Take over if the previous server stopped before it finished.
        stale = {"_id": CLAIM_ID, "claimed_at": {"$lt": (now - CLAIM_TIMEOUT).isoformat()}}
        return db.plan_meta.update_one(stale, {"$set": {"claimed_at": now.isoformat()}}).modified_count == 1


def _archive(db) -> None:
    archived_at = datetime.now(timezone.utc).isoformat()
    for name in ("profile", "workout_days", "weight_logs"):
        docs = [{**doc, "archived_at": archived_at} for doc in db[name].find({}, {"_id": 0})]
        if docs:
            db[f"archive_{name}"].insert_many(docs)


def reset_plan(db) -> None:
    _archive(db)
    db.workout_days.delete_many({})
    db.workout_days.insert_many(build_days())

    baseline = PLAN["baseline"]
    when = date.fromisoformat(baseline["date"])
    db.weight_logs.delete_many({})
    db.weight_logs.insert_one({
        "day_number": day_number_for(when),
        "date": baseline["date"],
        "date_display": date_label(when),
        "weight_kg": baseline["weight_kg"],
        "notes": baseline["notes"],
        "time_of_day": "morning",
        "recorded_at": f"{baseline['date']}T08:00:00+05:30",
    })
    init_indexes()
    # The version is written last, so an interrupted reset runs again.
    db.profile.replace_one(
        {"_id": "user_profile"},
        {
            **PLAN["profile"],
            "title": PLAN["title"],
            "start_date": PLAN["start_date"],
            "total_days": PLAN["total_days"],
            "grocery_stocked": [],
            "plan_version": VERSION,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
        upsert=True,
    )
    logger.info(f"Plan {VERSION} loaded")


def ensure_plan() -> None:
    """Runs before every data request; does nothing once the current plan is in place."""
    global _ready
    if _ready:
        return
    with _lock:
        if _ready:
            return
        db = get_db()
        if not _is_current(db):
            if _claim(db):
                reset_plan(db)
            else:
                deadline = time.monotonic() + 8
                while not _is_current(db):
                    if time.monotonic() > deadline:
                        raise HTTPException(503, "Your new plan is still loading. Please try again in a moment.")
                    time.sleep(0.5)
        _ready = True
