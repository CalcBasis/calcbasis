"""mechanical/J-8003 — effective width and edge member forces of a timber floor (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, missing, scope_error

CALC_ID = "mechanical/J-8003"


def _formula(v, ctx):
    length, width, gap = v["length"], v["width"], v["opening_width"]
    if v["edge_distance"] > width * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the edge members lie inside the width.", "Give edge_distance up to width.")
    whole = v["load"] * length**2 / 8.0
    beside = extra = 0.0
    counted = width
    if gap > 0.0:
        across, near, end = v["opening_length"], v["opening_edge"], v["opening_end"]
        if across is None or near is None or end is None:
            raise missing(
                CALC_ID, "an opening needs opening_length, opening_edge and opening_end.", "Give its size and place."
            )
        most = min(width / 2.0, 3.5) * (1.0 + 1e-9)
        if gap > most or across > most:
            raise scope_error(
                CALC_ID,
                "an opening may be at most half the width and 3.5 m.",
                "Split the floor into two at the opening.",
            )
        if near < 0.6 - 1e-9:
            raise scope_error(CALC_ID, "the opening must stay 0.6 m from the edge.", "Move the opening.")
        if end < 0.61:
            counted = width - gap
        side = v["load"] / 2.0 if v["side_load"] is None else v["side_load"]
        beside = side * across**2 / 12.0
        extra = beside / near
    if length > 4.0 * width * (1.0 + 1e-9):
        ctx.warn("long_floor", "The method is for floors up to 4 times as long as wide.")
    return {
        "effective_width": counted,
        "edge_force": whole / v["edge_distance"] + extra,
        "global_force": whole / v["edge_distance"],
        "opening_force": extra,
        "moment": whole,
        "opening_moment": beside,
        "shear_flow": v["load"] * length / (2.0 * counted),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective width and edge member forces of a timber floor (GB 50005)",
        version="1.0.0",
        summary="Effective width of a floor or roof with an opening, and the axial force in its edge members under an even horizontal load.",
        keywords=(
            "diaphragm",
            "edge member",
            "chord force",
            "opening",
            "effective width",
            "边界杆件",
            "有效宽度",
            "楼盖开洞",
            "轴力",
            "GB 50005",
            "timber",
            "light timber frame",
            "木结构",
            "轻型木结构",
        ),
        inputs=(
            Param(
                "length",
                "Length of the floor across the load, between the shear walls.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the floor along the load.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "edge_distance",
                "Distance between the axes of the two edge members.",
                unit="m",
                symbol="B_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load",
                "Design horizontal load along the length.",
                unit="kN/m",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_width",
                "Size of the opening along the load.",
                unit="m",
                symbol="b_o",
                required=False,
                default=0.0,
                default_reason="no opening",
                hard_min=0.0,
            ),
            Param(
                "opening_length",
                "Size of the opening across the load.",
                unit="m",
                symbol="l_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_edge",
                "Distance from the opening to the near edge member.",
                unit="m",
                symbol="a_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_end",
                "Distance from the opening to the near end of the floor.",
                unit="m",
                symbol="c_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_load",
                "Part of the load on the side of the opening. Without it half of the load.",
                unit="kN/m",
                symbol="q_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("effective_width", "Effective width.", "m", "B_e"),
            Output("edge_force", "Largest tension or compression in the edge members.", "kN", "N"),
            Output("global_force", "Part from the bending of the whole floor.", "kN", "N_1"),
            Output("opening_force", "Part from the bending beside the opening.", "kN", "N_2"),
            Output("moment", "Moment of the whole floor.", "kN*m", "M_1"),
            Output("opening_moment", "Moment beside the opening.", "kN*m", "M_2"),
            Output("shear_flow", "Shear at the supports over the effective width.", "kN/m", "v"),
        ),
        formulas=(
            "B_e = B - b_o for c_o < 0.61 m, else B_e = B",
            "N = M_1/B_0 + M_2/a_o",
            "M_1 = q·L²/8, M_2 = q_e·l_o²/12",
            "v = q·L/(2·B_e)",
        ),
        assumptions=(
            "The floor spans between two shear walls as a simple beam.",
            "The opening may lie where the moment is largest, so both forces are added.",
        ),
        limitations=(
            GB_SCOPE,
            "One opening. Sheathing does not count as a splice of the edge member.",
        ),
        sources=(gb50005("9.2.5, 9.2.6, 9.2.7", "Equations 9.2.6-1 to 9.2.6-3 and Figure 9.2.5."),),
        related=(
            "mechanical/J-8002",
            "mechanical/J-8005",
            "mechanical/J-8201",
        ),
        formula=_formula,
    )
)
