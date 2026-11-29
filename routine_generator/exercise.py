class Exercise:
    """Domain class matching A2/A3 UML Class Diagram (owned by RoutineGenerator)."""

    def __init__(self, name: str, targetedMuscleGroup: str, sets: int, reps: int):
        self._name = name
        self._targetedMuscleGroup = targetedMuscleGroup
        self._sets = sets
        self._reps = reps

    @property
    def name(self) -> str:
        return self._name

    @property
    def targetedMuscleGroup(self) -> str:
        return self._targetedMuscleGroup

    @property
    def sets(self) -> int:
        return self._sets

    @property
    def reps(self) -> int:
        return self._reps
