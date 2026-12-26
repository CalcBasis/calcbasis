"""mechanical/J-8201 — timber floor or roof as a diaphragm (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, FASTENER_CAPACITY, FASTENER_SPACING, en1995, scope_error

CALC_ID = "mechanical/J-8201"


def _formula(v, ctx):
    ratio = v["span"] / v["width"]
    if not 2.0 - 1e-9 <= ratio <= 6.0 + 1e-9:
        raise scope_error(
            CALC_ID, f"the span is {ratio:.2f} widths and the method covers 2 to 6.", "Use a more detailed analysis."
        )
    shear = v["load"] * v["span"] / 2.0
    flow = shear / v["width"]
    strength = 1.2 * v["fastener_capacity"]
    capacity = strength / (v["spacing"] / 1000.0)
    if v["spacing"] > 150.0:
        ctx.warn("wide_spacing", "Nails stand at most 150 mm apart along the edges of a panel (10.8.1).")
    if flow > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The nails along the edges cannot carry the shear.")
    return {
        "edge_force": v["load"] * v["span"] ** 2 / (8.0 * v["width"]),
        "shear_force": shear,
        "shear_flow": flow,
        "shear_capacity": capacity,
        "utilization": flow / capacity,
        "largest_spacing": min(1000.0 * strength / flow, 150.0),
        "inner_edge_spacing": min(1.5 * v["spacing"], 150.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber floor or roof as a diaphragm (Eurocode 5)",
        version="1.0.0",
        summary="Shear flow, edge beam force and nail spacing of a sheathed timber floor or roof that carries wind to the walls.",
        keywords=(
            "diaphragm",
            "floor diaphragm",
            "roof diaphragm",
            "nail spacing",
            "edge beam",
            "wind",
            "横隔",
            "楼盖",
            "屋盖",
            "钉间距",
            "边梁",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "span",
                "Span of the diaphragm between the walls that hold it.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the diaphragm along the load.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load",
                "Design load along the span, for example wind.",
                unit="kN/m",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            FASTENER_CAPACITY,
            FASTENER_SPACING,
        ),
        outputs=(
            Output("edge_force", "Tension or compression in the edge beams.", "kN", "F_d"),
            Output("shear_force", "Shear force at the supports.", "kN", "V"),
            Output("shear_flow", "Shear force per length of width.", "kN/m", "v"),
            Output("shear_capacity", "Capacity of the nails along the edges per length.", "kN/m", "v_d"),
            Output("utilization", "Utilization of the nails.", "1", "U"),
            Output("largest_spacing", "Widest spacing that carries the shear, at most 150 mm.", "mm", "s_0"),
            Output("inner_edge_spacing", "Spacing allowed at staggered edges across the span.", "mm", "s_2"),
        ),
        formulas=(
            "F_d = q·l²/(8·b)",
            "v = q·l/(2·b)",
            "v_d = 1.2·F_f/s",
            "s_0 = min(1.2·F_f/v, 150 mm), s_2 = min(1.5·s, 150 mm)",
        ),
        assumptions=(
            "The diaphragm is simply supported under an even load, and the shear spreads evenly over its width.",
            "The edge beams alone carry the moment.",
            "The nails fail before the panels do.",
        ),
        limitations=(
            EC5_SCOPE,
            "Edge beams need joints that carry the whole force.",
            "Holes for stairs and the deflection of the diaphragm are not covered.",
        ),
        sources=(en1995("9.2.3.1, 9.2.3.2, 10.8.1", "Rules for simply supported diaphragms."),),
        related=(
            "mechanical/J-7201",
            "mechanical/J-8202",
            "mechanical/J-8203",
        ),
        formula=_formula,
    )
)
