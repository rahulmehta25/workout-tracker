# 💪 Workout Tracker

A CLI tool to track your workouts and get daily reminders for which muscle group to hit.

## Features

- 📋 Log workouts (exercises, sets, reps, weight)
- 📅 Weekly muscle group schedule (customizable)
- 🔔 Apple Reminders integration for daily workout notifications
- 📊 View workout history and progress

## Installation

```bash
cd workout-tracker
pip install -e .
```

## Usage

```bash
# See today's scheduled workout
workout today

# Log a workout
workout log

# View your schedule
workout schedule

# Set up daily reminders
workout reminders setup

# View history
workout history
```

## Configuration

Edit `~/.workout-tracker/config.json` to customize your schedule.

Default schedule (Push/Pull/Legs):
- Monday: Push (Chest, Shoulders, Triceps)
- Tuesday: Pull (Back, Biceps)
- Wednesday: Legs
- Thursday: Push
- Friday: Pull
- Saturday: Legs
- Sunday: Rest

## Built for Rahul 🚀
