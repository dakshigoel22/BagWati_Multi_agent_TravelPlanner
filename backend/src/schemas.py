"""Pydantic data models: perception output (TravelPlan) and multi-agent state (AppState)."""
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


# ---- Perception output -------------------------------------------------------
class Activities(BaseModel):
    name_of_activity: str = Field(description="Tourist location or activity name")
    time_of_day: str = Field(description="Recommended time of day")
    description: str = Field(description="Details about the activity")
    location: str = Field(description="Location, with distance estimate from the stay")
    estimated_cost_usd: float = Field(description="Entry fee or estimated spend")
    type_of_activity: Optional[str] = Field(default=None, description="Activity type, for dressing/packing")
    unclear_fields: Optional[str] = Field(default=None, description="Low-confidence extractions")


class DayPlan(BaseModel):
    day_number: int
    activities: List[Activities] = Field(default_factory=list)
    weather: str = Field(description="Weather forecast for the day")
    day_budget: float = Field(description="Total budget for the day")


class PackingItem(BaseModel):
    item_name: str
    Category: Optional[str] = None
    is_essential: bool = True


class TravelPlan(BaseModel):
    destination: str = Field(description="Country and city of travel")
    duration_days: int = Field(gt=0, description="Trip length in days")
    budget: str = Field(description="Backpacker, Midrange, Luxury", examples=["Mid-range"])
    itinerary: List[DayPlan] = Field(default_factory=list)
    local_tips: Optional[str] = Field(default=None, description="Cultural norms, safety, transit tips")
    unclear_fields: List[str] = Field(default_factory=list, description="Low-confidence extractions")


class UserPreferences(BaseModel):
    trip_objective: str = "Leisure/Relaxation"
    mode_of_transport: str
    food_habits: str
    type_of_stay: str
    unclear_fields: List[str] = Field(default_factory=list)


# ---- Multi-agent state -------------------------------------------------------
class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class Task(BaseModel):
    id: int = Field(description="Unique task number within the plan")
    description: str = Field(description="What this task should accomplish")
    assigned_to: str = Field(description="Exactly 'destination' or 'logistics'")
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[str] = None


class Plan(BaseModel):
    tasks: List[Task] = Field(description="Ordered tasks that together satisfy the goal")


class AppState(BaseModel):
    goal: str
    plan: Optional[Plan] = None
    completed_tasks: List[Task] = Field(default_factory=list)
    final_output: Optional[str] = None
    user_id: Optional[str] = None
    current_task_id: Optional[int] = None


class Evaluation(BaseModel):
    """Reflexion evaluator verdict."""
    score: float = Field(description="Quality score from 0.0 to 1.0")
    passed: bool = Field(description="True if score >= 0.7")
    critique: str = Field(description="What was missing or wrong")


class JudgeResult(BaseModel):
    """Offline LLM-as-judge verdict."""
    reasoning: str
    goal_fulfillment: int = Field(ge=1, le=5)
    factual_grounding: int = Field(ge=1, le=5)
    ambiguity_handling: int = Field(ge=1, le=5)
    overall_score: int = Field(ge=1, le=5)
