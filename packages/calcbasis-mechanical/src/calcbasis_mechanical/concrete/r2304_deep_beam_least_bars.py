"""mechanical/R-2304 — Smallest bars of a deep beam (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-2304"
LEAST = {"HPB300": (0.25, 0.25, 0.20), "HRB400": (0.20, 0.20, 0.15), "HRB500": (0.20, 0.15, 0.15)}


def _formula(v, ctx):
    b, h, d = v["width"], v["height"], v["mesh_diameter"]
    main, along, _ = LEAST[v["steel"]][0], *LEAST[v["mesh_steel"]][1:]
    upright = LEAST[v["mesh_steel"]][2]
    ratio = v["span"] * 1000.0 / h
    if ratio > 2.5 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a span of {ratio:.4g} times the height is not a deep beam.",
            hint="Deep beams end at 2.5 times the height.",
        )
    if v["load_at_top"] == "yes" and ratio > 1.5:
        upright += 0.05
    pair = 2.0 * math.pi * d * d / 4.0
    if d < 8.0:
        ctx.warn("bars_too_thin", "The bars of the mesh need a diameter of 8 mm or more (G.0.10).")
    result = {
        "least_main_bars": main / 100.0 * b * h,
        "horizontal_spacing": min(pair / (along / 100.0 * b), 200.0),
        "vertical_spacing": min(pair / (upright / 100.0 * b), 200.0),
        "main_ratio": main,
        "horizontal_ratio": along,
        "vertical_ratio": upright,
        "horizontal_steel": 1000.0 * along / 100.0 * b,
        "vertical_steel": 1000.0 * upright / 100.0 * b,
        "main_bar_zone": 0.2 * h,
    }
    if v["main_bars"] is not None:
        result["utilization"] = 100.0 * result["least_main_bars"] / v["main_bars"]
        if v["main_bars"] < result["least_main_bars"] * (1.0 - 1e-9):
            ctx.warn("too_little_steel", "The main bars are below the smallest ratio of Table G.0.12.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Smallest bars of a deep beam (GB/T 50010)",
        version="1.0.0",
        summary="Smallest main bars and smallest mesh of a deep concrete beam and the spacing of the mesh bars, to GB/T 50010, G.0.8, G.0.10 and G.0.12.",
        keywords=(
            "deep beam",
            "minimum reinforcement",
            "mesh",
            "horizontal bars",
            "vertical bars",
            "GB 50010",
            "深梁",
            "最小配筋率",
            "水平分布钢筋",
            "竖向分布钢筋",
            "拉筋",
        ),
        inputs=(
            positive("span", "Span of the beam.", "m", "l_0"),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            BARS,
            Param(
                "mesh_steel",
                "Grade of the mesh bars.",
                kind="choice",
                choices=("HPB300", "HRB400", "HRB500"),
                default="HRB400",
                default_reason="the usual grade",
            ),
            positive("mesh_diameter", "Diameter of the mesh bars. The mesh has two layers.", "mm", "d_m"),
            positive("main_bars", "Area of the main tension bars, for a check.", "mm**2", "A_s", False),
            Param(
                "load_at_top",
                "Is this a continuous beam with point loads in the top quarter of its height?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an even load or a single span",
            ),
        ),
        outputs=(
            Output("least_main_bars", "Smallest area of the main bars.", "mm**2", "A_min"),
            Output("utilization", "Smallest area over the area of the main bars.", "percent", "η"),
            Output("horizontal_spacing", "Largest spacing of the horizontal bars.", "mm", "s_v"),
            Output("vertical_spacing", "Largest spacing of the vertical bars.", "mm", "s_h"),
            Output("main_ratio", "Smallest ratio of the main bars.", "percent", "ρ_min"),
            Output("horizontal_ratio", "Smallest ratio of the horizontal bars.", "percent", "ρ_sh"),
            Output("vertical_ratio", "Smallest ratio of the vertical bars.", "percent", "ρ_sv"),
            Output("horizontal_steel", "Horizontal bars of both layers per metre of height.", "mm**2/m", "a_sh"),
            Output("vertical_steel", "Vertical bars of both layers per metre of length.", "mm**2/m", "a_sv"),
            Output(
                "main_bar_zone", "Height above the bottom over which the main bars of the span are spread.", "mm", "h_z"
            ),
        ),
        formulas=(
            "A_min = ρ_min·b·h, ρ_min = 0.25 % for HPB300, else 0.20 %",
            "ρ_sh = 0.25 % for HPB300, 0.20 % for HRB400, 0.15 % for HRB500",
            "ρ_sv = 0.20 % for HPB300, else 0.15 %, 0.05 % more for point loads at the top of a continuous beam with l_0/h > 1.5",
            "a_sh = ρ_sh·b, a_sv = ρ_sv·b",
            "s_v = 2·(π·d_m²/4)/(ρ_sh·b) ≤ 200 mm",
            "s_h = 2·(π·d_m²/4)/(ρ_sv·b) ≤ 200 mm",
            "h_z = 0.2·h",
            "η = A_min/A_s",
        ),
        assumptions=("The mesh has one layer at each face.",),
        limitations=(
            SCOPE,
            "The ratios are those of the revision of 2024, which raised two values for HRB500.",
            "The strength can need more bars, see R-2301 and R-2302.",
            "Cross ties at most 600 mm apart join the two layers, with more of them near the supports (G.0.10).",
        ),
        sources=(
            gb50010("G.0.12", "Smallest ratios, Table G.0.12."),
            gb50010("G.0.10", "Mesh: diameter, spacing and ties."),
            gb50010("G.0.8", "Place of the main bars."),
        ),
        related=(
            "mechanical/R-2301",
            "mechanical/R-2302",
            "mechanical/R-2303",
        ),
        formula=_formula,
    )
)
