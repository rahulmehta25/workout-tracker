"""SQLite database for workout storage."""

import sqlite3
import json
from pathlib import Path
from datetime import date, datetime
from typing import List, Optional

from .models import Workout, Exercise


def get_db_path() -> Path:
    """Get the database path, creating directory if needed."""
    db_dir = Path.home() / ".workout-tracker"
    db_dir.mkdir(exist_ok=True)
    return db_dir / "workouts.db"


def get_connection() -> sqlite3.Connection:
    """Get a database connection."""
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the database schema."""
    conn = get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS workouts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            muscle_group TEXT NOT NULL,
            exercises TEXT NOT NULL,  -- JSON array
            duration_minutes INTEGER,
            notes TEXT,
            created_at TEXT NOT NULL
        );
        
        CREATE INDEX IF NOT EXISTS idx_workouts_date ON workouts(date);
    """)
    conn.commit()
    conn.close()


def save_workout(workout: Workout) -> int:
    """Save a workout to the database."""
    init_db()
    conn = get_connection()
    
    exercises_json = json.dumps([
        {
            "name": e.name,
            "sets": e.sets,
            "reps": e.reps,
            "weight": e.weight,
            "notes": e.notes
        }
        for e in workout.exercises
    ])
    
    cursor = conn.execute("""
        INSERT INTO workouts (date, muscle_group, exercises, duration_minutes, notes, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        workout.date.isoformat(),
        workout.muscle_group,
        exercises_json,
        workout.duration_minutes,
        workout.notes,
        workout.created_at.isoformat()
    ))
    
    workout_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return workout_id


def get_workouts(limit: int = 10, muscle_group: Optional[str] = None) -> List[Workout]:
    """Get recent workouts."""
    init_db()
    conn = get_connection()
    
    query = "SELECT * FROM workouts"
    params = []
    
    if muscle_group:
        query += " WHERE muscle_group = ?"
        params.append(muscle_group)
    
    query += " ORDER BY date DESC, created_at DESC LIMIT ?"
    params.append(limit)
    
    rows = conn.execute(query, params).fetchall()
    conn.close()
    
    workouts = []
    for row in rows:
        exercises_data = json.loads(row["exercises"])
        exercises = [
            Exercise(
                name=e["name"],
                sets=e["sets"],
                reps=e["reps"],
                weight=e.get("weight"),
                notes=e.get("notes")
            )
            for e in exercises_data
        ]
        
        workouts.append(Workout(
            id=row["id"],
            date=date.fromisoformat(row["date"]),
            muscle_group=row["muscle_group"],
            exercises=exercises,
            duration_minutes=row["duration_minutes"],
            notes=row["notes"],
            created_at=datetime.fromisoformat(row["created_at"])
        ))
    
    return workouts


def get_workout_by_date(target_date: date) -> Optional[Workout]:
    """Get workout for a specific date."""
    init_db()
    conn = get_connection()
    
    row = conn.execute(
        "SELECT * FROM workouts WHERE date = ? ORDER BY created_at DESC LIMIT 1",
        (target_date.isoformat(),)
    ).fetchone()
    
    conn.close()
    
    if not row:
        return None
    
    exercises_data = json.loads(row["exercises"])
    exercises = [
        Exercise(
            name=e["name"],
            sets=e["sets"],
            reps=e["reps"],
            weight=e.get("weight"),
            notes=e.get("notes")
        )
        for e in exercises_data
    ]
    
    return Workout(
        id=row["id"],
        date=date.fromisoformat(row["date"]),
        muscle_group=row["muscle_group"],
        exercises=exercises,
        duration_minutes=row["duration_minutes"],
        notes=row["notes"],
        created_at=datetime.fromisoformat(row["created_at"])
    )
