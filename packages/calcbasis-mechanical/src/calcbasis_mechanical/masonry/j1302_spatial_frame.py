"""mechanical/J-1302 — moments in the walls of a single-storey rigid-elastic building under wind (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003, on_line, scope_error

CALC_ID = "mechanical/J-1302"


_SPACE = {  # Table 4.2.4: first distance of the cross walls in m, then a factor every 4 m
    "1": (32.0, (0.33, 0.39, 0.45, 0.50, 0.55, 0.60, 0.64, 0.68, 0.71, 0.74, 0.77)),
    "2": (20.0, (0.35, 0.45, 0.54, 0.61, 0.68, 0.73, 0.78, 0.82)),
    "3": (16.0, (0.37, 0.49, 0.60, 0.68, 0.75, 0.81)),
}


def _formula(v, ctx):
    first, factors = _SPACE[v["roof"]]
    last, spacing, height = first + 4.0 * (len(factors) - 1), v["wall_spacing"], v["height"]
    if spacing < first * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID,
            f"cross walls less than {first:g} m apart make the building rigid.",
            "Take the walls as propped at the roof (mechanical/J-1301).",
        )
    if spacing > last * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"cross walls more than {last:g} m apart give no help: the scheme is elastic.",
            "Calculate a frame that sways freely (mechanical/J-1301).",
        )
    factor = on_line([(first + 4.0 * i, value) for i, value in enumerate(factors)], spacing)
    reaction = v["top_force"] + 0.375 * (v["wind_pressure"] + v["wind_suction"]) * height
    share = 1.0 / (1.0 + v["stiffness_ratio"])
    windward, leeward = v["wind_pressure"] * height**2 / 8.0, v["wind_suction"] * height**2 / 8.0
    return {
        "factor": factor,
        "windward_moment": windward + factor * reaction * height * share,
        "leeward_moment": leeward + factor * reaction * height * (1.0 - share),
        "prop_reaction": reaction,
        "sway_force": factor * reaction,
        "roof_force": (1.0 - factor) * reaction,
        "elastic_windward_moment": windward + reaction * height * share,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Moments in the walls of a single-storey rigid-elastic building under wind (GB 50003)",
        version="1.0.0",
        summary="Factor η for the help of the cross walls, and the moments that wind causes at the foot of both long walls of a single-storey masonry building of the rigid-elastic scheme.",
        keywords=(
            "rigid-elastic scheme",
            "spatial action factor",
            "cross walls",
            "wind",
            "portal frame",
            "刚弹性方案",
            "空间性能影响系数",
            "横墙间距",
            "排架",
            "风荷载",
            "弹性方案",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param(
                "roof",
                "Class of the roof, Table 4.2.1. 1: cast or fully joined precast concrete without purlins. 2: precast concrete with purlins, light steel, or timber with close boarding. 3: tiles on timber, or light roofs.",
                kind="choice",
                choices=("1", "2", "3"),
            ),
            Param(
                "wall_spacing",
                "Distance s between the cross walls.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height H from the fixed foot to the roof.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wind_pressure",
                "Line load on the windward wall of one bay, towards the building.",
                unit="kN/m",
                symbol="q_1",
                hard_min=0.0,
            ),
            Param(
                "wind_suction",
                "Line load on the leeward wall of one bay, away from the building.",
                unit="kN/m",
                symbol="q_2",
                hard_min=0.0,
            ),
            Param(
                "top_force",
                "Wind on the roof of one bay, at the top of the walls.",
                unit="kN",
                symbol="W",
                required=False,
                default=0.0,
                default_reason="no wind on the roof",
                hard_min=0.0,
            ),
            Param(
                "stiffness_ratio",
                "Bending stiffness of the leeward wall over that of the windward wall.",
                symbol="r_I",
                required=False,
                default=1.0,
                default_reason="walls alike",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("factor", "Spatial action factor.", "1", "η"),
            Output("windward_moment", "Moment at the foot of the windward wall.", "kN*m", "M_A"),
            Output("leeward_moment", "Moment at the foot of the leeward wall.", "kN*m", "M_B"),
            Output("prop_reaction", "Reaction of the prop at the roof, when the frame cannot sway.", "kN", "R"),
            Output("sway_force", "Part of the reaction that the frame carries itself.", "kN", "R_s"),
            Output("roof_force", "Part that the roof carries to the cross walls.", "kN", "R_w"),
            Output(
                "elastic_windward_moment",
                "Windward moment without any help of the cross walls, for comparison.",
                "kN*m",
                "M_Ae",
            ),
        ),
        formulas=(
            "R = W + 3/8·(q_1 + q_2)·H",
            "M_A = q_1·H²/8 + η·R·H/(1 + r_I)",
            "M_B = q_2·H²/8 + η·R·H·r_I/(1 + r_I)",
            "η from Table 4.2.4: class of the roof and s",
            "R_s = η·R, R_w = (1 - η)·R",
        ),
        assumptions=(
            "The walls are fixed at the foot and hinged to a stiff roof beam.",
            "Both walls have the same height and the same section over it.",
            "Between the printed distances the factor follows a straight line.",
        ),
        limitations=(
            SCOPE,
            "The cross walls must meet 4.2.2: at least 180 mm thick, openings at most half of the section, and at least as long as they are high.",
            "For wind from the other side exchange the two loads.",
            "Enter design loads for design moments. Moments of the roof load are not included.",
        ),
        sources=(
            gb50003(
                "4.2.1 to 4.2.4, Appendix C",
                "Table 4.2.4 and the two steps of C.0.1: props at the roof, then their reaction times η.",
            ),
        ),
        related=(
            "mechanical/J-1301",
            "mechanical/J-1303",
            "mechanical/J-1306",
            "mechanical/J-2001",
        ),
        formula=_formula,
    )
)
