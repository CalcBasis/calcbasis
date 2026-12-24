"""mechanical/R-2004 — Bars along a beam: least and most steel, number and spacing (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    BOTTOM_FLANGE,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    flanges,
    gb50010,
    least_ratio,
    limit_depth,
    stress_block,
    weak_concrete,
)

CALC_ID = "mechanical/R-2004"


def _formula(v, ctx):
    h0 = v["height"] - v["tension_cover"]
    if h0 <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tension_cover must be below height.",
            hint="It is the distance from the edge to the centre of the bars.",
        )
    grade, steel, b, h, d = v["concrete"], v["steel"], v["width"], v["height"], v["bar_diameter"]
    count, layers = v["bars_per_layer"], v["layers"]
    if abs(count - round(count)) > 1e-9 or abs(layers - round(layers)) > 1e-9 or count < 1.0 or layers < 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bars_per_layer and layers must be whole numbers.",
            hint="Count the bars of one full layer.",
        )
    sizes = {
        "width": b,
        "height": h,
        "tension_flange_width": v["tension_flange_width"],
        "tension_flange_height": v["tension_flange_height"],
    }
    _, _, low_wide, low_thick = flanges(sizes, CALC_ID)
    fy = STEEL[steel][1]
    alpha, _ = stress_block(grade)
    share = least_ratio(grade, steel)
    least = share * (b * h + (low_wide - b) * low_thick)
    most = limit_depth(grade, steel) * alpha * CONCRETE[grade][0] * b * h0 / fy
    area = count * layers * math.pi * d**2 / 4.0
    inside = low_wide - 2.0 * v["side_distance"]
    if inside < d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no bar fits between the stirrup legs.",
            hint="side_distance is the cover plus the stirrup, on each side.",
        )
    clear = max(30.0, 1.5 * d) if v["position"] == "top" else max(25.0, d)
    fits = math.floor((inside + clear) / (d + clear) * (1.0 + 1e-12))
    if area < least * (1.0 - 1e-9):
        ctx.warn("too_little_steel", f"The bars are below the smallest area of {least:.4g} mm².")
    if area > most * (1.0 + 1e-9):
        ctx.warn(
            "too_much_steel",
            f"The bars are above {most:.4g} mm². Without compression steel the beam fails before they yield.",
        )
    if count > fits:
        ctx.warn("bars_too_close", f"Only {fits} bars fit in one layer with a clear distance of {clear:.4g} mm.")
    if count < 2.0:
        ctx.warn("one_bar", "At least two bars must run into the support.")
    thinnest = 10.0 if h >= 300.0 else 8.0
    if d < thinnest:
        ctx.warn("bar_too_thin", f"A beam of this height needs bars of at least {thinnest:.0f} mm.")
    if layers > 2.0:
        ctx.warn(
            "many_layers",
            "From the third layer on, the bars must stand twice as far apart (centre to centre) as in the two lowest layers, if they are at the bottom.",
        )
    weak_concrete(grade, steel, ctx)
    result = {
        "steel_area": area,
        "minimum_steel": least,
        "minimum_ratio": 100.0 * share,
        "maximum_steel": most,
        "maximum_ratio": 100.0 * most / (b * h0),
        "steel_ratio": 100.0 * area / (b * h0),
        "needed_clear_distance": clear,
        "bars_that_fit": float(fits),
        "layer_distance": max(25.0, d),
        "least_diameter": thinnest,
        "end_top_steel": area / 4.0,
    }
    if count > 1.0:
        result["clear_distance"] = (inside - count * d) / (count - 1.0)
    if v["span"] is not None:
        result["hanger_diameter"] = 8.0 if v["span"] < 4.0 else 10.0 if v["span"] <= 6.0 else 12.0
        result["end_top_length"] = v["span"] / 5.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars along a beam: least and most steel, number and spacing (GB/T 50010)",
        version="1.0.0",
        summary="Smallest and largest tension steel of a concrete beam, how many bars fit in one layer, the clear distance between them, and the bars that only hold the stirrups, to GB/T 50010, 8.5.1, 9.2.1 and 9.2.6.",
        keywords=(
            "minimum reinforcement",
            "maximum reinforcement",
            "bar spacing",
            "clear distance",
            "bars in one layer",
            "hanger bars",
            "最小配筋率",
            "最大配筋率",
            "钢筋净距",
            "一排放几根",
            "架立钢筋",
            "梁纵筋构造",
            "GB 50010",
        ),
        inputs=(
            positive("width", "Width of the beam, or of its web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("tension_cover", "Distance from the tension edge to the centre of the tension bars.", "mm", "a_s"),
            positive("bar_diameter", "Diameter of the bars.", "mm", "d"),
            positive("bars_per_layer", "Number of bars in one layer.", "1", "n"),
            Param(
                "layers",
                "Number of layers.",
                unit="1",
                symbol="m",
                default=1.0,
                default_reason="one layer",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "position",
                "Where the bars lie. At the top the concrete needs wider gaps.",
                kind="choice",
                choices=("bottom", "top"),
                default="bottom",
                default_reason="tension at the bottom, as in the middle of a span",
            ),
            positive(
                "side_distance", "Distance from the side of the beam to the first bar: cover plus stirrup.", "mm", "c_1"
            ),
            CONCRETE_GRADE,
            BARS,
            positive("span", "Span of the beam, for the bars that hold the stirrups.", "m", "l_0", False),
            *BOTTOM_FLANGE,
        ),
        outputs=(
            Output("steel_area", "Area of all bars.", "mm**2", "A_s"),
            Output("minimum_steel", "Smallest area of tension steel.", "mm**2", "A_min"),
            Output(
                "maximum_steel",
                "Area at the limit depth, without compression steel and without a compressed flange.",
                "mm**2",
                "A_max",
            ),
            Output("clear_distance", "Clear distance between the bars.", "mm", "s_c"),
            Output("needed_clear_distance", "Least clear distance.", "mm", "s_min"),
            Output("bars_that_fit", "Most bars in one layer.", "1", "n_max"),
            Output("layer_distance", "Least clear distance between two layers.", "mm", "s_l"),
            Output("steel_ratio", "Steel over b·h_0.", "percent", "ρ"),
            Output("minimum_ratio", "Smallest ratio, of the area with the tension flange.", "percent", "ρ_min"),
            Output("maximum_ratio", "Largest ratio, of b·h_0.", "percent", "ρ_max"),
            Output("least_diameter", "Smallest diameter of the bars.", "mm", "d_min"),
            Output("hanger_diameter", "Smallest diameter of top bars that only hold the stirrups.", "mm", "d_h"),
            Output(
                "end_top_steel",
                "Least top steel at an end that is calculated as hinged but is partly held, if these are the bottom bars in the middle.",
                "mm**2",
                "A_t",
            ),
            Output("end_top_length", "Length of this top steel from the face of the support.", "m", "l_t"),
        ),
        formulas=(
            "A_s = n·m·π·d²/4",
            "A_min = max(0.20 %, 45·f_t/f_y %)·(b·h + (b_f − b)·h_f)",
            "A_max = ξ_b·α_1·f_c·b·h_0/f_y, h_0 = h − a_s",
            "s_c = (b_f − 2·c_1 − n·d)/(n − 1), b_f = b without a flange",
            "s_min = max(25 mm, d) at the bottom, max(30 mm, 1.5·d) at the top",
            "n_max = (b_f − 2·c_1 + s_min)/(d + s_min), rounded down",
            "d_h = 8 mm for l_0 < 4 m, 10 mm up to 6 m, 12 mm above",
            "A_t = A_s/4, l_t = l_0/5",
        ),
        assumptions=("All bars have the same diameter, and every layer has the same number of bars.",),
        limitations=(
            SCOPE,
            "The most steel is a limit of calm failure, not a recommendation. In an earthquake GB 55008 sets other limits for frame beams.",
            "Bundled bars (9.2.1) need their own spacing.",
            "Large bars also need room for the vibrator and for bars that cross at the column.",
            "A slab has a lower smallest ratio (C-1403).",
        ),
        sources=(
            gb50010("Table 8.5.1, 9.2.1 and 9.2.6", "Smallest steel, spacing and top bars."),
            gb50010("6.2.7 and 6.2.10", "Limit depth, for the largest steel area."),
        ),
        related=(
            "mechanical/C-1403",
            "mechanical/R-2001",
            "mechanical/R-2007",
            "mechanical/R-2106",
        ),
        formula=_formula,
    )
)
