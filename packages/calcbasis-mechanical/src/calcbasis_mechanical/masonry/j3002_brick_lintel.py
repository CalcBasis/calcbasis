"""mechanical/J-3002 — brick lintels: flat arch and reinforced brick (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003, missing, scope_error, wrong

CALC_ID = "mechanical/J-3002"


LONGEST = {"flat_arch": 1.2, "reinforced": 1.5}


def _formula(v, ctx):
    kind, width = v["lintel"], v["wall_thickness"]
    if v["clear_span"] > LONGEST[kind] * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, f"this lintel spans at most {LONGEST[kind]:g} m.", "Use a concrete lintel for wider openings."
        )
    height = 1000.0 * v["wall_height"]
    if v["floor_load"] == "no":
        height = min(height, 1000.0 * v["clear_span"] / 3.0)
    if kind == "flat_arch":
        if v["bending_strength"] is None:
            raise missing(CALC_ID, "a flat arch needs bending_strength.", "Take it from mechanical/J-1005.")
        moment = v["bending_strength"] * width * height**2 / 6.0 / 1e6
    else:
        if v["bar_area"] is None:
            raise missing(CALC_ID, "a reinforced lintel needs bar_area.", "Give the area of all bars in the layer.")
        depth = height - v["cover_distance"]
        if depth <= 0.0:
            raise wrong(CALC_ID, "the bars lie above the masonry that counts.", "Check wall_height and cover_distance.")
        moment = 0.85 * depth * v["bar_strength"] * v["bar_area"] / 1e6
    arm = 2.0 * height / 3.0
    shear = v["shear_strength"] * width * arm / 1000.0
    out = {
        "moment_capacity": moment,
        "shear_capacity": shear,
        "section_height": height,
        "lever_arm": arm,
        "moment_utilization": v["moment"] / moment,
        "shear_utilization": v["shear_force"] / shear,
    }
    out["utilization"] = max(out["moment_utilization"], out["shear_utilization"])
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The moment or the shear force is above what the lintel carries.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Brick lintels: flat arch and reinforced brick (GB 50003)",
        version="1.0.0",
        summary="Moment and shear force that a flat arch of bricks or a brick lintel with bars in its lowest bed joint can carry.",
        keywords=(
            "brick lintel",
            "flat arch",
            "jack arch",
            "soldier course",
            "reinforced brick lintel",
            "钢筋砖过梁",
            "砖砌平拱",
            "过梁承载力",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "lintel",
                "flat_arch: bricks on edge without bars. reinforced: bars in a layer of mortar below the lowest course.",
                kind="choice",
                choices=("flat_arch", "reinforced"),
            ),
            Param(
                "clear_span",
                "Clear width of the opening.",
                unit="m",
                symbol="l_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_height",
                "Height of the masonry between the opening and the floor above it, or up to the top of the wall.",
                unit="m",
                symbol="h_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Design moment at midspan, for example from mechanical/J-3001.",
                unit="kN*m",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("shear_force", "Design shear force.", unit="kN", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wall_thickness", "Thickness of the wall.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "shear_strength",
                "Design shear strength of the masonry (mechanical/J-1005).",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Design bending strength of the masonry through its toothed joints (mechanical/J-1005). Needed for a flat arch.",
                unit="MPa",
                symbol="f_tm",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_load",
                "yes: the floor above loads the lintel, so the whole height below it counts.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="the masonry arches below the floor",
            ),
            Param(
                "bar_area",
                "Area of the bars. Needed for reinforced.",
                unit="mm**2",
                symbol="A_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_strength",
                "Design strength of the bars.",
                unit="MPa",
                symbol="f_y",
                required=False,
                default=270.0,
                default_reason="HPB300 bars",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cover_distance",
                "Distance from the lower face to the middle of the bars.",
                unit="mm",
                symbol="a_s",
                required=False,
                default=20.0,
                default_reason="bars in a mortar layer of 30 to 40 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("moment_capacity", "Moment that the lintel carries.", "kN*m", "M_u"),
            Output("shear_capacity", "Shear force that the lintel carries.", "kN", "V_u"),
            Output("utilization", "Larger of moment and shear force over what the lintel carries.", "1", "u"),
            Output("section_height", "Height of the section that counts.", "mm", "h"),
            Output("lever_arm", "Lever arm for shear.", "mm", "z"),
            Output("moment_utilization", "Moment over the capacity.", "1", "u_M"),
            Output("shear_utilization", "Shear force over the capacity.", "1", "u_V"),
        ),
        formulas=(
            "h = min(h_w, l_n/3); h = h_w if the floor loads the lintel",
            "flat arch: M ≤ M_u = f_tm·b·h²/6",
            "reinforced: M ≤ M_u = 0.85·h_0·f_y·A_s, h_0 = h − a_s",
            "V ≤ V_u = f_v·b·z, z = 2·h/3",
            "l_n ≤ 1.2 m (flat arch), 1.5 m (reinforced)",
        ),
        assumptions=(
            "The limit l_n/3 for the height is used for the flat arch too.",
            "The wall beside the opening is wide enough to take the thrust of the arch.",
        ),
        limitations=(
            SCOPE,
            "Not where there is strong vibration or uneven settlement: use a concrete lintel there.",
            "Detailing is not checked: mortar of at least M5, bars of at least 5 mm at most 120 mm apart that reach 240 mm into the wall, a mortar layer of 30 mm, and an arch at least 240 mm high.",
        ),
        sources=(
            gb50003(
                "5.4.1, 5.4.2, 7.2.1, 7.2.3, 7.2.4", "Eq. 7.2.3 for the bars, and bending and shear of plain masonry."
            ),
        ),
        related=(
            "mechanical/J-3001",
            "mechanical/J-1005",
            "mechanical/J-2202",
        ),
        formula=_formula,
    )
)
