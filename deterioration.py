from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class DeteriorationInputs:
    """Inputs for engine deterioration models

    flight_cycles counts completed flights (one cycle per flight).
    flight_hours sums their airborne durations in hours.
    Both values are non-negative and start at zero.
    """

    flight_cycles: int
    flight_hours: float


class DeteriorationModel(Protocol):
    def egti(self, inputs: DeteriorationInputs) -> float:
        """Predict cumulative EGT increase (deg C) above the new-engine baseline."""
        ...


class RegressionDeterioration:
    """Fit once at construction and predict EGT increase (in deg C)"""

    def __init__(
        self, X_train: Sequence[Sequence[float]], y_train: Sequence[float]
    ) -> None:
        """Fit from rows of (flight cycles, flight hours) and EGT increases."""
        from sklearn.linear_model import LinearRegression

        self._estimator = LinearRegression(positive=True, fit_intercept=False)
        self._estimator.fit(X_train, y_train)

    def egti(self, inputs: DeteriorationInputs) -> float:
        features = [[inputs.flight_cycles, inputs.flight_hours]]
        return float(self._estimator.predict(features)[0])


@dataclass(frozen=True)
class AnalyticalDeterioration:
    """LYFE Eq. 15 defaults: asymptote a (deg C) and dimensionless base b."""

    a: float = 79.4
    b: float = 0.999803

    def egti(self, inputs: DeteriorationInputs) -> float:
        return self.a * (1.0 - self.b**inputs.flight_cycles)
