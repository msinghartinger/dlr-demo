"""Engine state for a flight completion hook; no event loop is provided."""

from math import isfinite

from deterioration import DeteriorationInputs, DeteriorationModel


class Engine:
    """Track flight exposure and delegate EGT increase to the given model."""

    def __init__(self, model: DeteriorationModel) -> None:
        self._model = model
        self._flight_cycles = 0
        self._flight_hours = 0.0

    @property
    def flight_cycles(self) -> int:
        """Number of flights completed since the engine was new."""
        return self._flight_cycles

    @property
    def flight_hours(self) -> float:
        """Total airborne time of completed flights since new, in hours."""
        return self._flight_hours

    @property
    def egti(self) -> float:
        """Current cumulative EGT increase in degrees Celsius."""
        inputs = DeteriorationInputs(self._flight_cycles, self._flight_hours)
        return self._model.egti(inputs)

    def deteriorate(self, duration_hours: float) -> float:
        """Record one flight with a finite, non-negative duration and return EGTI."""
        if not isfinite(duration_hours) or duration_hours < 0:
            raise ValueError("duration_hours must be finite and non-negative")
        self._flight_cycles += 1
        self._flight_hours += duration_hours
        return self.egti
