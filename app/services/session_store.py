"""
In-memory store to hold input and results between API calls.
In production this would be a database or cache (Redis etc).
"""

from app.models.cargo import Cargo, Tank
from app.models.allocation import AllocationResult


class SessionStore:
    def __init__(self):
        self._cargos: list[Cargo] | None = None
        self._tanks: list[Tank] | None = None
        self._result: AllocationResult | None = None

    def set_input(self, cargos: list[Cargo], tanks: list[Tank]):
        self._cargos = cargos
        self._tanks = tanks
        self._result = None  # reset result on new input

    def get_input(self) -> tuple[list[Cargo], list[Tank]] | None:
        if self._cargos is None or self._tanks is None:
            return None
        return self._cargos, self._tanks

    def set_result(self, result: AllocationResult):
        self._result = result

    def get_result(self) -> AllocationResult | None:
        return self._result

    def clear(self):
        self._cargos = None
        self._tanks = None
        self._result = None


# Single shared instance (acts as lightweight singleton)
store = SessionStore()