from datetime import datetime, timedelta
from typing import Dict, List, Optional
from routine_generator.exercise import Exercise


class RoutineTemplate:
    """
    Domain class matching A2/A3 UML Class Diagram (owned by RoutineGenerator).
    Maintains a composition relationship with its Exercise instances (FR-3).
    """

    def __init__(
        self,
        templateName: str,
        difficulty: str,
        duration_minutes: int = 60,
        exercises: Optional[List[Exercise]] = None,
    ):
        self._templateName = templateName
        self._difficulty = difficulty
        self._duration_minutes = duration_minutes
        self._exercises: List[Exercise] = list(exercises) if exercises else []

    @property
    def templateName(self) -> str:
        return self._templateName

    @property
    def difficulty(self) -> str:
        return self._difficulty

    @property
    def duration_minutes(self) -> int:
        return self._duration_minutes

    @property
    def exercises(self) -> List[Exercise]:
        return list(self._exercises)

    def get_muscle_groups(self) -> List[str]:
        seen = []
        for ex in self._exercises:
            if ex.targetedMuscleGroup not in seen:
                seen.append(ex.targetedMuscleGroup)
        return seen

    def generateWeeklyPlan(self, start_date: Optional[datetime] = None):
        """Generates a 3-session weekly workout plan from this template."""
        from schedule_service.workout_session import WorkoutSession

        base = start_date or datetime.now().replace(hour=17, minute=0, second=0, microsecond=0)
        return [
            WorkoutSession.create(
                base + timedelta(days=offset),
                template_name=self._templateName,
                duration_minutes=self._duration_minutes,
            )
            for offset in (0, 2, 4)
        ]


def get_default_templates() -> Dict[str, RoutineTemplate]:
    """Returns balanced workout templates targeting all 5 primary muscle groups (FR-3)."""
    templates = [
        RoutineTemplate(
            templateName="3-Day Full Body Split",
            difficulty="Intermediate",
            duration_minutes=60,
            exercises=[
                Exercise("Barbell Bench Press", "Chest", 3, 10),
                Exercise("Seated Cable Row", "Back", 3, 10),
                Exercise("Goblet Squat", "Legs", 3, 12),
                Exercise("Dumbbell Overhead Press", "Shoulders/Arms", 3, 10),
                Exercise("Plank Hold (sec)", "Core", 3, 45),
            ],
        ),
        RoutineTemplate(
            templateName="Balanced Strength Circuit",
            difficulty="Beginner",
            duration_minutes=45,
            exercises=[
                Exercise("Incline Push-Ups", "Chest", 3, 12),
                Exercise("Lat Pulldown", "Back", 3, 12),
                Exercise("Bodyweight Lunges", "Legs", 3, 12),
                Exercise("Dumbbell Bicep Curls", "Shoulders/Arms", 3, 12),
                Exercise("Dead Bug", "Core", 3, 14),
            ],
        ),
        RoutineTemplate(
            templateName="Express Student Workout",
            difficulty="Beginner",
            duration_minutes=30,
            exercises=[
                Exercise("Dumbbell Chest Press", "Chest", 2, 12),
                Exercise("Single-Arm Dumbbell Row", "Back", 2, 12),
                Exercise("Romanian Deadlift", "Legs", 2, 12),
                Exercise("Lateral Raises", "Shoulders/Arms", 2, 15),
                Exercise("Bicycle Crunches", "Core", 2, 20),
            ],
        ),
    ]
    return {t.templateName: t for t in templates}
