"""Workout schedule management."""

import json
from pathlib import Path
from datetime import date
from typing import Dict, Optional

from .models import DEFAULT_SCHEDULE, MUSCLE_GROUPS, DAYS, MuscleGroup


def get_config_path() -> Path:
    """Get the config file path."""
    config_dir = Path.home() / ".workout-tracker"
    config_dir.mkdir(exist_ok=True)
    return config_dir / "config.json"


def load_schedule() -> Dict[int, str]:
    """Load the workout schedule from config."""
    config_path = get_config_path()
    
    if config_path.exists():
        with open(config_path) as f:
            config = json.load(f)
            return {int(k): v for k, v in config.get("schedule", {}).items()}
    
    return DEFAULT_SCHEDULE.copy()


def save_schedule(schedule: Dict[int, str]):
    """Save the workout schedule to config."""
    config_path = get_config_path()
    
    config = {}
    if config_path.exists():
        with open(config_path) as f:
            config = json.load(f)
    
    config["schedule"] = {str(k): v for k, v in schedule.items()}
    
    with open(config_path, "w") as f:
        json.dump(config, f, indent=2)


def get_todays_workout() -> tuple[str, MuscleGroup]:
    """Get today's scheduled muscle group."""
    schedule = load_schedule()
    weekday = date.today().weekday()
    muscle_key = schedule.get(weekday, "rest")
    return DAYS[weekday], MUSCLE_GROUPS.get(muscle_key, MUSCLE_GROUPS["rest"])


def get_workout_for_day(weekday: int) -> tuple[str, MuscleGroup]:
    """Get the scheduled muscle group for a specific day."""
    schedule = load_schedule()
    muscle_key = schedule.get(weekday, "rest")
    return DAYS[weekday], MUSCLE_GROUPS.get(muscle_key, MUSCLE_GROUPS["rest"])


def get_full_schedule() -> list[tuple[str, MuscleGroup]]:
    """Get the full weekly schedule."""
    return [get_workout_for_day(i) for i in range(7)]


def set_day_workout(weekday: int, muscle_group: str):
    """Set the workout for a specific day."""
    if muscle_group not in MUSCLE_GROUPS:
        raise ValueError(f"Unknown muscle group: {muscle_group}. Options: {list(MUSCLE_GROUPS.keys())}")
    
    schedule = load_schedule()
    schedule[weekday] = muscle_group
    save_schedule(schedule)
