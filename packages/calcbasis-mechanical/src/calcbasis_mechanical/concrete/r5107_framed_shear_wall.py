"""mechanical/R-5107 — Shear wall with edge columns: hidden beam and details (JGJ 3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
    gb55008,
    jgj3,
)
from .r2803_seismic_beam_ends import RULES
from .r6403_seismic_anchorage import QUAKE_FACTOR

CALC_ID = "mechanical/R-5107"


def _formula(v, ctx):
    grade = v["seismic_grade"]
    wall = v["wall_thickness"]
    least = 200.0 if v["zone"] == "bottom" and grade in ("one", "two") else 160.0
    if v["beam_depth"] is not None:
        depth = v["beam_depth"]
    else:
        depth = 2.0 * wall
    strength, tension = STEEL[v["steel"]][1], CONCRETE[v["concrete"]][1]
    ratio = max(RULES[grade][0], RULES[grade][1] * tension / strength)
    plain = v["steel"] == "HPB300"
    basic = (0.16 if plain else 0.14) * strength / min(tension, CONCRETE["C60"][1]) * v["bar_diameter"]
    length = max(QUAKE_FACTOR[grade] * basic, 200.0)
    clear = v["clear_height"] * 1000.0
    full = v["zone"] == "bottom" or v["opening_at_column"] == "yes"
    ties = clear if full else min(max(v["column_depth"], clear / 6.0, 500.0), clear / 2.0)
    result = {
        "least_thickness": least,
        "thickness_utilization": 100.0 * least / wall,
        "hidden_beam_width": wall,
        "hidden_beam_depth": depth,
        "beam_ratio": ratio,
        "beam_steel": ratio / 100.0 * wall * depth,
        "wall_steel": 0.0025 * wall * 1000.0,
        "anchorage": length,
        "straight_room": v["column_depth"] - v["column_cover"],
        "close_ties": ties,
    }
    if wall < least * (1.0 - 1e-9):
        ctx.warn("wall_too_thin", "The wall is thinner than 8.2.2 allows.")
    if length > result["straight_room"] * (1.0 + 1e-9):
        ctx.warn("bend_the_bars", "A straight bar does not fit in the edge column. Bend the bars or use thinner ones.")
    if v["column_width"] < wall:
        ctx.warn(
            "column_too_narrow",
            "The edge column is narrower than the wall. It should have the size of the other columns of this frame.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear wall with edge columns: hidden beam and details (JGJ 3)",
        version="1.0.0",
        summary="Details of a shear wall that sits in a frame, to JGJ 3, 8.2.2: least thickness, size and least bars of the hidden beam, least bars of the wall, anchorage into the edge columns and the zone of close ties.",
        keywords=(
            "framed shear wall",
            "wall with edge columns",
            "frame-wall",
            "hidden beam",
            "boundary column",
            "anchorage",
            "JGJ 3",
            "带边框剪力墙",
            "边框柱",
            "暗梁",
            "框架-剪力墙",
            "框剪结构",
            "构造",
        ),
        inputs=(
            Param(
                "seismic_grade",
                "Seismic grade of the wall, one is the strictest (mechanical/L-8116).",
                kind="choice",
                choices=("one", "two", "three", "four"),
            ),
            Param(
                "zone",
                "bottom: strengthened bottom zone of the wall (mechanical/R-5101). other: above it.",
                kind="choice",
                choices=("bottom", "other"),
            ),
            CONCRETE_GRADE,
            BARS,
            positive("wall_thickness", "Thickness of the wall.", "mm", "b_w"),
            positive("clear_height", "Clear height of the storey.", "m", "H_n"),
            positive("column_width", "Side of the edge column across the wall.", "mm", "b_c"),
            positive("column_depth", "Side of the edge column along the wall.", "mm", "h_c"),
            Param(
                "column_cover",
                "Distance from the far face of the column to the end of the wall bars.",
                unit="mm",
                symbol="c_c",
                default=50.0,
                default_reason="cover, ties and column bars",
                hard_min=0.0,
                hard_max=150.0,
            ),
            Param(
                "bar_diameter",
                "Diameter of the level bars of the wall.",
                unit="mm",
                symbol="d",
                hard_min=6.0,
                hard_max=25.0,
            ),
            positive(
                "beam_depth",
                "Depth of the beams of this frame. Left out: twice the wall thickness.",
                "mm",
                "h_b",
                False,
            ),
            Param(
                "opening_at_column",
                "yes: an opening in the wall touches the edge column.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no opening at the column",
            ),
        ),
        outputs=(
            Output("least_thickness", "Least thickness of the wall.", "mm", "b_min"),
            Output("thickness_utilization", "Least thickness over the thickness of the wall.", "percent", "η"),
            Output("hidden_beam_width", "Width of the hidden beam.", "mm", "b_a"),
            Output("hidden_beam_depth", "Depth of the hidden beam.", "mm", "h_a"),
            Output(
                "beam_ratio", "Least bars at the top and at the bottom of the hidden beam, each.", "percent", "ρ_min"
            ),
            Output("beam_steel", "Area of these bars, at the top and at the bottom each.", "mm**2", "A_sa"),
            Output("wall_steel", "Least bars in each direction of the wall, all layers together.", "mm**2/m", "A_sw"),
            Output("anchorage", "Anchorage of the level bars in the edge column.", "mm", "l_aE"),
            Output("straight_room", "Length of a straight bar that fits in the column.", "mm", "l_1"),
            Output(
                "close_ties",
                "Length of the zone with close ties at each end of the edge column, or the whole height.",
                "mm",
                "l_t",
            ),
        ),
        formulas=(
            "b_min = 200 mm in the bottom zone for grades one and two, else 160 mm",
            "b_a = b_w, h_a = 2·b_w or h_b",
            "ρ_min = max(ρ_1, k·f_t/f_y), A_sa = ρ_min·b_a·h_a",
            "A_sw = 0.25 %·b_w·1000 mm",
            "l_aE = ζ_aE·α·(f_y/f_t)·d ≥ 200 mm",
            "l_t = H_n in the bottom zone or beside an opening, else max(h_c, H_n/6, 500 mm)",
        ),
        assumptions=(
            "The hidden beam gets the least bars that a frame beam of this grade needs at its supports.",
            "ζ_aE is 1.15 for grades one and two, 1.05 for three and 1.0 for four. α is 0.14 for ribbed and 0.16 for plain bars. f_t counts up to C60.",
        ),
        limitations=(
            SCOPE,
            "The wall also needs the check of its stability to Appendix D of JGJ 3 (mechanical/R-5007). It often asks for more thickness.",
            "Design the wall as an I-section. Its bars for bending belong in the edge columns.",
            "The edge columns also follow all rules for frame columns (mechanical/R-4305).",
            "The wall needs at least two layers of bars, with links of at least 6 mm at up to 600 mm.",
            "The strength of the wall is not checked here.",
        ),
        sources=(
            jgj3("8.2.2 and 6.4.6", "Walls with edge columns."),
            gb55008("4.4.7 and 4.4.8", "Least bars of walls and frame beams."),
            gb50010("8.3.1 and 11.1.7", "Anchorage."),
        ),
        related=(
            "mechanical/R-5007",
            "mechanical/R-5101",
            "mechanical/R-5001",
            "mechanical/R-4305",
        ),
        formula=_formula,
    )
)
