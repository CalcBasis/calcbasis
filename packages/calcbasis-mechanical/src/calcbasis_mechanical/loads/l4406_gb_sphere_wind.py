"""mechanical/L-4406 — wind load on a spherical tank, GB 51006-2014 7.4.12."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb51006 import CONDITIONS, design_pressure, gb51006

CALC_ID = "mechanical/L-4406"


def _formula(v, ctx):
    pressure = design_pressure(v, ctx) * v["height_factor"]
    diameter = v["outside_diameter"] + 2.0 * v["insulation"] / 1000.0
    area = math.pi * diameter**2 / 4.0
    force = 0.45 * v["vibration_factor"] * pressure * area
    return {
        "wind_force": force,
        "wind_area": area,
        "base_moment": force * v["centre_height"],
        "design_pressure": pressure / v["height_factor"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on a spherical tank (GB 51006)",
        version="1.0.0",
        summary="Wind force on a sphere for liquefied gas and its moment at the column base to GB 51006-2014.",
        keywords=(
            "GB 51006",
            "spherical tank wind load",
            "LPG sphere",
            "Horton sphere",
            "shape coefficient 0.45",
            "球罐风荷载",
            "球形储罐",
            "球罐体型系数",
        ),
        inputs=(
            Param(
                "basic_wind_pressure",
                "Basic wind pressure of the site (mechanical/L-4001).",
                unit="kN/m^2",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "height_factor",
                "Height factor of the wind pressure at the level (mechanical/L-4003).",
                symbol="μ_z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "condition",
                "Load condition; the water test uses 0.15 and work with an outdoor crane 0.30 kN/m² instead of the site pressure.",
                kind="choice",
                choices=CONDITIONS,
                default="operation",
                default_reason="Normal operation.",
            ),
            Param(
                "outside_diameter",
                "Outside diameter of the sphere.",
                unit="m",
                symbol="D_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "insulation",
                "Thickness of the insulation.",
                unit="mm",
                symbol="t_i",
                default=0.0,
                default_reason="Not insulated.",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            Param(
                "centre_height",
                "Height of the centre of the sphere above the column base.",
                unit="m",
                symbol="h_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "vibration_factor",
                "Vibration factor from Table 7.4.12 for the natural period: 1.35 below 0.25 s up to 2.12 from 5 s on.",
                symbol="β_z",
                hard_min=1.35,
                hard_max=2.12,
            ),
        ),
        outputs=(
            Output("wind_force", "Wind force on the sphere.", "kN", "F"),
            Output("wind_area", "Wind area.", "m^2", "A"),
            Output("base_moment", "Moment of the wind force at the column base.", "kN*m", "M"),
            Output("design_pressure", "Basic wind pressure used.", "kN/m^2", "w_d"),
        ),
        formulas=(
            "A = π (D_o + 2 t_i)²/4",
            "F = 0.45 β_z μ_z w_d A",
            "M = F h_0",
            "w_d = max(w_0, 0.35) in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane (kN/m²)",
        ),
        assumptions=("The coefficient 0.45 already covers the attachments of the sphere.",),
        limitations=(
            "The wind on the columns and braces comes on top.",
            "The height factor is that at the centre of the sphere.",
        ),
        sources=(
            gb51006("7.4.12", "Shape coefficient 0.45 and the range of the vibration factor in Table 7.4.12."),
            gb51006(
                "7.4.1",
                "Basic wind pressure at least 0.35 kN/m² in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane.",
            ),
        ),
        related=(
            "mechanical/L-4001",
            "mechanical/L-4003",
            "mechanical/L-4404",
        ),
        formula=_formula,
    )
)
