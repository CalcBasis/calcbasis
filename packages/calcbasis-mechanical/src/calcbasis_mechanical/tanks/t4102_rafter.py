"""mechanical/T-4102 — rafter of a supported cone roof (API 650, 5.10.4.3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._beam import AISC_F2, BEAM_FORMULA, MASS, SECTION, SLENDER, allowable_moment
from ._common import GRAVITY, OTHER_EDITIONS, api650, optional_zero, positive

CALC_ID = "mechanical/T-4102"
DEEPEST = 375.0  # mm


def _simple_beam(constant: float, slope: float, length: float) -> tuple[float, float, float]:
    """Inner and outer reaction and the largest moment under the load constant + slope·x."""
    inner = constant * length / 2.0 + slope * length**2 / 6.0
    outer = constant * length / 2.0 + slope * length**2 / 3.0
    x = 2.0 * inner / (constant + math.sqrt(constant**2 + 2.0 * slope * inner))
    return inner, outer, inner * x - constant * x**2 / 2.0 - slope * x**3 / 6.0


def _formula(v, ctx):
    r1, r2 = v["inner_radius"], v["outer_radius"]
    if r1 >= r2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the inner end of the rafter lies outside the outer end.",
            hint="Both radii are measured from the centre of the tank.",
        )
    length, spread = r2 - r1, 2.0 * math.pi / v["rafters"]
    own = v["beam_mass"] * GRAVITY / 1000.0
    dead, total = v["plate_pressure"], v["plate_pressure"] + v["added_pressure"]
    _, _, dead_moment = _simple_beam(dead * spread * r1 + own, dead * spread, length)
    inner, outer, moment = _simple_beam(total * spread * r1 + own, total * spread, length)
    unbraced = length if v["unbraced_length"] is None else v["unbraced_length"]
    free = allowable_moment(CALC_ID, v, unbraced)
    held = v["plate_support"] == "yes"
    if held and v["flange_centre_distance"] >= DEEPEST:
        ctx.warn("too_deep_for_support", "The plates do not count as side support for rafters deeper than 375 mm.")
        held = False
    full = allowable_moment(CALC_ID, v, 0.0) if held else free
    use = 100.0 * max(moment / full, dead_moment / free)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("rafter_overloaded", "The rafter is too weak in bending.")
    if unbraced * 1000.0 / v["radius_of_gyration_y"] > SLENDER:
        ctx.warn("slender_member", "L_b/r_y is above 300, the limit of API 650, 5.10.3.3. Brace the rafter.")
    return {
        "utilization": use,
        "moment": moment,
        "allowable_moment": full,
        "dead_moment": dead_moment,
        "allowable_dead_moment": free,
        "inner_reaction": inner,
        "outer_reaction": outer,
        "outer_spacing": spread * r2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 rafter of a supported cone roof",
        version="1.0.0",
        summary="Bending moment, end reactions and strength of a rafter under the roof plates of a supported cone roof, with the side support rules of API 650, 5.10.4.3 and the bending strength of AISC 360.",
        keywords=(
            "tank roof rafter design",
            "API 650 rafter bending",
            "supported cone roof rafter",
            "rafter lateral support roof plate",
            "椽子设计",
            "储罐椽子强度",
            "支承式锥顶椽子",
        ),
        inputs=(
            Param(
                "inner_radius",
                "Distance of the inner end of the rafter from the tank centre.",
                unit="m",
                symbol="r_1",
                hard_min=0.0,
            ),
            positive("outer_radius", "Distance of the outer end from the tank centre.", "m", "r_2"),
            positive("rafters", "Number of rafters in this ring.", None, "n", whole=True, hard_max=2000.0),
            positive("plate_pressure", "Weight of the roof plates for each square metre.", "kPa", "p_d"),
            optional_zero(
                "added_pressure",
                "All other roof load: live load or snow, vacuum, insulation.",
                "kPa",
                "p_a",
                "only the dead load is checked",
            ),
            MASS,
            Param(
                "plate_support",
                "Roof plates lie on the rafter and hold its top flange by friction under the added load. Not for trusses, rafters deeper than 375 mm or a slope above 1:6.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="allowed by API 650, 5.10.4.3 for the usual rafter",
            ),
            positive(
                "unbraced_length",
                "Distance of the side braces of the rafter. The full length if not given.",
                "m",
                "L_b",
                required=False,
            ),
            *SECTION,
        ),
        outputs=(
            Output("utilization", "Largest moment over allowable moment.", "percent", "η"),
            Output("moment", "Largest moment under the full load.", "kN*m", "M"),
            Output("allowable_moment", "Allowable moment under the full load.", "kN*m", "M_a"),
            Output("dead_moment", "Largest moment from plates and rafter alone.", "kN*m", "M_d"),
            Output("allowable_dead_moment", "Allowable moment without help from the plates.", "kN*m", "M_a,d"),
            Output("inner_reaction", "Force on the support at the inner end.", "kN", "R_1"),
            Output("outer_reaction", "Force on the support at the outer end.", "kN", "R_2"),
            Output("outer_spacing", "Distance of the rafters at the outer end.", "m", "b"),
        ),
        formulas=(
            "q(x) = q_1 + k·x, k = 2·π·(p_d + p_a)/n, q_1 = k·r_1 + m_b·g, L = r_2 − r_1",
            "R_1 = q_1·L/2 + k·L²/6, R_2 = q_1·L/2 + k·L²/3, b = 2·π·r_2/n",
            "M = R_1·x − q_1·x²/2 − k·x³/6 at x = 2·R_1/(q_1 + √(q_1² + 2·k·R_1)); M_d in the same way with p_a = 0",
            BEAM_FORMULA,
            "η = max(M/M_a, M_d/M_a,d); M_a,d with L_b, M_a with L_b = 0 where the plates hold the rafter",
        ),
        assumptions=(
            "The rafter is a simple beam. The small roof slope is ignored, so all loads act on the plan area.",
            "Compact, doubly symmetric I section. The moment is taken as constant between braces (C_b = 1), on the safe side.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "API 650 refers to AISC 360 for the strength. Channels, trusses and sections with slender flanges need other rules.",
            "Shear, web crippling at the seats, bolts and deflection need their own check.",
            "Uneven snow has to be entered as the largest value on the rafter.",
        ),
        sources=(
            api650("5.10.3 and 5.10.4.3", "Allowable strength design by AISC 360, side support from the roof plates."),
            AISC_F2,
        ),
        related=("mechanical/T-4101", "mechanical/T-4103", "mechanical/G-3001", "mechanical/T-1006"),
        formula=_formula,
    )
)
