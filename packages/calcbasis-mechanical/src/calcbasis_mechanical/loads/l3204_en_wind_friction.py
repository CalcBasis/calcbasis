"""mechanical/L-3204 — wind friction force on a long building, EN 1991-1-4 7.5 and 5.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_wind import en1991_1_4, length

CALC_ID = "mechanical/L-3204"
FRICTION = {"smooth": 0.01, "rough": 0.02, "very_rough": 0.04}  # Table 7.10


def _formula(v, ctx):
    h, b, d = v["building_height"], v["building_width"], v["building_length"]
    eaves = h if v["eaves_height"] is None else v["eaves_height"]
    if eaves > h:
        raise CalcError("out_of_scope", f"{CALC_ID}: the eaves are above the ridge.", hint="Give eaves_height ≤ h.")
    cfr = FRICTION[v["surface"]]
    roof = 2.0 * math.hypot(b / 2.0, h - eaves)
    around = 2.0 * eaves + roof
    start = min(2.0 * b, 4.0 * h)
    area = around * max(d - start, 0.0)
    ratio = around * d / (2.0 * b * (h + eaves) / 2.0)
    if ratio <= 4.0:
        ctx.warn(
            "may_be_disregarded",
            "The surfaces parallel to the wind are not more than 4 times those perpendicular to it; friction may be "
            "disregarded (5.3(4)).",
        )
    if area == 0.0:
        ctx.warn("no_friction_length", "The building is not longer than min(2b, 4h): no friction area.")
    return {
        "friction_force": cfr * v["velocity_pressure"] * area,
        "friction_coefficient": cfr,
        "friction_area": area,
        "start_distance": start,
        "area_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind friction force on a building (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Friction force F_fr = c_fr q_p A_fr of wind blowing along a rectangular building with a flat or duopitch "
            "roof: friction coefficient by surface, area of walls and roof beyond min(2b, 4h) from the upwind edge, "
            "and the check whether friction may be left out."
        ),
        keywords=(
            "EN 1991-1-4",
            "wind friction",
            "friction coefficient",
            "cfr",
            "Ffr",
            "long building",
            "欧标风摩擦力",
            "风摩擦系数",
            "长厂房纵向风",
        ),  # fmt: skip
        inputs=(
            length("building_height", "Height of the building (ridge).", "h"),
            length("building_width", "Width across the wind.", "b"),
            length("building_length", "Length along the wind.", "d"),
            length(
                "eaves_height",
                "Eaves height of a duopitch roof with its ridge along the wind (same as h if omitted).",
                "h_e",
                required=False,
            ),  # fmt: skip
            Param(
                "surface",
                "smooth (steel, smooth concrete), rough (rough concrete, tar boards) or very_rough (ripples, ribs, folds).",
                kind="choice",
                choices=tuple(FRICTION),
            ),  # fmt: skip
            Param(
                "velocity_pressure",
                "Peak velocity pressure at the building height.",
                unit="kN/m^2",
                symbol="q_p",
                hard_min=0.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("friction_force", "Friction force in the wind direction.", "kN", "F_fr"),
            Output("friction_area", "Reference area for friction.", "m^2", "A_fr"),
            Output("friction_coefficient", "Friction coefficient.", "1", "c_fr"),
            Output("start_distance", "Distance from the upwind edge where friction starts.", "m", "x_fr"),
            Output("area_ratio", "Parallel area over perpendicular area.", "1", "R_A", intermediate=True),
        ),
        formulas=(
            "x_fr = min(2b, 4h)",
            "A_fr = [2 h_e + 2 √((b/2)² + (h − h_e)²)] (d − x_fr)",
            "F_fr = c_fr q_p A_fr",
        ),
        assumptions=(
            "Walls and roof have the same surface; the roof is flat or a symmetric duopitch.",
            "The velocity pressure is taken at the building height, as 7.5(4) asks.",
        ),
        limitations=("Free-standing walls and canopies have other reference areas (Figure 7.22).",),
        sources=(
            en1991_1_4(
                "7.5, Table 7.10, Figure 7.22; 5.3(3) expression (5.7) and 5.3(4)",
                "c_fr 0.01, 0.02 and 0.04; friction area beyond the smaller of 2b and 4h; friction disregarded when "
                "the parallel area is at most 4 times the perpendicular area.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-3005", "mechanical/L-3111"),
        formula=_formula,
    )
)
