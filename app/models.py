from datetime import date as Date
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class DayUpdateModel(BaseModel):
    completed: Optional[bool] = None
    completed_at: Optional[str] = None
    started_at: Optional[str] = None
    ended_at: Optional[str] = None
    actual_weight_kg: Optional[float] = Field(None, ge=30, le=300)
    actual_steps: Optional[int] = Field(None, ge=0, le=200000)
    actual_duration_min: Optional[int] = Field(None, ge=0, le=1440)
    rpe_rating: Optional[float] = Field(None, ge=1, le=10)
    water_l: Optional[float] = Field(None, ge=0, le=20)
    sleep_hours: Optional[float] = Field(None, ge=0, le=24)
    user_notes: Optional[str] = None
    meals: Optional[Dict[str, dict]] = None
    parsed_exercises: Optional[List[dict]] = None
    warmup_stretches: Optional[List[dict]] = None
    circuit: Optional[List[dict]] = None
    abs: Optional[List[dict]] = None
    cooldown_stretches: Optional[List[dict]] = None


class ProfileUpdateModel(BaseModel):
    user_name: Optional[str] = None
    age: Optional[int] = None
    height_cm: Optional[float] = None
    grocery_stocked: Optional[List[str]] = None


class WeightLogCreateModel(BaseModel):
    weight_kg: float = Field(ge=30, le=300)
    date: Optional[Date] = None
    notes: str = ""
