# Interchangeable engine deterioration models

## Purpose


This example illustrates how a scientific requirement can be translated into a modular, extensible and independently testable implementation. Using engine deterioration as a use case, it demonstrates how an analytical model and a simple machine-learning regression model can be integrated through a common interface without modifying the simulation component that uses them.

## Requirements

> As a maintenance researcher, I want to compare alternative deterioration models under identical operating conditions to assess the influence of different modelling assumptions.

Acceptance Criteria:
1. Alternative models can be integrated without modifying the engine implementation.
2. Models predict cumulative EGT increase in deg C through a common documented interface.
3. Model predictions and integration can be independently verified against reference results.

## Architecture

              Engine
                 |
                 | uses
                 v
        DeteriorationModel
            (Protocol)
                 |
                 | egti(inputs) -> float
                 |         |
                 |         v
                 |  DeteriorationInputs
                 |  «frozen dataclass»
                 |  - flight_cycles: int
                 |  - flight_hours: float
                 |
         +-------+--------+
         |                |
    Analytical        Regression
   Deterioration     Deterioration

`Engine` owns the operational state (cumulative flight cycles and hours) and receives a `DeteriorationModel` through dependency injection in the constructor. It depends only on the common protocol, not on concrete model implementations.

`Engine.deteriorate()` records a completed flight. When `engine.egti` is accessed, the engine passes an immutable `DeteriorationInputs` snapshot to the model. Each model uses the inputs it requires without accessing or modifying the engine's internal state.

This separates scientific modelling from simulation-state management, allowing alternative models to be developed, tested and integrated independently.

## Implementation

- **Analytical:** For an unwashed CFM56-5B3, Equation 15 of [Pohya et al. (2021)](https://elib.dlr.de/144401/1/aerospace-08-00187.pdf#page=22) gives the combined increase from dirt and wear: `79.4 * (1 - 0.999803**cycles)` deg C.
- **Regression:** Four fixed synthetic observations follow `EGTI = 0.01 * cycles + 0.02 * hours` in deg C. Different hours-per-cycle ratios let the fit distinguish the two effects. The model fits non-negative coefficients with zero intercept at construction; flight execution uses only prediction.

## Verification

For criterion 1, one integration test runs both models through flights of 1.5 and 2.25 hours. For criterion 2, model-only tests compare the analytical result with a reference sum of cycle increments and regression predictions with hand-calculated targets.

## Usage

Tested with Python 3.14.4. From the project directory (Linux/macOS):

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
python -m pytest -q
```
