"""mechanical/R-2007 — Bars on the sides of a deep beam and mesh in a thick cover (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BOTTOM_FLANGE,
    SCOPE,
    TOP_FLANGE,
    flanges,
    gb50010,
    section_factor,
)

CALC_ID = "mechanical/R-2007"


def _formula(v, ctx):
    if v["effective_depth"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    b, h, h0 = v["width"], v["height"], v["effective_depth"]
    _, thick, _, low_thick = flanges(v, CALC_ID)
    if thick >= h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the flange reaches below the tension bars.",
            hint="Check flange_height and effective_depth.",
        )
    web, _ = section_factor(h0, thick, low_thick, h, b)
    d = v["bar_diameter"]
    bar = math.pi * d**2 / 4.0
    result = {"web_height": web}
    if web < 450.0:
        ctx.warn("not_required", "The web is lower than 450 mm, so the code asks for no side bars.")
        result.update({"steel_per_side": 0.0, "bars_per_side": 0.0})
    else:
        needed = 0.001 * b * web
        by_area = math.ceil(needed / bar * (1.0 - 1e-9))
        by_space = math.ceil(web / 200.0 * (1.0 - 1e-9)) - 1
        count = max(by_area, by_space, 1)
        result.update(
            {
                "steel_per_side": needed,
                "bars_per_side": float(count),
                "bars_by_area": float(by_area),
                "bars_by_spacing": float(by_space),
                "spacing": web / (count + 1),
                "chosen_steel": count * bar,
            }
        )
    cover = v["cover"]
    if cover is not None and cover > 50.0:
        wire = v["mesh_diameter"]
        needed = 0.01 * cover * 1000.0
        result.update(
            {
                "mesh_steel": needed,
                "mesh_spacing": min(1000.0 * math.pi * wire**2 / 4.0 / needed, 150.0),
                "mesh_height": 2.0 * h / 3.0,
            }
        )
        if wire > 8.0:
            ctx.warn("mesh_too_thick", "The wires of the mesh should not be thicker than 8 mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars on the sides of a deep beam and mesh in a thick cover (GB/T 50010)",
        version="1.0.0",
        summary="Bars along both sides of the web of a beam from 450 mm web height, their number and area, and the mesh in a concrete cover above 50 mm, to GB/T 50010, 9.2.13 and 9.2.15.",
        keywords=(
            "side bars",
            "skin reinforcement",
            "web reinforcement",
            "deep web",
            "surface mesh",
            "thick cover",
            "腰筋",
            "侧面纵向构造钢筋",
            "梁侧构造筋",
            "表层钢筋网片",
            "腹板高度",
            "保护层防裂",
            "GB 50010",
        ),
        inputs=(
            positive("width", "Width of the beam, or of its web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            *TOP_FLANGE,
            *BOTTOM_FLANGE,
            positive("bar_diameter", "Diameter of the side bars.", "mm", "d"),
            positive(
                "cover",
                "Concrete cover of the bars along the beam. Above 50 mm the result has a mesh.",
                "mm",
                "c",
                False,
            ),
            Param(
                "mesh_diameter",
                "Diameter of the wires of the mesh.",
                unit="mm",
                symbol="d_m",
                default=6.0,
                default_reason="a common mesh; at most 8 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("steel_per_side", "Steel on each side of the web.", "mm**2", "A_w"),
            Output("bars_per_side", "Number of bars on each side.", "1", "n"),
            Output("bars_by_area", "Number from the area.", "1", "n_A"),
            Output("bars_by_spacing", "Number from the spacing.", "1", "n_s"),
            Output("spacing", "Spacing over the height of the web.", "mm", "s"),
            Output("chosen_steel", "Area of these bars on each side.", "mm**2", "A_c"),
            Output("web_height", "Height of the web.", "mm", "h_w"),
            Output("mesh_steel", "Steel of the mesh per metre, in each direction.", "mm**2/m", "a_m"),
            Output("mesh_spacing", "Largest spacing of the wires.", "mm", "s_m"),
            Output("mesh_height", "Height above the bottom to which the mesh reaches on the sides.", "mm", "h_m"),
        ),
        formulas=(
            "h_w = h_0 − h'_f; with a tension flange h − h'_f − h_f",
            "h_w ≥ 450 mm: A_w = 0.1 %·b·h_w",
            "n_A = A_w/(π·d²/4), rounded up",
            "n_s = h_w/200 mm, rounded up, less 1",
            "n = max(n_A, n_s), s = h_w/(n + 1), A_c = n·π·d²/4",
            "c > 50 mm: a_m = 1 %·c, s_m = π·d_m²/(4·a_m) ≤ 150 mm, h_m = 2·h/3",
        ),
        assumptions=("The bars are spread evenly between the slab and the tension bars.",),
        limitations=(
            SCOPE,
            "In a wide beam the area may be lower (9.2.13).",
            "Thin webs and beams with fatigue need closer bars in the lower half (9.2.14).",
            "Beams in torsion need more bars around the section (R-2205).",
            "The bars at top and bottom and those that hold the stirrups do not count.",
        ),
        sources=(gb50010("9.2.13, 9.2.15 and 6.3.1", "Side bars, mesh in the cover and height of the web."),),
        related=(
            "mechanical/R-2004",
            "mechanical/R-2205",
            "mechanical/R-2401",
        ),
        formula=_formula,
    )
)
