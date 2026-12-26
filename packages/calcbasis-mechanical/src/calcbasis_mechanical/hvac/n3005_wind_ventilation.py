"""mechanical/N-3005 — natural ventilation by wind."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736, NBS_141, NPTEL_VENTILATION, missing, scope_error

CALC_ID = "mechanical/N-3005"


def _formula(v, ctx):
    first, second, wind = v["inlet_area"], v["outlet_area"], v["wind_speed"]
    small, large = min(first, second), max(first, second)
    factor = math.sqrt(2.0 / (1.0 + (small / large) ** 2))
    out = {"area_factor": factor}
    if v["method"] == "rule":
        constant = 0.55 if v["wind_direction"] == "perpendicular" else 0.30
        flow = constant * factor * small * wind
    else:
        if v["inlet_coefficient"] is None or v["outlet_coefficient"] is None:
            raise missing(CALC_ID, "this method needs both pressure coefficients.", "Give them or use the rule.")
        drop = v["inlet_coefficient"] - v["outlet_coefficient"]
        if drop <= 0.0:
            raise scope_error(CALC_ID, "the pressure at the inlet is not higher.", "Exchange the two sides.")
        out["wind_pressure"] = 0.5 * v["density"] * wind**2 * drop
        flow = v["discharge"] * factor * small / math.sqrt(2.0) * wind * math.sqrt(drop)
    out |= {"volume_flow": 3600.0 * flow, "inlet_velocity": flow / first}
    if v["volume"] is not None:
        out["air_changes"] = 3600.0 * flow / v["volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cross ventilation by wind: air flow through openings",
        version="1.0.0",
        summary=(
            "Air flow through the windows of a room or building by wind, from the simple rule with one constant "
            "for the direction of the wind, or from the pressure coefficients of the two sides."
        ),
        keywords=(
            "cross ventilation",
            "wind driven ventilation",
            "window air flow by wind",
            "pressure coefficient ventilation",
            "natural ventilation wind",
            "风压通风",
            "穿堂风",
            "自然通风量",
            "风压系数",
            "开窗通风量",
        ),
        inputs=(
            Param(
                "inlet_area",
                "Free area of the openings on the windward side.",
                unit="m**2",
                symbol="A_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_area",
                "Free area of the openings on the other side.",
                unit="m**2",
                symbol="A_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wind_speed",
                "Speed of the wind at the height of the openings.",
                unit="m/s",
                symbol="V_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "method",
                "rule: constant for the direction of the wind. pressure: pressure coefficients of both sides.",
                kind="choice",
                choices=("rule", "pressure"),
                default="rule",
                default_reason="needs no pressure coefficients",
            ),
            Param(
                "wind_direction",
                "For the rule. perpendicular: wind square to the inlet side. oblique: wind at an angle of about 45°.",
                kind="choice",
                choices=("perpendicular", "oblique"),
                default="perpendicular",
                default_reason="wind square to the windows",
            ),
            Param(
                "inlet_coefficient",
                "Pressure coefficient at the inlet side.",
                symbol="C_p1",
                hard_min=-3.0,
                hard_max=1.5,
                required=False,
            ),
            Param(
                "outlet_coefficient",
                "Pressure coefficient at the outlet side, mostly negative.",
                symbol="C_p2",
                hard_min=-3.0,
                hard_max=1.5,
                required=False,
            ),
            Param(
                "discharge",
                "Flow coefficient of the openings.",
                symbol="C_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.4,
                soft_max=0.8,
                range_reason="0.6 to 0.7 for most openings, less with screens or louvres",
                default=0.65,
                default_reason="NBS Handbook 141 gives 0.6 to 0.7",
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "volume",
                "Volume of the room, for the air changes.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("volume_flow", "Air flow.", "m**3/h", "L_w"),
            Output(
                "area_factor",
                "Gain by the larger of the two openings, against two openings of the smaller size.",
                "1",
                "R_a",
            ),
            Output("inlet_velocity", "Mean velocity in the inlet.", "m/s", "v_1"),
            Output("wind_pressure", "Pressure difference between the two sides.", "Pa", "Δp_w"),
            Output("air_changes", "Air changes per hour.", "1/h", "n_a"),
        ),
        formulas=(
            "R_a = √{2/[1 + (A_s/A_g)²]}, A_s = min(A_1, A_2), A_g = max(A_1, A_2)",
            "L_w = 3600·C·R_a·A_s·V_w, C = 0.55 (perpendicular), 0.30 (oblique)",
            "Δp_w = (C_p1 − C_p2)·ρ·V_w²/2",
            "L_w = 3600·C_d·A_1·A_2/√(A_1² + A_2²)·√(2·Δp_w/ρ)",
            "v_1 = L_w/(3600·A_1), n_a = L_w/V_r",
        ),
        assumptions=(
            "The air passes through the room without other resistance.",
            (
                "The factor for unequal openings follows from two openings in series; the source gives its range as "
                "1.0 to about 1.38."
            ),
        ),
        limitations=(
            "Wind changes all the time. For design the source takes half of the mean wind speed in summer.",
            (
                "Weather stations measure at 10 m above open ground. Between houses and near the ground the wind is "
                "much weaker."
            ),
            "Insect screens and part-open windows cut the free area. One opening alone gives far less.",
        ),
        sources=(
            NPTEL_VENTILATION,
            GB_50736,
            NBS_141,
        ),
        related=(
            "mechanical/N-3004",
            "mechanical/N-3006",
        ),
        formula=_formula,
    )
)
