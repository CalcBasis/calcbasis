"""mechanical/L-9203 — flood loads: hydrostatic, moving water and debris impact, ASCE 7-02 5.3.3 and C5.3.3.5."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-9203"

G = 9.81  # m/s², as printed
IMPORTANCE = {"I": 0.6, "II": 1.0, "III": 1.2, "IV": 1.3}  # Table C5-3
FREEBOARD = 0.30  # m


def _formula(v, ctx):
    warn_edition(ctx)
    gamma, b = v["water_weight"], v["width"]
    depth = v["flood_depth"] + (FREEBOARD if v["free_water"] == "yes" else 0.0)
    surcharge = v["drag_coefficient"] * v["velocity"] ** 2 / (2.0 * G)
    still, moving = 0.5 * gamma * depth**2 * b, gamma * surcharge * depth * b
    out = {
        "total_force": still + moving,
        "hydrostatic_force": still,
        "hydrodynamic_force": moving,
        "surcharge_depth": surcharge,
        "design_depth": depth,
        "base_pressure": gamma * (depth + surcharge),
        "base_moment": still * depth / 3.0 + moving * depth / 2.0,
    }
    if v["debris_weight"] is not None:
        out["impact_force"] = (
            pi
            * v["debris_weight"]
            * v["velocity"]
            * IMPORTANCE[v["structure_category"]]
            * 0.8
            * v["depth_coefficient"]
            * v["blockage_coefficient"]
            * v["response_ratio"]
            / (2.0 * G * v["impact_duration"])
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flood loads on walls: still water, moving water and debris impact (ASCE 7-02)",
        version="1.0.0",
        summary="Hydrostatic and hydrodynamic force of a flood on a building wall to ASCE 7-02, by an equivalent surcharge depth, and the impact force of floating debris from its commentary.",
        keywords=(
            "ASCE 7-02",
            "flood load",
            "hydrostatic flood pressure",
            "hydrodynamic load",
            "surcharge depth",
            "debris impact",
            "floating log impact",
            "flood wall force",
            "洪水荷载",
            "洪水静水压力",
            "动水压力",
            "漂浮物撞击",
        ),
        inputs=(
            Param(
                "flood_depth",
                "Depth from the ground, with scour, to the design flood elevation.",
                unit="m",
                symbol="d_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "velocity",
                "Mean speed of the water; this method ends at 3.05 m/s (10 ft/s).",
                unit="m/s",
                symbol="V",
                hard_min=0.0,
                hard_max=3.05,
            ),
            Param(
                "width",
                "Width of the wall across the flow.",
                unit="m",
                symbol="b",
                default=1.0,
                default_reason="Force per metre of wall.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "free_water",
                "Surface exposed to free water: 0.30 m is added to the depth.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="Wall in the open flood.",
            ),
            Param(
                "drag_coefficient",
                "Drag or shape factor, at least 1.25.",
                symbol="a",
                default=1.25,
                default_reason="Smallest value of 5.3.3.3; long or blunt shapes need more.",
                hard_min=1.25,
                hard_max=3.0,
            ),
            Param(
                "water_weight",
                "Unit weight of water: 9.80 kN/m³ fresh, 10.05 kN/m³ salt.",
                unit="kN/m^3",
                symbol="γ_w",
                default=9.8,
                default_reason="Fresh water.",
                hard_min=9.0,
                hard_max=13.0,
            ),
            Param(
                "debris_weight",
                "Weight of the floating object; the commentary calls 4.5 kN (1000 lb) a reasonable average.",
                unit="kN",
                symbol="W_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "structure_category",
                "Structure category of Table 1-1, for the impact.",
                kind="choice",
                choices=tuple(IMPORTANCE),
                default="II",
                default_reason="Ordinary structure.",
            ),
            Param(
                "depth_coefficient",
                "Depth coefficient of the commentary: 1.0 in a floodway, V zone or more than 1.5 m of water, less in shallow water.",
                symbol="C_D",
                default=1.0,
                default_reason="Deep water or floodway.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "blockage_coefficient",
                "Blockage coefficient of the commentary: 1.0 without upstream screening.",
                symbol="C_B",
                default=1.0,
                default_reason="No screening.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "response_ratio",
                "Response ratio for a half-sine impulse, from the ratio of impact duration to natural period (Table C5-6).",
                symbol="R_max",
                default=1.8,
                default_reason="Largest value of the table.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "impact_duration",
                "Time from first contact to the largest force.",
                unit="s",
                symbol="Δt",
                default=0.03,
                default_reason="Recommended in the commentary.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("total_force", "Horizontal force of still and moving water.", "kN", "F"),
            Output("hydrostatic_force", "Hydrostatic part.", "kN", "F_s"),
            Output("hydrodynamic_force", "Part from the speed of the water.", "kN", "F_h"),
            Output("surcharge_depth", "Equivalent surcharge depth.", "m", "d_h"),
            Output("design_depth", "Design depth.", "m", "d"),
            Output("base_pressure", "Pressure at the ground.", "kPa", "p_b"),
            Output("base_moment", "Moment of the water forces about the ground.", "kN*m", "M_b"),
            Output("impact_force", "Impact force of the debris.", "kN", "F_i"),
        ),
        formulas=(
            "d = d_f + 0.30 m for surfaces exposed to free water",
            "d_h = a V²/(2 g)",
            "F_s = ½ γ_w d² b, F_h = γ_w d_h d b, F = F_s + F_h",
            "p_b = γ_w (d + d_h), M_b = F_s d/3 + F_h d/2",
            "F_i = π W_d V C_I C_O C_D C_B R_max/(2 g Δt), C_O = 0.8, C_I = 0.6, 1.0, 1.2, 1.3 for categories I to IV",
        ),
        assumptions=(
            "The space behind the wall is dry. The pressure of the surcharge depth is the same over the whole depth.",
            "The debris moves at the speed of the water.",
        ),
        limitations=(
            "The debris equation is commentary, not a requirement; its coefficients are called interim there.",
            "Waves (mechanical/L-9204), scour, uplift and saturated soil are not included.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "5.3.3.2, 5.3.3.3, C5.3.3.5, Eq. 5-1 and C5-3, Tables C5-3 to C5-6",
                "Hydrostatic and hydrodynamic loads and the debris impact of the commentary.",
            ),
        ),
        related=(
            "mechanical/L-9204",
            "mechanical/L-9205",
        ),
        formula=_formula,
    )
)
