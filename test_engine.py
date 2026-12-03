import pytest

from deterioration import AnalyticalDeterioration, DeteriorationInputs, RegressionDeterioration
from engine import Engine
from main import synthetic_training_data


def test_engine_runs_the_same_flights_with_either_model() -> None:
    regression = RegressionDeterioration(*synthetic_training_data())
    for model, expected in [(AnalyticalDeterioration(), 0.0312805185654), (regression, 0.095)]:
        engine = Engine(model)
        assert engine.egti == 0.0
        engine.deteriorate(1.5)
        assert engine.deteriorate(2.25) == pytest.approx(expected)
        assert (engine.flight_cycles, engine.flight_hours) == (2, 3.75)


def test_analytical_egti_depends_only_on_cycles() -> None:
    model = AnalyticalDeterioration()
    # Independent reference: sum 1000 increments starting at 0.0156418 deg C,
    # each 0.999803 times the preceding increment.
    for hours in (1750.0, 2500.0):
        assert model.egti(DeteriorationInputs(1000, hours)) == pytest.approx(14.1987290915)


def test_regression_egti_depends_on_cycles_and_hours() -> None:
    model = RegressionDeterioration(*synthetic_training_data())
    # Held-out targets from 0.01 deg C/cycle and 0.02 deg C/hour.
    assert model.egti(DeteriorationInputs(300, 450.0)) == pytest.approx(12.0)
    assert model.egti(DeteriorationInputs(400, 450.0)) == pytest.approx(13.0)
    assert model.egti(DeteriorationInputs(300, 600.0)) == pytest.approx(15.0)
