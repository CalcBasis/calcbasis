"""mechanical/R-5406 — Wall above a transfer beam: bars from the wall stresses (JGJ 3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    gb50010,
    jgj3,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-5406"


def _formula(v, ctx):
    share = 0.85 if v["seismic"] == "yes" else 1.0
    fc = CONCRETE[v["concrete"]][0]
    fy = STEEL[v["steel"]][1]
    thick, clear, column = v["wall_thickness"], 1000.0 * v["clear_span"], v["column_height"]
    zone = 0.2 * clear
    push = min(fy, 400.0)
    ends = max(column * thick * (share * v["column_stress"] - fc) / push, 0.0)
    beside = max(zone * thick * (share * v["side_stress"] - fc) / push, 0.0)
    across = zone * thick * share * v["pull_stress"] / fy
    result = {
        "end_bars": ends,
        "side_bars": beside,
        "horizontal_bars": across,
        "zone": zone,
        "end_ratio": 100.0 * ends / (column * thick),
        "side_ratio": 100.0 * beside / (zone * thick),
        "horizontal_ratio": 100.0 * across / (zone * thick),
    }
    if max(share * v["column_stress"], share * v["side_stress"]) > 1.5 * fc:
        ctx.warn(
            "wall_too_thin",
            "The stress is far above the strength of the concrete. Make the wall thicker instead of adding bars.",
        )
    for name, needed in (("end", ends), ("side", beside), ("horizontal", across)):
        given = v[f"given_{name}_bars"]
        if given is not None:
            result[f"{name}_utilization"] = 100.0 * needed / given
            if needed > given * (1.0 + 1e-9):
                ctx.warn(f"few_{name}_bars", f"The {name} bars are too few.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wall above a transfer beam: bars from the wall stresses (JGJ 3)",
        version="1.0.0",
        summary="Vertical bars of a shear wall above the columns of a transfer beam and beside them, and the horizontal bars just above the beam, from the stresses in the wall, to JGJ 3.",
        keywords=(
            "transfer beam",
            "frame-supported wall",
            "shear wall",
            "tall building",
            "wall reinforcement",
            "框支梁",
            "框支剪力墙",
            "转换层",
            "上部墙体",
            "竖向分布钢筋",
            "水平分布钢筋",
            "JGJ 3",
        ),
        inputs=(
            positive("clear_span", "Clear span of the transfer beam.", "m", "l_n"),
            positive(
                "column_height", "Height of the column section that carries the beam, along the wall.", "mm", "h_c"
            ),
            positive("wall_thickness", "Thickness of the wall above the beam.", "mm", "b_w"),
            CONCRETE_GRADE,
            BARS,
            not_negative(
                "column_stress",
                "Mean design compression in the wall above the column, over its height h_c.",
                "MPa",
                "σ_01",
            ),
            not_negative(
                "side_stress", "Mean design compression in the wall beside the column, over 0.2·l_n.", "MPa", "σ_02"
            ),
            not_negative("pull_stress", "Largest design tension along the joint between beam and wall.", "MPa", "σ_x"),
            Param(
                "seismic",
                "The stresses come from a load combination with earthquake.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="usual case for the check",
            ),
            positive("given_end_bars", "Vertical bars in the wall above the column.", "mm**2", "A_1", False),
            positive(
                "given_side_bars", "Vertical bars in the wall beside the column, over 0.2·l_n.", "mm**2", "A_2", False
            ),
            positive(
                "given_horizontal_bars",
                "Horizontal bars in the wall over the height 0.2·l_n above the beam.",
                "mm**2",
                "A_3",
                False,
            ),
        ),
        outputs=(
            Output("end_bars", "Vertical bars above the column.", "mm**2", "A_s"),
            Output("side_bars", "Vertical bars beside the column.", "mm**2", "A_sw"),
            Output("horizontal_bars", "Horizontal bars above the beam.", "mm**2", "A_sh"),
            Output("zone", "Width beside the column and height above the beam for the last two.", "mm", "l_z"),
            Output("end_ratio", "Bars above the column over the concrete there.", "percent", "ρ_s"),
            Output("side_ratio", "Vertical bars beside the column over the concrete there.", "percent", "ρ_sw"),
            Output("horizontal_ratio", "Horizontal bars over the concrete.", "percent", "ρ_sh"),
            Output("end_utilization", "Needed bars above the column against the given ones.", "percent", "η_1"),
            Output("side_utilization", "The same beside the column.", "percent", "η_2"),
            Output("horizontal_utilization", "The same for the horizontal bars.", "percent", "η_3"),
        ),
        formulas=(
            "A_s = h_c·b_w·(γ·σ_01 − f_c)/f_y ≥ 0",
            "A_sw = l_z·b_w·(γ·σ_02 − f_c)/f_y ≥ 0",
            "A_sh = l_z·b_w·γ·σ_x/f_y",
            "l_z = 0.2·l_n",
            "γ = γ_RE = 0.85 with earthquake, otherwise 1",
        ),
        assumptions=("The stresses come from a plane stress model of the beam and the wall.",),
        limitations=(
            SCOPE_WALL,
            "This is a check of the storey right above the transfer beam. The least ratios of the wall still hold (mechanical/R-5101).",
            "If the sum is zero, the concrete carries the compression alone, and the least ratios decide.",
            "A door near the end of the beam needs a flange or an end column in the wall (10.2.22).",
            "The bars go down into the beam by l_aE, or l_a without earthquake. The joint between the beam and the wall is a separate check (mechanical/R-5005).",
        ),
        sources=(
            jgj3("10.2.22", "Check of the bars in the wall above a transfer beam."),
            gb50010("Tables 4.1.4-1 and 4.2.3-1", "Design strengths."),
        ),
        related=(
            "mechanical/R-5005",
            "mechanical/R-5101",
            "mechanical/R-5001",
        ),
        formula=_formula,
    )
)
