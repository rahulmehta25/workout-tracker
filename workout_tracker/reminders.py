"""Apple Reminders integration for workout notifications."""

import subprocess
import json
from datetime import datetime, time
from typing import Optional

from .scheduler import get_todays_workout, get_full_schedule


def check_remindctl() -> bool:
    """Check if remindctl CLI is available."""
    try:
        result = subprocess.run(
            ["remindctl", "--version"],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except FileNotFoundError:
        return False


def create_workout_reminder(
    title: str,
    notes: str = "",
    due_time: Optional[time] = None,
    list_name: str = "Workouts"
) -> bool:
    """Create a workout reminder using remindctl."""
    
    if not check_remindctl():
        print("⚠️  remindctl not found. Install it for Apple Reminders integration.")
        print("   See: https://github.com/keith/reminders-cli")
        return False
    
    cmd = ["remindctl", "add", list_name, title]
    
    if notes:
        cmd.extend(["--notes", notes])
    
    if due_time:
        # Format: today at HH:MM
        today = datetime.now().strftime("%Y-%m-%d")
        due_str = f"{today} {due_time.strftime('%H:%M')}"
        cmd.extend(["--due", due_str])
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode == 0
    except Exception as e:
        print(f"Error creating reminder: {e}")
        return False


def create_daily_reminder(reminder_time: time = time(8, 0)) -> bool:
    """Create a reminder for today's workout."""
    day_name, muscle_group = get_todays_workout()
    
    if muscle_group.name == "Rest":
        title = "🛋️ Rest Day - Active Recovery"
        notes = "Light stretching, walking, or mobility work"
    else:
        title = f"💪 {muscle_group.name} Day"
        muscles = ", ".join(muscle_group.muscles)
        exercises = "\n• ".join(muscle_group.suggested_exercises[:4])
        notes = f"Muscles: {muscles}\n\nSuggested exercises:\n• {exercises}"
    
    return create_workout_reminder(title, notes, reminder_time)


def setup_reminders_list() -> bool:
    """Ensure the Workouts list exists in Apple Reminders."""
    if not check_remindctl():
        return False
    
    # Try to create the list (will fail silently if exists)
    try:
        subprocess.run(
            ["remindctl", "new-list", "Workouts"],
            capture_output=True,
            text=True
        )
    except:
        pass
    
    return True


def show_reminder_instructions():
    """Show instructions for setting up reminders."""
    print("""
🔔 Setting up Daily Workout Reminders
=====================================

Option 1: Use this CLI (requires remindctl)
-------------------------------------------
Install remindctl:
  brew install keith/formulae/reminders-cli

Then run:
  workout reminders create    # Create today's reminder
  
To automate daily reminders, add a cron job:
  crontab -e
  
  # Add this line (reminder at 8 AM):
  0 8 * * * cd ~ && workout reminders create

Option 2: Manual Apple Reminders
--------------------------------
Create a recurring daily reminder in Apple Reminders,
then check `workout today` each morning to see what to do!

Option 3: Use Shortcuts app
---------------------------
Create a Shortcut that runs `workout today` and 
shows the output as a notification.
""")
