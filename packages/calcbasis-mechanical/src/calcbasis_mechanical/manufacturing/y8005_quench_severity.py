"""mechanical/Y-8005 — critical diameter for a real quench (Grossmann H)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GROSSMANN, NPTEL_QUENCH, bisect, need, one_of, reject_unused, scope_error

CALC_ID = "mechanical/Y-8005"


ZEROS_J0 = (2.404825557695773, 5.520078110286311, 8.653727912911013, 11.791534439014281, 14.930917708487787)
ZEROS_J1 = (0.0, 3.831705970207512, 7.015586669815619, 10.173468135062722, 13.323691936314223)
STEPS = 48


def _bessel(x: float) -> tuple[float, float]:
    """J0 and J1 by the trapezoidal rule on their integrals, exact to rounding for x below 20."""
    angles = [math.pi * (i + 0.5) / STEPS for i in range(STEPS)]
    j0 = sum(math.cos(x * math.sin(a)) for a in angles) / STEPS
    j1 = sum(math.cos(a - x * math.sin(a)) for a in angles) / STEPS
    return j0, j1


def _half_time(biot: float) -> float:
    """Fourier number (on the radius) at which the centre has lost half of the temperature difference."""
    terms = []
    for i, (low, high) in enumerate(zip(ZEROS_J1, ZEROS_J0, strict=True)):
        sign = -1.0 if i % 2 else 1.0

        def residual(x: float, sign: float = sign) -> float:
            j0, j1 = _bessel(x)
            return sign * (x * j1 - biot * j0)

        root = high if math.isinf(biot) else bisect(residual, low, high)
        j0, j1 = _bessel(root)
        terms.append((root**2, 2.0 * j1 / (root * (j0**2 + j1**2))))
    high = 1.0 / terms[0][0]
    return bisect(lambda fo: 0.5 - sum(c * math.exp(-e * fo) for e, c in terms), 0.05, 3.0 * high + 0.05)


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("ideal_diameter", "bar_diameter"))
    if one_of(CALC_ID, v, ("severity", "film_coefficient")) == "severity":
        reject_unused(CALC_ID, v, ("conductivity",), "a given severity")
        severity = v["severity"]
    else:
        need(CALC_ID, v, ("conductivity",), "a severity from film_coefficient")
        severity = 0.0254 * v["film_coefficient"] / (2.0 * v["conductivity"])
    per_mm = severity / 25.4
    biot = per_mm * v[given]
    if not 0.02 <= biot <= 500.0:
        raise scope_error(CALC_ID, f"H·D is {biot:.3g}, outside 0.02 to 500.", "Check the unit of the severity.")
    ideal = _half_time(math.inf)
    if given == "bar_diameter":
        real = v["bar_diameter"]
        wanted = real * math.sqrt(_half_time(biot) / ideal)
    else:
        wanted = v["ideal_diameter"]
        real = bisect(lambda d: d * math.sqrt(_half_time(per_mm * d) / ideal) - wanted, 1e-3 * wanted, wanted, 60)
    return {
        "critical_diameter": real,
        "needed_ideal_diameter": wanted,
        "used_severity": severity,
        "biot": per_mm * real,
        "diameter_ratio": real / wanted,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Critical diameter for a real quench (Grossmann H)",
        version="1.0.0",
        summary="Diameter of a round bar that gets 50 % martensite at its centre in a bath of severity H from the ideal critical diameter, or the ideal diameter that a bar of given size needs.",
        keywords=(
            "quench severity",
            "Grossmann H",
            "critical diameter",
            "ideal diameter",
            "hardening through",
            "淬火烈度",
            "临界直径",
            "淬透直径",
            "油淬 水淬",
        ),
        inputs=(
            Param(
                "ideal_diameter",
                "Ideal critical diameter of the steel.",
                unit="mm",
                symbol="D_I",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_diameter",
                "Diameter of the bar, to get the ideal diameter it needs.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "severity",
                "Severity of the quench H = h/(2·k).",
                unit="1/inch",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "film_coefficient",
                "Mean heat transfer coefficient at the surface, in place of H.",
                unit="W/(m**2*K)",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "conductivity",
                "Conductivity of the steel, with the coefficient.",
                unit="W/(m*K)",
                symbol="k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("critical_diameter", "Diameter that hardens to 50 % martensite at the centre.", "mm", "D_c"),
            Output("needed_ideal_diameter", "Ideal critical diameter that belongs to it.", "mm", "D_n"),
            Output("used_severity", "Severity used.", "1/inch", "H_u"),
            Output("biot", "Biot number H·D of the bar.", "1", "Bi"),
            Output("diameter_ratio", "Real over ideal diameter.", "1", "q"),
        ),
        formulas=(
            "H = h/(2·k), Bi = H·D_c",
            "Fo(Bi)·D_c² = Fo(∞)·D_n²",
            "Fo from ½ = Σ 2·J₁(λ)/(λ·(J₀² + J₁²))·exp(−λ²·Fo), λ·J₁(λ) = Bi·J₀(λ)",
        ),
        assumptions=(
            "Long round bar, one mean heat transfer coefficient, constant properties of the steel.",
            "Equal time to half of the temperature difference gives equal structure.",
        ),
        limitations=(
            "H is a rough mean: boiling, scale, racking and flow change it. Take it from trials in the own bath when possible.",
            "The charts in use were partly drawn from tests and differ by a few percent.",
            "Plates and squares need an equivalent round.",
        ),
        sources=(
            GROSSMANN,
            NPTEL_QUENCH,
        ),
        related=(
            "mechanical/Y-8003",
            "mechanical/Y-8004",
            "mechanical/Y-8010",
            "mechanical/H-8202",
        ),
        formula=_formula,
    )
)
