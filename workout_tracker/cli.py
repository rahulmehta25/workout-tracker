"""Command-line interface for workout tracker."""

import click
from datetime import date, time
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt, Confirm

from .models import Workout, Exercise, MUSCLE_GROUPS, DAYS
from .database import save_workout, get_workouts, get_workout_by_date
from .scheduler import (
    get_todays_workout, get_full_schedule, set_day_workout, load_schedule
)
from .reminders import (
    create_daily_reminder, setup_reminders_list, 
    show_reminder_instructions, check_remindctl
)

console = Console()


@click.group()
@click.version_option()
def main():
    """💪 Workout Tracker - Track workouts and get daily reminders."""
    pass


@main.command()
def today():
    """Show today's scheduled workout."""
    day_name, muscle_group = get_todays_workout()
    
    if muscle_group.name == "Rest":
        console.print(Panel(
            "[dim]Take it easy today![/dim]\n\n"
            "• Light stretching\n"
            "• Walking or mobility work\n"
            "• Foam rolling",
            title=f"🛋️  {day_name} - Rest Day",
            border_style="dim"
        ))
    else:
        muscles = ", ".join(muscle_group.muscles)
        exercises = "\n".join(f"• {e}" for e in muscle_group.suggested_exercises)
        
        console.print(Panel(
            f"[bold]Target muscles:[/bold] {muscles}\n\n"
            f"[bold]Suggested exercises:[/bold]\n{exercises}",
            title=f"💪 {day_name} - {muscle_group.name} Day",
            border_style="green"
        ))
    
    # Check if already logged today
    if get_workout_by_date(date.today()):
        console.print("\n[green]✓ You've already logged a workout today![/green]")
    else:
        console.print("\n[dim]Run 'workout log' when you're done to record it.[/dim]")


@main.command()
def schedule():
    """View your weekly workout schedule."""
    table = Table(title="📅 Weekly Workout Schedule")
    table.add_column("Day", style="cyan")
    table.add_column("Workout", style="green")
    table.add_column("Muscles", style="dim")
    
    for day_name, muscle_group in get_full_schedule():
        today_marker = " ← TODAY" if day_name == DAYS[date.today().weekday()] else ""
        table.add_row(
            f"{day_name}{today_marker}",
            muscle_group.name,
            ", ".join(muscle_group.muscles) if muscle_group.muscles else "-"
        )
    
    console.print(table)
    console.print("\n[dim]Tip: Use 'workout schedule set <day> <muscle_group>' to customize[/dim]")


@main.command()
@click.argument("day", type=click.Choice(["mon", "tue", "wed", "thu", "fri", "sat", "sun"]))
@click.argument("muscle_group", type=click.Choice(list(MUSCLE_GROUPS.keys())))
def set(day: str, muscle_group: str):
    """Set the workout for a specific day."""
    day_map = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
    weekday = day_map[day]
    
    set_day_workout(weekday, muscle_group)
    console.print(f"[green]✓ Set {DAYS[weekday]} to {MUSCLE_GROUPS[muscle_group].name}[/green]")


@main.command()
def log():
    """Log a workout interactively."""
    day_name, muscle_group = get_todays_workout()
    
    console.print(f"\n[bold]📝 Logging workout for {day_name}[/bold]")
    console.print(f"Scheduled: [cyan]{muscle_group.name}[/cyan]\n")
    
    # Confirm muscle group or let them change it
    use_scheduled = Confirm.ask(f"Use scheduled muscle group ({muscle_group.name})?", default=True)
    
    if use_scheduled:
        selected_group = muscle_group.name.lower()
    else:
        selected_group = Prompt.ask(
            "Which muscle group?",
            choices=list(MUSCLE_GROUPS.keys())
        )
        muscle_group = MUSCLE_GROUPS[selected_group]
    
    # Log exercises
    exercises = []
    console.print(f"\n[dim]Suggested: {', '.join(muscle_group.suggested_exercises[:4])}[/dim]\n")
    
    while True:
        exercise_name = Prompt.ask("Exercise name (or 'done' to finish)")
        if exercise_name.lower() == 'done':
            break
        
        sets = IntPrompt.ask("Sets", default=3)
        reps = IntPrompt.ask("Reps", default=10)
        weight = Prompt.ask("Weight (lbs, or enter to skip)", default="")
        
        exercise = Exercise(
            name=exercise_name,
            sets=sets,
            reps=reps,
            weight=float(weight) if weight else None
        )
        exercises.append(exercise)
        console.print(f"[green]✓ Added {exercise_name}[/green]\n")
    
    if not exercises:
        console.print("[yellow]No exercises logged. Workout not saved.[/yellow]")
        return
    
    # Duration and notes
    duration = Prompt.ask("Workout duration (minutes, or enter to skip)", default="")
    notes = Prompt.ask("Any notes? (or enter to skip)", default="")
    
    # Save workout
    workout = Workout(
        date=date.today(),
        muscle_group=selected_group,
        exercises=exercises,
        duration_minutes=int(duration) if duration else None,
        notes=notes if notes else None
    )
    
    workout_id = save_workout(workout)
    
    console.print(Panel(
        f"[bold green]Workout logged![/bold green]\n\n"
        f"Date: {workout.date}\n"
        f"Type: {muscle_group.name}\n"
        f"Exercises: {len(exercises)}\n"
        f"ID: #{workout_id}",
        title="💪 Success",
        border_style="green"
    ))


@main.command()
@click.option("--limit", "-n", default=10, help="Number of workouts to show")
@click.option("--muscle", "-m", help="Filter by muscle group")
def history(limit: int, muscle: str):
    """View workout history."""
    workouts = get_workouts(limit=limit, muscle_group=muscle)
    
    if not workouts:
        console.print("[dim]No workouts logged yet. Use 'workout log' to get started![/dim]")
        return
    
    table = Table(title="📊 Workout History")
    table.add_column("Date", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("Exercises", style="white")
    table.add_column("Duration", style="dim")
    
    for w in workouts:
        exercise_summary = ", ".join(e.name for e in w.exercises[:3])
        if len(w.exercises) > 3:
            exercise_summary += f" +{len(w.exercises) - 3} more"
        
        duration = f"{w.duration_minutes} min" if w.duration_minutes else "-"
        
        table.add_row(
            w.date.strftime("%a %b %d"),
            w.muscle_group.title(),
            exercise_summary,
            duration
        )
    
    console.print(table)


@main.group()
def reminders():
    """Manage workout reminders."""
    pass


@reminders.command()
def setup():
    """Show reminder setup instructions."""
    show_reminder_instructions()


@reminders.command()
@click.option("--time", "-t", default="08:00", help="Reminder time (HH:MM)")
def create(time: str):
    """Create a reminder for today's workout."""
    if not check_remindctl():
        console.print("[red]✗ remindctl not found[/red]")
        console.print("Install with: brew install keith/formulae/reminders-cli")
        return
    
    setup_reminders_list()
    
    hour, minute = map(int, time.split(":"))
    reminder_time = __import__("datetime").time(hour, minute)
    
    if create_daily_reminder(reminder_time):
        day_name, muscle_group = get_todays_workout()
        console.print(f"[green]✓ Created reminder for {muscle_group.name} day![/green]")
    else:
        console.print("[red]✗ Failed to create reminder[/red]")


if __name__ == "__main__":
    main()
