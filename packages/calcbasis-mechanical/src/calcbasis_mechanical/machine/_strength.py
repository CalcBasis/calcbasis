"""Shared sources, inputs and arithmetic of the basic strength calculations of machine parts (M-12xx, M-13xx, M-15xx)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._drive import positive

MANSON = Source(
    title="Manson, S. S.: Fatigue: A Complex Subject - Some Simple Approximations (NASA TM X-52084)",
    publisher="NASA, 1965",
    license_status="public_domain",
    section="Method of universal slopes, equation 2 and figures 21 to 23",
    url="https://ntrs.nasa.gov/api/citations/19650010514/downloads/19650010514.pdf",
    note="Strain range as the sum of an elastic line with the slope −0.12 and the intercept 3.5·σ_u/E and a plastic line "
    "with the slope −0.6 and the intercept D^0.6, D = ln(1/(1 − RA)), from tests on 29 materials.",
)

MODULUS = Param(
    "elastic_modulus",
    "Modulus of elasticity.",
    unit="MPa",
    symbol="E",
    default=206000.0,
    default_reason="steel",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def optional(name: str, text: str, unit: str | None, symbol: str, **more) -> Param:
    return positive(name, text, unit, symbol, required=False, **more)


def need(calc_id: str, v, case: str, *names: str) -> None:
    """All inputs in names must be given for this case."""
    missing = [name for name in names if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{calc_id}: {' and '.join(missing)} is needed for {case}.",
            hint=f"Give {', '.join(names)}.",
        )


def bisect(function, low: float, high: float) -> float:
    """Root of a function that changes its sign between low and high."""
    start = function(low) > 0.0
    for _ in range(200):
        middle = (low + high) / 2.0
        if middle in (low, high):
            break
        if (function(middle) > 0.0) == start:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def ring(outer: float, inner: float) -> tuple[float, float]:
    """(area, second moment of area) of a round section."""
    return math.pi / 4.0 * (outer**2 - inner**2), math.pi / 64.0 * (outer**4 - inner**4)
