"""mechanical/R-5203 — Bars of a coupling beam (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    gb55008,
    jgj3,
)
from ._wall import (
    SCOPE_WALL,
    WALL_GRADE,
)
from .r2803_seismic_beam_ends import RULES

CALC_ID = "mechanical/R-5203"


def _formula(v, ctx):
    b, h, h0, span = v["width"], v["height"], v["effective_depth"], v["clear_span"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    slender = span / h
    grade = v["seismic_grade"]
    quake = grade != "none"
    ft, fy = CONCRETE[v["concrete"]][1], STEEL[v["steel"]][1]
    if not quake:
        percent, times = (0.20, 0.0) if slender <= 1.5 else (0.20, 45.0)
        most, spacing, small = 2.5, 150.0, 6.0
    else:
        frame = RULES[grade]
        percent, times = (0.20, 45.0) if slender <= 0.5 else (0.25, 55.0) if slender <= 1.5 else frame[:2]
        most = 0.6 if slender <= 1.0 else 1.2 if slender <= 2.0 else 1.5 if slender <= 2.5 else 2.5
        spacing, small = min(h / 4.0, frame[3] * v["bar_diameter"], frame[4]), frame[5]
    ratio = max(percent, times * ft / fy)
    least, largest = ratio / 100.0 * b * h, most / 100.0 * b * h0
    result = {
        "least_steel": least,
        "least_ratio": ratio,
        "largest_steel": largest,
        "largest_ratio": most,
        "span_ratio": slender,
        "anchorage": max(v["anchorage_length"] or 0.0, 600.0),
        "largest_spacing": spacing,
        "least_stirrup": small,
    }
    if slender <= 2.5:
        result["side_bar_ratio"] = 0.30
    if h > 700.0:
        result["side_bar_diameter"], result["side_bar_spacing"] = 8.0, 200.0
    if v["bars"] is not None:
        result["bar_ratio"] = 100.0 * v["bars"] / (b * h0)
        if v["bars"] < least * (1.0 - 1e-9):
            ctx.warn("too_little_steel", "The bars at one face are below the least steel.")
        if v["bars"] > largest * (1.0 + 1e-9):
            ctx.warn(
                "too_much_steel",
                "The bars at one face are above the largest ratio. 7.2.25 then asks to take the shear force from the strength of the real bars.",
            )
    if quake and small == 8.0 and result.get("bar_ratio", 0.0) > 2.0:
        result["least_stirrup"] = 10.0
    if slender >= 5.0:
        ctx.warn("frame_beam", "From a span of five times the height, 7.1.3 asks for the rules of a frame beam.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars of a coupling beam (JGJ 3)",
        version="1.0.0",
        summary="Least and largest longitudinal bars of a concrete coupling beam between shear walls, side bars, anchorage and stirrups, to JGJ 3, 7.2.24, 7.2.25 and 7.2.27.",
        keywords=(
            "coupling beam",
            "link beam",
            "minimum reinforcement",
            "side bars",
            "anchorage",
            "连梁",
            "连梁配筋率",
            "连梁纵筋",
            "腰筋",
            "锚固长度",
            "JGJ 3",
        ),
        inputs=(
            WALL_GRADE,
            positive("width", "Width of the beam, mostly the thickness of the wall.", "mm", "b_b"),
            positive("height", "Height of the beam.", "mm", "h_b"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_b0"
            ),
            positive("clear_span", "Clear span between the walls.", "mm", "l_n"),
            CONCRETE_GRADE,
            BARS,
            positive("bar_diameter", "Diameter of the bars along the beam.", "mm", "d"),
            positive("bars", "Bars at one face, if they are known.", "mm**2", "A_s", False),
            positive(
                "anchorage_length",
                "Anchorage length of these bars in tension, with the seismic factor.",
                "mm",
                "l_aE",
                False,
            ),
        ),
        outputs=(
            Output("least_steel", "Least bars at each face.", "mm**2", "A_min"),
            Output("least_ratio", "Least ratio, over the whole section.", "percent", "ρ_min"),
            Output("largest_steel", "Largest bars at each face.", "mm**2", "A_max"),
            Output("largest_ratio", "Largest ratio, over the effective depth.", "percent", "ρ_max"),
            Output("bar_ratio", "Ratio of the given bars.", "percent", "ρ"),
            Output("anchorage", "Least length of the bars inside the wall.", "mm", "l_w"),
            Output("largest_spacing", "Largest spacing of the stirrups over the whole beam.", "mm", "s_max"),
            Output("least_stirrup", "Least diameter of the stirrups.", "mm", "d_v"),
            Output(
                "side_bar_ratio",
                "Least ratio of the bars at both sides. Only up to a span of 2.5 times the height.",
                "percent",
                "ρ_s",
            ),
            Output("side_bar_diameter", "Least diameter of the side bars. Only above a height of 700 mm.", "mm", "d_s"),
            Output("side_bar_spacing", "Largest spacing of the side bars. Only above a height of 700 mm.", "mm", "s_s"),
            Output("span_ratio", "Clear span over height.", "1", "r_b"),
        ),
        formulas=(
            "A_min = ρ_min·b_b·h_b, A_max = ρ_max·b_b·h_b0, ρ = A_s/(b_b·h_b0), r_b = l_n/h_b",
            "earthquake: ρ_min = max(0.20 %, 45·f_t/f_y) for r_b ≤ 0.5, max(0.25 %, 55·f_t/f_y) for r_b ≤ 1.5, above that as at the support of a frame beam",
            "no earthquake: ρ_min = 0.20 % for r_b ≤ 1.5, above that max(0.20 %, 45·f_t/f_y)",
            "earthquake: ρ_max = 0.6, 1.2, 1.5 % for r_b ≤ 1.0, 2.0, 2.5, above that 2.5 %; no earthquake 2.5 %",
            "l_w = max(l_aE, 600 mm)",
            "stirrups: s_max and d_v as in the dense zone of a frame beam; no earthquake 150 mm and 6 mm",
            "side bars: ρ_s = 0.30 % for r_b ≤ 2.5; h_b > 700 mm: d_s = 8 mm, s_s = 200 mm",
        ),
        assumptions=("The same bars stand at the top and at the bottom.",),
        limitations=(
            SCOPE_WALL,
            "For spans of more than 1.5 times the height the ratios for frame beams of GB 55008 are used.",
            "In the top storey the stirrups go on over the anchorage inside the wall, at most 150 mm apart.",
        ),
        sources=(
            jgj3("7.2.24, 7.2.25, 7.2.27, 6.3.3", "Ratios, anchorage and stirrups of coupling beams."),
            gb55008("4.4.8", "Least steel and stirrups of frame beams."),
        ),
        related=(
            "mechanical/R-5201",
            "mechanical/R-5202",
            "mechanical/R-2803",
        ),
        formula=_formula,
    )
)
