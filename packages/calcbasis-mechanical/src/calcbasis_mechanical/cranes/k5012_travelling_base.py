"""mechanical/K-5012 — travelling base of a tower crane on rails."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5012"


def _formula(v, ctx):
    base, gauge, angle = v["wheel_base"], v["gauge"], math.radians(v["jib_angle"])
    total = v["vertical_load"] + v["ballast_mass"] * GRAVITY
    along = v["moment"] * math.cos(angle) / (2.0 * base)
    side = v["moment"] * math.sin(angle) / (2.0 * gauge)
    corners = [total / 4.0 + i * along + j * side for i, j in ((1, 1), (1, -1), (-1, 1), (-1, -1))]
    lifted = corners[3] < 0.0
    if lifted:  # the corner behind the jib is free, three corners are left
        second = total / 2.0 - 2.0 * side
        third = total / 2.0 - 2.0 * along
        if min(second, third) < 0.0:
            raise CalcError("out_of_scope", f"{CALC_ID}: the crane falls over.", hint="Add ballast or widen the base.")
        corners = [total - second - third, second, third, 0.0]
        ctx.warn("corner_lifts", "One corner lifts off the rail. The crane stands on three corners.")
    reach = v["moment"] * math.hypot(1.0 / base, 1.0 / gauge)
    most = max(total / 4.0 + reach / 2.0, reach)  # the second value once the corner behind the jib is free
    turned = math.atan2(base, gauge)
    if total / 2.0 < v["moment"] * max(math.sin(turned) / gauge, math.cos(turned) / base):
        most = None
    if v["moment"] > 0.0 and total * min(base, gauge) < 2.0 * v["moment"] * (1.0 - 1e-9):
        ctx.warn("falls_when_turned", "The crane falls over when the jib turns to the narrow side of the base.")
    out = {
        "total_load": total,
        "corner_front": corners[0],
        "corner_side": corners[1],
        "corner_other": corners[2],
        "corner_back": corners[3],
        "wheel_load": max(corners) / v["wheels"],
        "worst_angle": math.degrees(turned),
        "arm_moment": max(corners) * v["arm_length"],
    }
    if most is not None:
        out["worst_corner"] = most
    if v["moment"] > 0.0:
        out["safety"] = total * min(base, gauge) / (2.0 * v["moment"])
    if v["arm_modulus"] is not None:
        out["arm_stress"] = out["arm_moment"] / v["arm_modulus"] * 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Travelling base of a tower crane",
        version="1.0.1",
        summary="Corner and wheel loads of a tower crane that travels on rails, for any direction of the jib, also when one corner lifts, with the worst direction and the bending of the arms to the bogies.",
        keywords=(
            "rail mounted tower crane wheel load",
            "tower crane undercarriage corner loads",
            "travelling tower crane base ballast",
            "tower crane corner lifts off rail",
            "行走式 塔机 底架 轮压",
            "轨道式 塔式起重机 台车 载荷",
            "塔机 底架 四角 支反力",
            "塔机 行走 底架 压重",
        ),
        inputs=(
            positive("wheel_base", "Distance of the bogies along the rails.", "m", "a"),
            positive("gauge", "Distance of the rails.", "m", "b"),
            positive("vertical_load", "Weight of crane and load without the ballast on the base.", "kN", "V"),
            optional_zero(
                "ballast_mass", "Mass of base and ballast, even on all corners.", "t", "m_b", "no ballast given"
            ),
            Param(
                "moment",
                "Moment of the tower at the height of the rails, load less counterweight, with wind.",
                unit="kN*m",
                symbol="M",
                required=True,
                hard_min=0.0,
            ),
            Param(
                "jib_angle",
                "Angle of the jib to the rails.",
                unit="deg",
                symbol="θ",
                required=True,
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "wheels",
                "Number of wheels at each corner.",
                unit="1",
                symbol="n",
                required=True,
                whole=True,
                hard_min=1,
                hard_max=16,
            ),
            optional_zero(
                "arm_length", "Length of the free arm from the frame to the bogie.", "m", "c", "bogies below the frame"
            ),
            positive("arm_modulus", "Section modulus of the arm.", "cm**3", "W", required=False),
        ),
        outputs=(
            Output("total_load", "Weight on the rails.", "kN", "Q"),
            Output("corner_front", "Load on the corner below the jib.", "kN", "R_1"),
            Output("corner_side", "Load on the other corner in front along the rails.", "kN", "R_2"),
            Output("corner_other", "Load on the other corner on the side of the jib.", "kN", "R_3"),
            Output("corner_back", "Load on the corner behind the jib.", "kN", "R_4"),
            Output("wheel_load", "Largest wheel load.", "kN", "F"),
            Output(
                "worst_corner",
                "Largest corner load of all directions. Left out if the crane falls over in the direction of worst_angle.",
                "kN",
                "R_max",
            ),
            Output("worst_angle", "Direction of the jib for this load.", "deg", "θ_w"),
            Output("safety", "Weight moment over the tower moment, at the narrow side.", "1", "ν"),
            Output("arm_moment", "Bending moment of the most loaded arm.", "kN*m", "M_c"),
            Output("arm_stress", "Bending stress of this arm.", "MPa", "σ"),
        ),
        formulas=(
            "Q = V + m_b·g",
            "R_1 = Q/4 + M·cos θ/(2·a) + M·sin θ/(2·b)",
            "R_2 = Q/4 + M·cos θ/(2·a) − M·sin θ/(2·b), R_3 = Q/4 − M·cos θ/(2·a) + M·sin θ/(2·b)",
            "R_4 = Q/4 − M·cos θ/(2·a) − M·sin θ/(2·b)",
            "R_4 < 0: R_4 = 0, R_2 = Q/2 − M·sin θ/b, R_3 = Q/2 − M·cos θ/a, R_1 = Q − R_2 − R_3",
            "R_max = max(Q/4 + r/2, r), r = M·√(1/a² + 1/b²), tan θ_w = a/b",
            "F = max(R_i)/n, ν = Q·min(a, b)/(2·M)",
            "M_c = max(R_i)·c, σ = M_c/W",
        ),
        assumptions=(
            "The base is stiff and the track is level.",
            "The centre of the ballast is at the middle of the base.",
            "A bogie shares the load evenly between its wheels.",
        ),
        limitations=(
            "A crane at work should stand on all four corners. The code of your country asks for a margin against overturning that is well above 1.",
            "An uneven track moves load from one diagonal to the other.",
            "Side forces from skewing, slewing and wind on the wheels are not included.",
            "Out of service, the crane must be held by rail clamps or ties. That is a different check.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-5011",
            "mechanical/K-7001",
            "mechanical/K-3306",
            "mechanical/K-7208",
        ),
        formula=_formula,
    )
)
