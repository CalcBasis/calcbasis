"""Response of one floor mode to the crowd loads of GB/T 51228-2017 section 12.1, shared by the floor vibration checks."""

from __future__ import annotations

import math

from calcbasis import Source

PERSON = 600.0  # N, weight of one person, 12.1.2
HALF_PI = math.pi / 2.0

GBT_51228 = Source(
    title="GB/T 51228-2017, Standard for vibration load of buildings (建筑振动荷载标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="12.1.2 to 12.1.4, equations (12.1.2) and (12.1.3), tables 12.1.2 to 12.1.4, with the commentary",
    note="Load of a walking crowd and of people in rhythmic activity as a sum of sine terms. Read from a public online "
    "copy with the images of the equations and tables on 2026-12-22. Text not reproduced.",
)
MODE_THEORY = Source(
    title="Steady response of a damped single degree of freedom system to harmonic load, with modal mass and modal load "
    "of a sine-shaped floor mode (classical structural dynamics)",
    license_status="own_derivation",
    note="A beam-type mode φ = sin(πx/L) has a mean of 2/π and a mean square of 1/2; a panel mode, the product of two "
    "sines, has 4/π² and 1/4. The acceleration of term i is (P_i/M)·r²/√((1 − r²)² + (2ζr)²) with r = i·f/f_n.",
)

# mean of the mode shape and mean of its square
MODES = {"beam": (2.0 / math.pi, 0.5), "panel": (4.0 / math.pi**2, 0.25)}


def walking_terms(f: float, order: int) -> list[tuple[float, float]]:
    """(dynamic factor, phase) of a walking crowd, table 12.1.2."""
    rows = [(0.37 * (f - 1.0), 0.0), (0.10, HALF_PI), (0.06, HALF_PI), (0.06, HALF_PI), (0.06, HALF_PI)]
    return rows[:order]


def term_response(force: float, mass: float, damping: float, ratio: float) -> tuple[float, float]:
    """Acceleration amplitude (m/s²) and phase lag of one sine term; force in N, mass in kg."""
    real, imaginary = 1.0 - ratio * ratio, 2.0 * damping * ratio
    return force / mass * ratio * ratio / math.hypot(real, imaginary), math.atan2(imaginary, real)


def peak_of_sum(terms: list[tuple[float, float]]) -> float:
    """Largest absolute value over one period of Σ A_i·sin(i·θ − φ_i), terms given from i = 1."""

    def value(t: float) -> float:
        return sum(a * math.sin(i * t - p) for i, (a, p) in enumerate(terms, start=1))

    n = 180
    step = 2.0 * math.pi / n
    samples = [abs(value(k * step)) for k in range(n)]
    top = max(samples)
    best = top
    for k, s in enumerate(samples):
        if s < 0.97 * top or s < samples[k - 1] or s < samples[(k + 1) % n]:
            continue
        lo, hi = (k - 1) * step, (k + 1) * step
        for _ in range(60):
            a, b = lo + (hi - lo) / 3.0, hi - (hi - lo) / 3.0
            if abs(value(a)) < abs(value(b)):
                lo = a
            else:
                hi = b
        best = max(best, abs(value((lo + hi) / 2.0)))
    return best


def sweep(low: float, high: float, natural: float, order: int) -> list[float]:
    """Load frequencies to try: steps of at most 0.01 Hz and every one that puts a term on the natural frequency."""
    n = max(1, math.ceil((high - low) / 0.01 - 1e-9))
    tries = {low + (high - low) * k / n for k in range(n + 1)}
    tries |= {natural / i for i in range(1, order + 1) if low <= natural / i <= high}
    return sorted(tries)
