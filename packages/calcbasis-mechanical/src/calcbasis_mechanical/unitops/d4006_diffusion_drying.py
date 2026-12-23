"""mechanical/D-4006 — drying time when diffusion inside the material sets the pace."""

from __future__ import annotations

import math
from functools import lru_cache

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import COMPANION_DRYING, DIFFUSION, positive

CALC_ID = "mechanical/D-4006"


def _bessel(order: int, x: float) -> float:
    """Bessel function of the first kind, from its integral; the trapezoidal rule is exact to rounding here."""
    n = 40 + int(2.0 * x)
    ends = 0.5 * (1.0 + math.cos(order * math.pi))
    inner = sum(math.cos(order * a - x * math.sin(a)) for a in (math.pi * k / n for k in range(1, n)))
    return (ends + inner) / n


@lru_cache(maxsize=1)
def _bessel_roots() -> tuple[float, ...]:
    """Roots of J0, from McMahon's expansion; the first ones are refined by Newton's method."""
    roots = []
    for k in range(1, 81):
        b = (4.0 * k - 1.0) * math.pi
        x = b / 4.0 + 1.0 / (2.0 * b) - 31.0 / (6.0 * b**3)
        for _ in range(3 if k <= 12 else 1):
            x += _bessel(0, x) / _bessel(1, x)
        roots.append(x)
    return tuple(roots)


def moisture_left(shape: str, fourier: float) -> float:
    """Share of the removable moisture left at a Fourier number D·t/L²."""
    root = math.sqrt(fourier / math.pi)
    if fourier < 1e-3:  # the front has not reached the middle
        if shape == "slab":
            return 1.0 - 2.0 * root
        if shape == "cylinder":
            return 1.0 - 4.0 * root + fourier + fourier * root / 3.0
        return 1.0 - 6.0 * root + 3.0 * fourier
    total = 0.0
    for k in range(1, 81):
        if shape == "slab":
            weight, rate = 8.0 / ((2 * k - 1) ** 2 * math.pi**2), ((2 * k - 1) * math.pi / 2.0) ** 2
        elif shape == "sphere":
            weight, rate = 6.0 / (k**2 * math.pi**2), (k * math.pi) ** 2
        else:
            rate = _bessel_roots()[k - 1] ** 2
            weight = 4.0 / rate
        term = weight * math.exp(-rate * fourier)
        total += term
        if term < 1e-15:
            break
    return total


def _formula(v, ctx):
    start, rest = v["initial_moisture"], v["equilibrium_moisture"]
    if start <= rest:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the initial moisture must lie above the equilibrium moisture.",
            hint="At or below the equilibrium moisture nothing dries.",
        )
    if (v["final_moisture"] is None) == (v["time"] is None):
        raise CalcError(
            "missing_input" if v["time"] is None else "invalid_value",
            f"{CALC_ID}: give exactly one of final_moisture and time.",
            hint="With the moisture you get the time, with the time the moisture.",
        )
    shape, length = v["shape"], v["path"] / 1000.0
    if v["final_moisture"] is not None:
        left = (v["final_moisture"] - rest) / (start - rest)
        if not 0.0 < left < 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the final moisture must lie between the equilibrium moisture and the initial one.",
                hint="The equilibrium moisture itself is only reached after an endless time.",
            )
        low, high = 1e-14, 100.0
        for _ in range(100):
            middle = math.sqrt(low * high)
            if moisture_left(shape, middle) > left:
                low = middle
            else:
                high = middle
        fourier = math.sqrt(low * high)
    else:
        fourier = v["diffusivity"] * v["time"] * 3600.0 / length**2
        left = moisture_left(shape, fourier)
    return {
        "drying_time": fourier * length**2 / v["diffusivity"] / 3600.0,
        "moisture": rest + left * (start - rest),
        "moisture_ratio": left,
        "fourier": fourier,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Drying time controlled by diffusion",
        version="1.0.0",
        summary=(
            "Time to dry a slab, a cylinder or a sphere when the moisture has to diffuse to the surface, or the "
            "mean moisture after a time. For wood, food, clay and other dense materials in the falling rate "
            "period."
        ),
        keywords=(
            "diffusion controlled drying",
            "effective moisture diffusivity",
            "Fick second law drying",
            "slab drying time",
            "sphere drying time",
            "wood drying time",
            "falling rate diffusion",
            "扩散控制干燥",
            "有效扩散系数",
            "菲克第二定律",
            "平板干燥时间",
            "球形颗粒干燥",
            "木材干燥时间",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the pieces: slab (dries through its faces), cylinder (long, through its side) or sphere.",
                kind="choice",
                choices=("slab", "cylinder", "sphere"),
                required=True,
            ),
            positive(
                "path",
                "Way the moisture has to go: half the thickness of a slab that dries on both faces, the whole thickness if on one face, or the radius.",
                "mm",
                "L",
            ),
            positive("diffusivity", "Effective diffusivity of the moisture in the material.", "m**2/s", "D"),
            Param(
                "initial_moisture", "Moisture at the start, water per dry solid.", unit="1", symbol="X_1", hard_min=0.0
            ),
            Param(
                "equilibrium_moisture",
                "Moisture at the surface, in equilibrium with the air.",
                unit="1",
                symbol="X_e",
                required=False,
                default=0.0,
                default_reason="dry air",
                hard_min=0.0,
            ),
            Param(
                "final_moisture",
                "Mean moisture wanted. Give this or the time.",
                unit="1",
                symbol="X_2",
                required=False,
                hard_min=0.0,
            ),
            positive("time", "Drying time.", "h", "t_g", required=False),
        ),
        outputs=(
            Output("drying_time", "Drying time.", "h", "t"),
            Output("moisture", "Mean moisture at the end, water per dry solid.", "1", "X"),
            Output("moisture_ratio", "Share of the removable moisture left.", "1", "MR"),
            Output("fourier", "Fourier number.", "1", "Fo"),
        ),
        formulas=(
            "MR = (X − X_e)/(X_1 − X_e), Fo = D·t/L²",
            "MR = Σ 8/[(2k − 1)²·π²]·exp[−(2k − 1)²·π²·Fo/4] (slab)",
            "MR = Σ 4/β_k²·exp(−β_k²·Fo), J_0(β_k) = 0 (cylinder)",
            "MR = Σ 6/(k²·π²)·exp(−k²·π²·Fo) (sphere)",
        ),
        assumptions=(
            (
                "The surface is in equilibrium with the air from the start, the diffusivity is constant, and the "
                "piece does not shrink."
            ),
        ),
        limitations=(
            (
                "The effective diffusivity rises strongly with temperature and often falls with the moisture. Use "
                "a value measured near your conditions."
            ),
            ("A constant rate period before this one is calculated in mechanical/D-4004."),
        ),
        sources=(
            DIFFUSION,
            COMPANION_DRYING,
        ),
        related=(
            "mechanical/D-4004",
            "mechanical/D-1101",
        ),
        formula=_formula,
    )
)
