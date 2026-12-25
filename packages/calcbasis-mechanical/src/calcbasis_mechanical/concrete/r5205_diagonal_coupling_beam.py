"""mechanical/R-5205 — Coupling beam with diagonal bars (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    STIRRUP_STEEL,
    crushing,
    gb50010,
    stirrup_strength,
)
from ._column import solve
from ._wall import GAMMA

CALC_ID = "mechanical/R-5205"


def _formula(v, ctx):
    b, h0, crossed = v["width"], v["effective_depth"], v["layout"] == "crossed_bars"
    if h0 >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    slender = v["clear_span"] / v["height"]
    if slender > 2.5 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a span of {slender:.4g} times the height is too long for diagonal bars.",
            hint="Up to 2.5 times the height. Else use R-5202.",
        )
    thin = 250.0 if crossed else 400.0
    if b < thin * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: this layout needs a width of {thin:.0f} mm or more.",
            hint="Crossed bars start at 250 mm, groups and struts at 400 mm.",
        )
    fc, ft, _ = CONCRETE[v["concrete"]]
    strength, sin = STEEL[v["steel"]][1], math.sin(math.radians(v["angle"]))
    limit = 0.25 * crushing(v["concrete"]) * fc * b * h0
    demand = GAMMA * v["shear"] * 1000.0
    stirrups = 0.0
    if crossed:
        if v["stirrup_diameter"] is None or v["spacing"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: crossed_bars needs stirrup_diameter and spacing.",
                hint="The stirrups are a part of the strength in this layout.",
            )
        stirrups = (
            stirrup_strength(v["stirrup_steel"])
            * v["legs"]
            * math.pi
            * v["stirrup_diameter"] ** 2
            / 4.0
            / v["spacing"]
            * h0
        )

    def carried(area):
        pull = strength * area
        if not crossed:
            return 2.0 * pull * sin
        return 0.4 * ft * b * h0 + 2.0 * sin * pull + 0.6 * min(max(stirrups, 0.6 * pull), 1.2 * pull)

    least = 2.0 * math.pi * 12.0**2 / 4.0 if crossed else 4.0 * math.pi * 14.0**2 / 4.0
    needed = (
        0.0 if carried(0.0) >= demand else solve(lambda area: carried(area) - demand, 0.0, demand / (strength * sin))
    )
    result = {
        "needed_diagonal": max(needed, least),
        "strength_diagonal": needed,
        "least_diagonal": least,
        "section_limit": limit / GAMMA / 1000.0,
        "limit_utilization": 100.0 * demand / limit,
        "span_ratio": slender,
    }
    if demand > limit * (1.0 + 1e-9):
        ctx.warn("section_too_small", "The shear force is above the limit of the section. More steel does not help.")
    if v["diagonal_area"] is not None:
        area = v["diagonal_area"]
        most = min(carried(area), limit)
        result.update({"shear_strength": most / GAMMA / 1000.0, "utilization": 100.0 * demand / most})
        if crossed:
            result["strength_ratio"] = min(max(stirrups / (strength * area), 0.6), 1.2)
        if area < max(needed, least) * (1.0 - 1e-9):
            ctx.warn("too_little_steel", "The diagonal bars are too few.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Coupling beam with diagonal bars (GB/T 50010)",
        version="1.0.0",
        summary="Shear strength of a short coupling beam with crossed diagonal bars or diagonal struts for earthquakes, and the bars that it needs, to GB/T 50010, 11.7.10 and 11.7.11.",
        keywords=(
            "coupling beam",
            "diagonal bars",
            "diagonal struts",
            "crossed bars",
            "short beam",
            "earthquake",
            "GB 50010",
            "连梁",
            "交叉斜筋",
            "对角斜筋",
            "对角暗撑",
            "受剪承载力",
        ),
        inputs=(
            positive(
                "shear",
                "Design shear force with an earthquake, already raised by its seismic factor (R-5201).",
                "kN",
                "V_wb",
            ),
            Param(
                "layout",
                "crossed_bars: single crossed bars with bent side bars. bar_groups: one group of bars on each diagonal. struts: each group has its own ties.",
                kind="choice",
                choices=("crossed_bars", "bar_groups", "struts"),
            ),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            positive("clear_span", "Clear span of the beam.", "mm", "l_n"),
            Param(
                "angle",
                "Angle between the diagonal bars and the beam.",
                unit="deg",
                symbol="α",
                hard_min=10.0,
                hard_max=80.0,
            ),
            CONCRETE_GRADE,
            BARS,
            positive(
                "diagonal_area", "Area of the diagonal bars in one direction, for a check.", "mm**2", "A_sd", False
            ),
            STIRRUP_STEEL,
            positive("stirrup_diameter", "Diameter of the stirrups.", "mm", "d_v", False),
            Param(
                "legs",
                "Legs of one set of stirrups.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
                default=2,
                default_reason="one closed stirrup",
            ),
            positive("spacing", "Spacing of the stirrups.", "mm", "s", False),
        ),
        outputs=(
            Output("needed_diagonal", "Diagonal bars that one direction needs.", "mm**2", "A_req"),
            Output("shear_strength", "Shear strength with the given bars.", "kN", "V_u"),
            Output("utilization", "Shear force over the strength.", "percent", "η"),
            Output("strength_diagonal", "Diagonal bars by strength alone.", "mm**2", "A_V"),
            Output("least_diagonal", "Smallest diagonal bars of 11.7.11.", "mm**2", "A_min"),
            Output(
                "strength_ratio", "Strength of the stirrups over that of the diagonal bars, as it counts.", "1", "η_s"
            ),
            Output("section_limit", "Largest shear force of the section.", "kN", "V_max"),
            Output("limit_utilization", "Shear force over this limit.", "percent", "η_m"),
            Output("span_ratio", "Clear span over the height.", "1", "r_l"),
        ),
        formulas=(
            "V_max = 0.25·β_c·f_c·b·h_0/γ_RE, γ_RE = 0.85",
            "crossed_bars: V_u = (0.4·f_t·b·h_0 + (2·sin(α) + 0.6·η_s)·f_yd·A_sd)/γ_RE ≤ V_max",
            "η_s = f_yv·n·(π·d_v²/4)·h_0/(s·f_yd·A_sd), from 0.6 to 1.2",
            "bar_groups, struts: V_u = 2·f_yd·A_sd·sin(α)/γ_RE ≤ V_max",
            "A_min = 2 bars of 12 mm for crossed_bars, 4 bars of 14 mm for bar_groups and struts",
            "A_req = max(A_V, A_min), V_u(A_V) = V_wb",
            "η = V_wb/V_u, η_m = V_wb/V_max, r_l = l_n/h",
        ),
        assumptions=("The diagonal bars of both directions are the same, one in tension and one in compression.",),
        limitations=(
            SCOPE,
            "For seismic grades one and two and a span up to 2.5 times the height.",
            "Bars along the beam, side bars, stirrups, cross ties and the ties of the struts follow 11.7.11.",
            "The diagonal bars need the anchorage length for earthquakes in the wall, and at least 600 mm.",
        ),
        sources=(
            gb50010("11.7.10", "Coupling beams with diagonal bars."),
            gb50010("11.7.11", "Smallest bars and detailing."),
        ),
        related=(
            "mechanical/R-5201",
            "mechanical/R-5202",
            "mechanical/R-5204",
        ),
        formula=_formula,
    )
)
