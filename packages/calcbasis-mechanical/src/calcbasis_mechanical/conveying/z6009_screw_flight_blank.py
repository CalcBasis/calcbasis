"""mechanical/Z-6009 — flat blank of a screw flight."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HELIX

CALC_ID = "mechanical/Z-6009"


def _formula(v, ctx):
    outer, inner, pitch = v["screw_diameter"], v["shaft_diameter"], v["pitch"]
    if inner >= outer:
        raise CalcError("invalid_value", f"{CALC_ID}: the shaft must be thinner than the screw.", hint="Check units.")
    long, short = math.hypot(math.pi * outer, pitch), math.hypot(math.pi * inner, pitch)
    # the difference of the two edges without loss of digits
    gap = math.pi**2 * (outer - inner) * (outer + inner) / (long + short)
    hole = short * (outer - inner) / gap
    disc = hole + outer - inner
    angle = 360.0 * long / (math.pi * disc)
    out = {
        "blank_inner_diameter": hole,
        "blank_outer_diameter": disc,
        "blank_angle": angle,
        "cut_out_angle": 360.0 - angle,
        "outer_edge": long,
        "inner_edge": short,
        "turns_per_ring": 360.0 / angle,
    }
    if v["thickness"] is not None:
        area = (long + short) / 2.0 * (outer - inner) / 2.0
        out["flight_mass"] = v["density"] * v["thickness"] * area / 1e9
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flat blank of a screw flight",
        version="1.0.0",
        summary="Inner and outer radius, angle and mass of the flat ring from which one turn of a screw flight is pressed, so that both edges keep their length.",
        keywords=(
            "screw flight blank",
            "helical flight development",
            "flat pattern of an auger flight",
            "sectional flight",
            "螺旋叶片展开",
            "叶片下料",
            "绞龙叶片",
            "展开图",
            "螺旋叶片放样",
        ),
        inputs=(
            Param(
                "screw_diameter",
                "Outer diameter of the flight.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_diameter",
                "Outer diameter of the pipe that carries the flight.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pitch", "Pitch.", unit="mm", symbol="S", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "thickness",
                "Thickness of the plate, for the mass.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the plate.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("blank_inner_diameter", "Diameter of the hole in the blank.", "mm", "d_0"),
            Output("blank_outer_diameter", "Outer diameter of the blank.", "mm", "D_0"),
            Output("blank_angle", "Angle of the ring used for one turn.", "deg", "α"),
            Output(
                "cut_out_angle",
                "Angle cut out of the full ring; negative if one ring is not enough for one turn.",
                "deg",
                "β",
            ),
            Output("outer_edge", "Length of the outer edge.", "mm", "L_a"),
            Output("inner_edge", "Length of the inner edge.", "mm", "L_i"),
            Output("turns_per_ring", "Turns of the screw from one ring that is only slit, not cut out.", "1", "z"),
            Output("flight_mass", "Mass of the flight for one turn.", "kg", "m_1"),
        ),
        formulas=(
            "L_a = √((π·D)² + S²), L_i = √((π·d)² + S²)",
            "d_0 = L_i·(D − d)/(L_a − L_i), D_0 = d_0 + D − d",
            "α = 360°·L_a/(π·D_0), β = 360° − α, z = 360°/α",
            "m_1 = ρ·t·(L_a + L_i)/2·(D − d)/2",
        ),
        assumptions=(
            "Both edges keep their length and the width stays (D − d)/2.",
            "The plate is thin.",
        ),
        limitations=(
            "A helical flight cannot be unrolled exactly: the plate is stretched a little when it is pressed, so make a trial piece.",
            "Leave some extra on the outside for turning the flight to its diameter.",
        ),
        sources=(HELIX,),
        related=(
            "mechanical/Z-6001",
            "mechanical/Z-6105",
        ),
        formula=_formula,
    )
)
