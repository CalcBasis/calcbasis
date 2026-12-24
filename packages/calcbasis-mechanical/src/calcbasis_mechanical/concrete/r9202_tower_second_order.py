"""mechanical/R-9202 — Tower shaft: sun, tilt and second order moment (GB 50342)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE_GRADE,
    SCOPE,
    modulus_of_concrete,
    statics,
)
from .r9201_tower_shaft_section import gb50342

CALC_ID = "mechanical/R-9202"
STEPS = 400


def tower_sway(v, factor):
    """Wind moment, extra moment and weight at the foot, and the movements of the top from wind, sun and all causes.

    Forces in N, lengths in mm. The shaft is cut into slices, and the extra moment is repeated until it stands still.
    """
    step = v["height"] * 1000.0 / STEPS
    modulus = modulus_of_concrete(v["concrete"]) * factor
    stiff, own, wind, warm = [], [], [], []
    for i in range(STEPS):
        part = (i + 0.5) / STEPS
        outer = v["base_diameter"] + (v["top_diameter"] - v["base_diameter"]) * part
        inner = outer - 2.0 * (v["base_wall"] + (v["top_wall"] - v["base_wall"]) * part)
        stiff.append(modulus * math.pi / 64.0 * (outer**4 - inner**4))
        own.append(v["unit_weight"] * 1e-6 * math.pi / 4.0 * (outer**2 - inner**2) * step)
        wind.append((v["base_wind"] + (v["top_wind"] - v["base_wind"]) * part) * step)
        warm.append(v["sun_difference"] * 1.0e-5 / outer)
    push, turn = v["top_force"] * 1000.0, 0.0
    bend = [0.0] * STEPS
    for i in reversed(range(STEPS)):
        bend[i] = (turn + push * step / 2.0 + wind[i] * step / 8.0) / stiff[i]
        turn += (push + wind[i] / 2.0) * step
        push += wind[i]

    def shape(curvature, lean):
        """Movements of the middle of each slice, and of the top."""
        slope, move, places = lean, 0.0, []
        for value in curvature:
            places.append(move + slope * step / 2.0 + value * step**2 / 8.0)
            move += slope * step + value * step**2 / 2.0
            slope += value * step
        return places, move

    lean = v["settlement_movement"] / (v["height"] * 1000.0) + v["building_lean"] / 1000.0
    mass = v["top_weight"] * 1000.0
    extra = [0.0] * STEPS
    for _ in range(200):
        places, top = shape([a + b + c / d for a, b, c, d in zip(bend, warm, extra, stiff, strict=True)], lean)
        weight, first, fresh = mass, mass * top, [0.0] * STEPS
        for i in reversed(range(STEPS)):
            fresh[i] = first - weight * places[i]
            weight += own[i]
            first += own[i] * places[i]
        if top > v["height"] * 200.0:
            return None
        if abs(fresh[0] - extra[0]) <= 1e-12 * abs(fresh[0]):
            return turn, first, weight, shape(bend, 0.0)[1], shape(warm, 0.0)[1], top
        extra = fresh
    return None


def _formula(v, ctx):
    if v["base_wall"] >= v["base_diameter"] / 2.0 or v["top_wall"] >= v["top_diameter"] / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall is thicker than the radius.",
            hint="Diameters and walls are both in mm.",
        )
    found = tower_sway(v, 0.85 if v["prestressed"] == "yes" else 0.65)
    if found is None:
        raise CalcError(
            "no_solution",
            f"{CALC_ID}: the shaft falls over under its own weight.",
            hint="It is too slender for this weight. Make it wider or thicker.",
        )
    turn, extra, weight, wind, sun, top = found
    result = {
        "wind_movement": wind,
        "sun_movement": sun,
        "lean_movement": v["settlement_movement"] + v["building_lean"] * v["height"],
        "total_movement": top,
        "weight": weight / 1000.0,
        "wind_moment": turn / 1e6,
        "extra_moment": extra / 1e6,
        "total_moment": (turn + extra) / 1e6,
    }
    if (v["period"] is None) != (v["dynamic_movement"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the acceleration needs period and dynamic_movement.",
            hint="Give both, or leave both out.",
        )
    if v["period"] is not None:
        result["acceleration"] = 4.0 * math.pi**2 / v["period"] ** 2 * v["dynamic_movement"] / 1000.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tower shaft: sun, tilt and second order moment (GB 50342)",
        version="1.0.0",
        summary="Sideways movement of a round concrete tower shaft from wind, from the sun on one side and from a tilted foundation, the extra moment of its weight, and the acceleration at the top, to GB 50342, 7.2.",
        keywords=(
            "tower",
            "television tower",
            "chimney",
            "second order",
            "P-delta",
            "sun",
            "temperature difference",
            "tilt",
            "acceleration",
            "GB 50342",
            "电视塔",
            "塔筒",
            "附加弯矩",
            "日照",
            "基础倾斜",
            "动风加速度",
        ),
        inputs=(
            CONCRETE_GRADE,
            Param(
                "prestressed",
                "yes: a prestressed shaft without cracks.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="ordinary reinforced concrete",
            ),
            positive("height", "Height of the shaft above the foundation.", "m", "H"),
            positive("base_diameter", "Outer diameter at the foot.", "mm", "d_1"),
            positive("top_diameter", "Outer diameter at the top.", "mm", "d_2"),
            positive("base_wall", "Wall at the foot.", "mm", "t_1"),
            positive("top_wall", "Wall at the top.", "mm", "t_2"),
            not_negative("top_weight", "Weight at the top, such as a tower head and mast.", "kN", "G_t"),
            Param(
                "unit_weight",
                "Unit weight of the concrete with its bars.",
                unit="kN/m**3",
                symbol="γ",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            not_negative("base_wind", "Wind load per metre of height at the foot.", "kN/m", "w_1"),
            not_negative("top_wind", "Wind load per metre of height at the top.", "kN/m", "w_2"),
            Param(
                "top_force",
                "Wind force on the tower head.",
                unit="kN",
                symbol="F_t",
                default=0.0,
                default_reason="no tower head",
                hard_min=0.0,
            ),
            Param(
                "sun_difference",
                "Difference of the mean wall temperature between the sunny and the shady side.",
                unit="K",
                symbol="Δt",
                default=15.0,
                default_reason="5.5.1",
                hard_min=0.0,
                hard_max=40.0,
            ),
            Param(
                "settlement_movement",
                "Movement of the top from uneven settlement of the foundation.",
                unit="mm",
                symbol="u_s",
                default=400.0,
                default_reason="5.5.2",
                hard_min=0.0,
            ),
            Param(
                "building_lean",
                "Lean of the axis from building tolerances.",
                unit="mm/m",
                symbol="i_b",
                default=1.0,
                default_reason="1/1000 to 5.5.4",
                hard_min=0.0,
                hard_max=10.0,
            ),
            positive("period", "Period of the mode of the tower to check.", "s", "T_j", False),
            positive(
                "dynamic_movement",
                "Movement at the height to check from the changing part of the wind in this mode.",
                "mm",
                "Y_j",
                False,
            ),
        ),
        outputs=(
            Output("wind_movement", "Movement of the top from the wind.", "mm", "u_w"),
            Output("sun_movement", "Movement of the top from the sun.", "mm", "u_t"),
            Output("lean_movement", "Movement of the top from settlement and tolerances.", "mm", "u_l"),
            Output("total_movement", "Movement of the top from all of them and the extra moment.", "mm", "u"),
            Output("weight", "Weight at the foot.", "kN", "G"),
            Output("wind_moment", "Moment of the wind at the foot.", "kN*m", "M_w"),
            Output("extra_moment", "Extra moment at the foot from the weight on the bent shaft.", "kN*m", "ΔM"),
            Output("total_moment", "Both together.", "kN*m", "M"),
            Output("acceleration", "Acceleration of the movement in the wind.", "m/s**2", "a"),
        ),
        formulas=(
            "B = 0.65·E_c·I, or 0.85·E_c·I for a prestressed shaft",
            "sun: curvature = 10⁻⁵·Δt/d(z), u_t = ∫(H − z)·10⁻⁵·Δt/d(z) dz",
            "u_w = ∫(H − z)·M_w(z)/B(z) dz",
            "u_l = u_s + i_b·H",
            "ΔM_i = ΣG_j·(Y_j − Y_i) over all weights above i",
            "u = u_w + u_t + u_l + ∫(H − z)·ΔM(z)/B(z) dz",
            "M = M_w + ΔM",
            "a = 4·π²/T_j²·Y_j",
        ),
        assumptions=(
            "The diameter, the wall and the wind load change in a straight line from the foot to the top.",
            "The page cuts the shaft into 400 slices and repeats the extra moment until it stands still.",
            "Wind, sun and lean all act to the same side.",
        ),
        limitations=(
            SCOPE,
            "Follows GB 50342-2003 for concrete television towers. No newer edition was found in December 2026; check before use.",
            "For the strength of the shaft use the design wind load. GB 50342 has other stiffness factors for the period and for earthquakes.",
            "Openings are left out. For the strength of a section with openings see the related page.",
            "The movement from the changing part of the wind comes from a dynamic analysis of the tower.",
        ),
        sources=(
            gb50342("5.5.1, 5.5.2, 5.5.4 and 7.2.1 to 7.2.5", "Sun, lean, stiffness, extra moment and acceleration."),
            statics,
        ),
        related=(
            "mechanical/R-9201",
            "mechanical/R-9501",
        ),
        formula=_formula,
    )
)
