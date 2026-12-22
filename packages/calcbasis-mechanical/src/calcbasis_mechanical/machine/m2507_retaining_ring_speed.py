"""mechanical/M-2507 — loosening speed of a retaining ring on a shaft."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._circlip import BENDING, FREE, GROOVE, SHAPE, WIDTH
from ._drive import positive
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-2507"
# ∫ (1 + cos θ)·((1 − cos θ)/2)^(1/3) dθ from 0 to π for the tapered ring
TAPERED = 48.0 * 2.0 * math.gamma(5.0 / 6.0) * math.gamma(1.5) / math.gamma(7.0 / 3.0) / math.pi


def _formula(v, ctx):
    groove, free, width = v["groove_diameter"], v["free_diameter"], v["ring_width"]
    if free >= groove:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the free ring is not smaller than the groove and never sits tight.",
            hint="free_diameter is the inside diameter of the ring before it is fitted.",
        )
    radius = (groove + width) / 2.0
    factor = 36.0 if v["ring_shape"] == "even" else TAPERED
    density = v["density"] * 1e-12  # t/mm³, so that MPa, mm and s fit together
    omega = width * math.sqrt((groove - free) * v["elastic_modulus"] / (factor * density * radius**5))
    out = {
        "loosening_speed": 30.0 * omega / math.pi,
        "circumferential_speed": omega * radius / 1e3,
        "seat": (groove - free) / groove * 100.0,
        "shape_factor": factor,
        "neutral_radius": radius,
    }
    if v["speed"] is not None:
        ratio = v["speed"] / out["loosening_speed"]
        out["speed_reserve"] = 1.0 / ratio
        out["remaining_seat"] = 100.0 * (1.0 - ratio**2)
        if ratio >= 1.0:
            out["remaining_seat"] = 0.0
            ctx.warn("comes_loose", "At this speed the ring lifts from the bottom of its groove and can come off.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Retaining ring loosening speed",
        version="1.0.0",
        summary="Speed at which centrifugal force lifts a circlip from the bottom of its groove on a rotating shaft.",
        keywords=(
            "circlip loosening speed",
            "retaining ring speed limit",
            "snap ring centrifugal",
            "circlip rpm limit",
            "ring lifts from groove",
            "挡圈松脱转速",
            "挡圈极限转速",
            "卡簧离心力",
            "轴用挡圈转速",
        ),
        inputs=(
            GROOVE,
            FREE,
            WIDTH,
            SHAPE,
            positive(
                "density",
                "Density of the ring.",
                "kg/m**3",
                "ρ",
                required=False,
                default=7850.0,
                default_reason="steel",
            ),
            MODULUS,
            optional("speed", "Speed of the shaft.", "rpm", "n"),
        ),
        outputs=(
            Output("loosening_speed", "Speed at which the ring comes loose.", "rpm", "n_ab"),
            Output("speed_reserve", "Loosening speed over speed of the shaft.", "1", "S_n"),
            Output("remaining_seat", "Share of the seat that is left at this speed.", "percent", "η_n"),
            Output("circumferential_speed", "Speed of the middle of the ring when it comes loose.", "m/s", "v_ab"),
            Output("seat", "Widening of the ring in the groove over the groove diameter.", "percent", "ε"),
            Output("shape_factor", "Number of the ring shape.", "1", "k"),
            Output("neutral_radius", "Radius of the middle of the ring.", "mm", "R"),
        ),
        formulas=(
            "R = (d_2 + b)/2",
            "ω² = (d_2 − d_3)·E·b²/(k·ρ·R⁵), n_ab = 30·ω/π, v_ab = ω·R",
            "k = 36 for even width; tapered: k = 96·Γ(5/6)·Γ(3/2)/(π·Γ(7/3)) = 25.7",
            "S_n = n_ab/n, η_n = 1 − (n/n_ab)², ε = (d_2 − d_3)/d_2",
        ),
        assumptions=(
            "The ring is loose when centrifugal force alone would widen it as much as the groove does.",
            "Thin ring: its width is small against its radius. The lugs are left out.",
        ),
        limitations=(
            "Heavy lugs at the ends lower the speed. Keep a margin, or use a ring that locks itself or has a cover.",
            "DIN 471 was not read; the loosening speeds in its tables can differ.",
            "Sudden speeding up and an axial load from parts that turn on the shaft are not included.",
        ),
        sources=(BENDING,),
        related=("mechanical/M-2506", "mechanical/M-2508"),
        formula=_formula,
    )
)
