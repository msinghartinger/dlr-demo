"""Compare analytical and regression EGT increases for the same flight."""

from deterioration import AnalyticalDeterioration, RegressionDeterioration
from engine import Engine


def synthetic_training_data() -> tuple[list[tuple[int, float]], list[float]]:
    exposures = [(100, 120.0), (200, 500.0), (400, 680.0), (700, 1600.0)]
    return exposures, [0.01 * cycles + 0.02 * hours for cycles, hours in exposures]

if __name__ == "__main__":
    # Initialisation: fit the regression and inject each model.
    X_train, y_train = synthetic_training_data()
    engines = {
        "Regression": Engine(RegressionDeterioration(X_train, y_train)),
        "Analytical": Engine(AnalyticalDeterioration()),
    }

    # Execution: record the same completed flight with either model.
    for name, engine in engines.items():
        print(f"{name}: {engine.deteriorate(1.5):.5f} deg C")
