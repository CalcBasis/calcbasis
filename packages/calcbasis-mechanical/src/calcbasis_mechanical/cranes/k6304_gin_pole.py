"""mechanical/K-6304 — gin pole and shear legs."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6304"


def _formula(v, ctx):
    length, spread = v["pole_length"], v["leg_spread"]
    legs = 2 if v["legs"] == "two" else 1
    if legs == 1 and spread > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: one pole has no spread.",
            hint="Set leg_spread to zero, or choose two legs.",
        )
    if spread >= 2.0 * length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the feet are too far apart for these legs.",
            hint="leg_spread must be smaller than twice pole_length.",
        )
    lean, guy = math.radians(v["lean_angle"]), math.radians(v["guy_angle"])
    if lean + guy >= math.radians(89.0):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the guy is almost in line with the pole and cannot hold it.",
            hint="Use a flatter guy or lean the pole less. Both angles together must stay below 89°.",
        )
    plane = math.sqrt(length**2 - spread**2 / 4.0)
    half = math.asin(spread / (2.0 * length))
    head = v["load"] + v["pole_weight"] / 2.0
    press = head * math.cos(guy) / math.cos(lean + guy)
    pull = head * math.sin(lean) / math.cos(lean + guy)
    along = press + v["lead_line"]
    leg = along / (legs * math.cos(half))
    return {
        "pole_force": leg,
        "guy_force": pull,
        "hook_reach": plane * math.sin(lean),
        "head_height": plane * math.cos(lean),
        "kick": along * math.sin(lean),
        "foot_load": along * math.cos(lean) / legs + v["pole_weight"] / 2.0 / legs,
        "spread_force": along / legs * math.tan(half) if legs == 2 else 0.0,
        "anchor_uplift": pull * math.sin(guy),
        "anchor_pull": pull * math.cos(guy),
        "anchor_distance": plane * math.cos(lean) / math.tan(guy) - plane * math.sin(lean),
        "guy_length": plane * math.cos(lean) / math.sin(guy),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gin pole and shear legs: forces",
        version="1.0.0",
        summary="Compression in a leaning gin pole or in shear legs, pull in the back guy, and the forces at feet and anchor.",
        keywords=(
            "gin pole force",
            "shear legs compression",
            "back guy tension pole",
            "A-frame lifting guy anchor",
            "独脚桅杆 受力",
            "人字桅杆 缆风绳",
            "扒杆 吊装 压力",
        ),
        inputs=(
            Param("legs", "One pole, or two shear legs.", kind="choice", choices=("one", "two"), symbol="n"),
            positive("pole_length", "Length of the pole or of one leg.", "m", "L"),
            optional_zero("leg_spread", "Distance between the feet of two legs.", "m", "s", "one pole"),
            Param(
                "lean_angle",
                "Lean toward the load, from the vertical.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=80.0,
            ),
            Param(
                "guy_angle",
                "Angle between back guy and ground.",
                unit="deg",
                symbol="β",
                hard_min=5.0,
                hard_max=80.0,
            ),
            positive("load", "Load with its dynamic factor, plus tackle.", "kN", "P"),
            optional_zero("pole_weight", "Weight of the pole or of both legs.", "kN", "G", "not counted"),
            optional_zero(
                "lead_line",
                "Pull of the hoist rope that runs down along the pole.",
                "kN",
                "S",
                "no rope along the pole",
            ),
        ),
        outputs=(
            Output("pole_force", "Compression in the pole or in one leg.", "kN", "N"),
            Output("guy_force", "Pull in the back guy.", "kN", "T"),
            Output("hook_reach", "Distance from the feet to the hook.", "m", "r"),
            Output("head_height", "Height of the head.", "m", "H"),
            Output("kick", "Horizontal force at the feet, away from the load.", "kN", "K"),
            Output("foot_load", "Vertical force on one foot.", "kN", "V"),
            Output("spread_force", "Force that pushes each foot outward.", "kN", "H_s"),
            Output("anchor_uplift", "Vertical pull on the anchor.", "kN", "T_v"),
            Output("anchor_pull", "Horizontal pull on the anchor.", "kN", "T_h"),
            Output("anchor_distance", "Distance from the feet back to the anchor.", "m", "d"),
            Output("guy_length", "Length of the back guy.", "m", "l_g"),
        ),
        formulas=(
            "L_p = √(L² − s²/4), r = L_p·sin θ, H = L_p·cos θ",
            "P_h = P + G/2, T = P_h·sin θ/cos(θ + β)",
            "C = P_h·cos β/cos(θ + β) + S, N = C·L/(n·L_p)",
            "K = C·sin θ, V = (C·cos θ + G/2)/n, H_s = C·s/(4·L_p)",
            "T_v = T·sin β, T_h = T·cos β, d = H/tan β − r, l_g = H/sin β",
        ),
        assumptions=(
            "The back guy lies in the plane of load and pole and carries everything. The front and side guys are slack.",
            "The feet cannot slide, and the pole is pinned at its foot.",
        ),
        limitations=(
            "The buckling of the pole is a separate check. A pole also bends under its own weight.",
            "Two back guys at an angle to each other need more pull than one.",
            "One pole needs side guys. Pretension of all guys adds to the compression.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6301", "mechanical/K-4202"),
        formula=_formula,
    )
)
