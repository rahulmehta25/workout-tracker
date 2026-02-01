"""Data models for workout tracking."""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List, Optional


@dataclass
class Exercise:
    """A single exercise with sets."""
    name: str
    sets: int
    reps: int
    weight: Optional[float] = None  # in lbs
    notes: Optional[str] = None


@dataclass
class Workout:
    """A complete workout session."""
    id: Optional[int] = None
    date: date = field(default_factory=date.today)
    muscle_group: str = ""
    exercises: List[Exercise] = field(default_factory=list)
    duration_minutes: Optional[int] = None
    notes: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class MuscleGroup:
    """A muscle group with suggested exercises."""
    name: str
    muscles: List[str]
    suggested_exercises: List[str]


# Default muscle groups
MUSCLE_GROUPS = {
    "push": MuscleGroup(
        name="Push",
        muscles=["Chest", "Shoulders", "Triceps"],
        suggested_exercises=[
            "Bench Press", "Overhead Press", "Incline Dumbbell Press",
            "Lateral Raises", "Tricep Pushdowns", "Dips"
        ]
    ),
    "pull": MuscleGroup(
        name="Pull", 
        muscles=["Back", "Biceps", "Rear Delts"],
        suggested_exercises=[
            "Deadlift", "Pull-ups", "Barbell Rows", "Lat Pulldowns",
            "Face Pulls", "Bicep Curls", "Hammer Curls"
        ]
    ),
    "legs": MuscleGroup(
        name="Legs",
        muscles=["Quads", "Hamstrings", "Glutes", "Calves"],
        suggested_exercises=[
            "Squats", "Romanian Deadlifts", "Leg Press", "Lunges",
            "Leg Curls", "Leg Extensions", "Calf Raises"
        ]
    ),
    "rest": MuscleGroup(
        name="Rest",
        muscles=[],
        suggested_exercises=["Active recovery", "Stretching", "Light cardio"]
    )
}


# Default weekly schedule (PPL)
DEFAULT_SCHEDULE = {
    0: "push",   # Monday
    1: "pull",   # Tuesday
    2: "legs",   # Wednesday
    3: "push",   # Thursday
    4: "pull",   # Friday
    5: "legs",   # Saturday
    6: "rest",   # Sunday
}

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
