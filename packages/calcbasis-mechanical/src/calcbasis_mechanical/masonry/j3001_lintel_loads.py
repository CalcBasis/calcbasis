"""mechanical/J-3001 — loads on a lintel in a masonry wall (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, WALL_WEIGHT, gb50003

CALC_ID = "mechanical/J-3001"


def _formula(v, ctx):
    span, height = v["clear_span"], v["wall_height"]
    counted = min(height, span / (3.0 if v["masonry"] == "brick" else 2.0))
    wall = v["load_factor"] * v["wall_weight"] * counted
    floor = v["floor_load"] if height < span else 0.0
    load = wall + v["load_factor"] * v["own_weight"] + floor
    length = v["design_span"] if v["design_span"] is not None else 1.05 * span
    return {
        "line_load": load,
        "moment": load * length**2 / 8.0,
        "shear_force": load * span / 2.0,
        "counted_height": counted,
        "wall_load": wall,
        "counted_floor_load": floor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Loads on a lintel in a masonry wall (GB 50003)",
        version="1.0.0",
        summary="Height of masonry and floor load that a lintel has to carry above a window or door, with the line load, the moment and the shear force.",
        keywords=(
            "lintel",
            "lintel load",
            "window opening",
            "door opening",
            "arching",
            "过梁",
            "过梁荷载",
            "门窗洞口",
            "墙体荷载",
            "梁板荷载",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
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
                "Height of the masonry between the lintel and the floor or beam above it, or up to the top of the wall.",
                unit="m",
                symbol="h_w",
                hard_min=0.0,
            ),
            Param("masonry", "brick or block.", kind="choice", choices=("brick", "block")),
            WALL_WEIGHT,
            Param(
                "load_factor",
                "Partial factor for the weight of the wall and the lintel.",
                symbol="γ_G",
                required=False,
                default=1.3,
                default_reason="GB 55001 for permanent loads",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_load",
                "Design line load from the floor or beams above the lintel.",
                unit="kN/m",
                symbol="q_f",
                required=False,
                default=0.0,
                default_reason="no floor rests on this wall",
                hard_min=0.0,
            ),
            Param(
                "own_weight",
                "Characteristic weight of the lintel itself.",
                unit="kN/m",
                symbol="g_l",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "design_span",
                "Span for the moment. Without it 1.05 times the clear width.",
                unit="m",
                symbol="l_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("line_load", "Design line load on the lintel.", "kN/m", "q"),
            Output("moment", "Moment at midspan as a simple beam.", "kN*m", "M"),
            Output("shear_force", "Shear force at the edge of the opening.", "kN", "V"),
            Output("counted_height", "Height of the wall that counts.", "m", "h_c"),
            Output("wall_load", "Design load from the wall.", "kN/m", "q_w"),
            Output(
                "counted_floor_load",
                "Design load from the floor that counts; 0 if the masonry arches over the opening.",
                "kN/m",
                "q_c",
            ),
        ),
        formulas=(
            "h_c = min(h_w, l_n/3) for brick, min(h_w, l_n/2) for block",
            "q_c = q_f for h_w < l_n, else 0",
            "q = γ_G·(g_w·h_c + g_l) + q_c",
            "M = q·l_0²/8, V = q·l_n/2, l_0 = 1.05·l_n unless given",
        ),
        assumptions=(
            "The masonry above the opening is solid, without another opening close above the lintel.",
            "The load is even along the lintel.",
        ),
        limitations=(
            SCOPE,
            "A beam with a long span or a heavy floor load works together with its wall and is designed as a wall beam (GB 50003, 7.3).",
            "Point loads from single beams above the opening are not in it.",
            "Not for buildings with strong vibration; settlement changes the arch action.",
        ),
        sources=(gb50003("7.2.2, 7.2.3", "Height of the wall and floor load that count."),),
        related=(
            "mechanical/J-3002",
            "mechanical/J-2102",
            "mechanical/J-1001",
            "mechanical/J-3009",
        ),
        formula=_formula,
    )
)
