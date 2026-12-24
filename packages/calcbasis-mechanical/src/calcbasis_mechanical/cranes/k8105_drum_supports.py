"""mechanical/K-8105 — supports of a rope drum."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-8105"


def _formula(v, ctx):
    span, first, last = v["support_distance"], v["first_place"], v["last_place"]
    if max(first, last) > span:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the rope leaves the drum beyond the right support.",
            hint="Measure both places from the left support.",
        )
    pull = v["rope_pull"]
    lean = math.radians(v["rope_angle"])
    weight = v["drum_mass"] * GRAVITY
    twin = v["ropes"] == "two"

    def shares(x):
        # part of one rope pull on the left and right support
        return (1.0, 1.0) if twin else (1.0 - x / span, x / span)

    ends = [shares(first), shares(last)]
    left, right = max(e[0] for e in ends) * pull, max(e[1] for e in ends) * pull
    worst = max(left, right)
    down, level = worst * math.cos(lean) + weight / 2.0, worst * math.sin(lean)
    if twin:
        bend = pull * max(min(first, span - first), min(last, span - last))
    else:
        low, high = min(first, last), max(first, last)
        middle = min(max(span / 2.0, low), high)
        bend = pull * middle * (span - middle) / span
    result = {
        "left_rope_force": left,
        "right_rope_force": right,
        "down_force": down,
        "level_force": level,
        "support_force": math.hypot(down, level),
        "drum_moment": bend,
        "drum_torque": pull * (2.0 if twin else 1.0) * v["drum_diameter"] / 2000.0,
        "foot_moment": level * v["bearing_height"] / 1000.0,
    }
    if v["foot_length"] is not None:
        off = result["foot_moment"] / down if down > 0.0 else math.inf
        result["foot_offset"] = off * 1000.0
        if off * 1000.0 > v["foot_length"] / 2.0:
            ctx.warn("foot_tips", "The force passes outside the foot, so its bolts have to pull.")
    if v["foot_modulus"] is not None and v["foot_area"] is not None:
        result["foot_stress"] = down * 10.0 / v["foot_area"] + result["foot_moment"] * 1000.0 / v["foot_modulus"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Rope drum supports: loads as the rope moves along the drum",
        version="1.0.0",
        summary="Largest load on the two supports of a rope drum with one or two ropes while the rope runs from one end to the other, with drum moment, torque and the stress at the foot of the support.",
        keywords=(
            "rope drum bearing support reaction",
            "hoist drum pedestal load",
            "winch drum support bracket stress",
            "卷筒 支座 反力",
            "卷筒 轴承座 受力",
            "起升卷筒 支架 强度",
        ),
        inputs=(
            positive("rope_pull", "Largest pull of one rope.", "kN", "S"),
            Param(
                "ropes",
                "One rope on the drum (one), or two ropes that move like mirror images (two).",
                kind="choice",
                choices=("one", "two"),
            ),
            positive("support_distance", "Distance between the two supports.", "m", "l"),
            Param(
                "first_place", "Rope from the left support with the drum empty.", unit="m", symbol="x_1", hard_min=0.0
            ),
            Param("last_place", "Rope from the left support with the drum full.", unit="m", symbol="x_2", hard_min=0.0),
            positive("drum_diameter", "Diameter of the drum up to the middle of the rope.", "mm", "D"),
            Param(
                "rope_angle",
                "Angle of the rope from the line straight down.",
                unit="deg",
                symbol="δ",
                default=0.0,
                default_reason="rope hangs straight down",
                hard_min=0.0,
                hard_max=90.0,
            ),
            optional_zero("drum_mass", "Mass of drum and rope.", "t", "m_d", "left out"),
            optional_zero(
                "bearing_height", "Drum axis above the foot of the support.", "mm", "h", "no moment at the foot"
            ),
            positive(
                "foot_length", "Length of the foot in the direction of the level force.", "mm", "b", required=False
            ),
            positive("foot_area", "Area of the support just above its foot.", "cm**2", "A", required=False),
            positive("foot_modulus", "Section modulus there.", "cm**3", "W", required=False),
        ),
        outputs=(
            Output("left_rope_force", "Largest rope force on the left support.", "kN", "S_l"),
            Output("right_rope_force", "Largest rope force on the right support.", "kN", "S_r"),
            Output("down_force", "Force down on the more loaded support.", "kN", "V"),
            Output("level_force", "Level force on this support.", "kN", "H"),
            Output("support_force", "Both together.", "kN", "R"),
            Output("drum_moment", "Largest bending moment of the drum from the rope.", "kN*m", "M_d"),
            Output("drum_torque", "Torque that the gearbox gives to the drum.", "kN*m", "T"),
            Output("foot_moment", "Moment at the foot of the support.", "kN*m", "M_f"),
            Output("foot_stress", "Largest stress above the foot.", "MPa", "σ"),
            Output("foot_offset", "Where the force meets the foot, from its middle.", "mm", "e"),
        ),
        formulas=(
            "One rope: S_l = S·(1 − x/l), S_r = S·x/l, with x = x_1 or x_2, larger value counts",
            "Two ropes: S_l = S_r = S",
            "S_m = max(S_l, S_r), V = S_m·cos δ + m_d·g/2, H = S_m·sin δ, R = √(V² + H²)",
            "One rope: M_d = max S·x·(l − x)/l between x_1 and x_2, two ropes: M_d = max S·min(x, l − x)",
            "T = z·S·D/2 with z = 1 or 2 ropes",
            "M_f = H·h, σ = V/A + M_f/W, e = M_f/V",
        ),
        assumptions=(
            "The drum turns freely in both supports, and its mass lies in the middle.",
            "The rope leaves the drum downward. The angle is the same at both ends of its way.",
        ),
        limitations=(
            "If the gearbox shaft carries one end of the drum, this end force goes into the gearbox.",
            "Add the dynamic factor of the hoist to the rope pull.",
            "The drum shell, its shaft and the bearings have their own checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/M-6407", "mechanical/M-6403", "mechanical/K-3305", "mechanical/K-8106"),
        formula=_formula,
    )
)
