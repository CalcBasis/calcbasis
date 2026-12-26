"""mechanical/J-8110 — imperfections of timber frames and arches (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, TIMBER_STATICS, en1995

CALC_ID = "mechanical/J-8110"


def _formula(v, ctx):
    lean = 0.005 * min(1.0, math.sqrt(5.0 / v["height"]))
    bow = 0.0025 * v["length"]
    return {
        "inclination": lean,
        "top_offset": 1000.0 * lean * v["height"],
        "bow": 1000.0 * bow,
        "sway_load": lean * v["sway_force"],
        "bow_load": 8.0 * v["axial_force"] * bow / v["length"] ** 2,
        "bow_moment": v["axial_force"] * bow,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Imperfections of timber frames and arches (Eurocode 5)",
        version="1.0.0",
        summary="Inclination of a frame and bow of a member or arch for a second order analysis, and the loads that replace them.",
        keywords=(
            "imperfection",
            "initial sway",
            "initial bow",
            "second order analysis",
            "frame",
            "arch",
            "初始缺陷",
            "初弯曲",
            "侧倾",
            "二阶分析",
            "木拱",
            "框架",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "height",
                "Height of the frame or length of the leaning member.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the member between nodes. For an arch the chord between the points of zero moment.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sway_force",
                "Sum of the vertical design forces on the leaning part.",
                unit="kN",
                symbol="P_d",
                required=False,
                default=0.0,
                default_reason="only the shape is wanted",
                hard_min=0.0,
            ),
            Param(
                "axial_force",
                "Design compression in the bowed member.",
                unit="kN",
                symbol="N_d",
                required=False,
                default=0.0,
                default_reason="only the shape is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("inclination", "Inclination to start from.", "rad", "φ"),
            Output("top_offset", "Offset of the top from it.", "mm", "u_0"),
            Output("bow", "Largest initial eccentricity of the member.", "mm", "e"),
            Output("sway_load", "Horizontal force at the top that acts like the inclination.", "kN", "H_φ"),
            Output("bow_load", "Even load across the member that acts like the bow.", "kN/m", "q_e"),
            Output("bow_moment", "First order moment from the bow.", "kN*m", "M_e"),
        ),
        formulas=(
            "φ = 0.005·min(1, √(5 m/h))",
            "u_0 = φ·h",
            "e = 0.0025·l",
            "H_φ = φ·P_d",
            "q_e = 8·N_d·e/l², M_e = N_d·e",
        ),
        assumptions=(
            "The inclination and the bow are least values, taken in the shape and direction that is worst for the load.",
        ),
        limitations=(
            EC5_SCOPE,
            "The loads that replace the shape are statics, not a rule of the code. The bow load needs two equal forces against it at the ends of the member.",
            "Analyse the structure with these shapes and with the stiffness E_mean/γ_M. Members checked that way need no buckling factor in the plane of the frame.",
        ),
        sources=(
            en1995("5.4.4", "Equations 5.1 and 5.2 and Figure 5.3."),
            TIMBER_STATICS,
        ),
        related=(
            "mechanical/J-6406",
            "mechanical/J-7216",
            "mechanical/J-8111",
        ),
        formula=_formula,
    )
)
