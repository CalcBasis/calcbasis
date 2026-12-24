"""mechanical/R-2106 — Rules for the stirrups of a beam: spacing, diameter and ratio (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    LOAD_KIND,
    SCOPE,
    STIRRUP_STEEL,
    gb50010,
    need_together,
    shear_share,
    stirrup_spacing,
    stirrup_strength,
)

CALC_ID = "mechanical/R-2106"


def _formula(v, ctx):
    if v["effective_depth"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    grade, b, h, h0 = v["concrete"], v["width"], v["height"], v["effective_depth"]
    ft, fyv = CONCRETE[grade][1], stirrup_strength(v["stirrup_steel"])
    share, _ = shear_share(v["load_kind"], v["shear_span"], h0, CALC_ID)
    force, base = v["shear"] * 1000.0, ft * b * h0
    high, by_strength = force > 0.7 * base * (1.0 + 1e-12), force > share * base * (1.0 + 1e-12)
    spacing, diameter = stirrup_spacing(h, high), 8.0 if h > 800.0 else 6.0
    thin, thick, count = v["thinnest_compression_bar"], v["thickest_compression_bar"], v["compression_bars"]
    multiple = 0.0
    if need_together(
        CALC_ID,
        "Compression bars need their smallest and largest diameter and their number in one layer.",
        thinnest_compression_bar=thin,
        thickest_compression_bar=thick,
        compression_bars=count,
    ):
        if thin > thick:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: thinnest_compression_bar is above thickest_compression_bar.",
                hint="Swap the two diameters.",
            )
        times = 10.0 if count > 5.0 and thick > 18.0 else 15.0
        spacing = min(spacing, times * thin, 400.0)
        diameter = max(diameter, thick / 4.0)
        multiple = 1.0 if (b > 400.0 and count > 3.0) or (b <= 400.0 and count > 4.0) else 0.0
    if by_strength or h > 300.0 or thin is not None or (h >= 150.0 and v["load_in_middle"] == "yes"):
        extent = 2.0
    elif h >= 150.0:
        extent = 1.0
    else:
        extent = 0.0
    ratio = 0.24 * ft / fyv if high else 0.0
    result = {
        "largest_spacing": spacing,
        "least_diameter": diameter,
        "minimum_ratio": 100.0 * ratio,
        "extent": extent,
        "several_stirrups": multiple,
        "shear_level": force / base,
    }
    if extent == 1.0 and v["span"] is not None:
        result["end_length"] = v["span"] / 4.0
    if need_together(
        CALC_ID,
        "The check of chosen stirrups needs diameter and spacing.",
        stirrup_diameter=v["stirrup_diameter"],
        spacing=v["spacing"],
    ):
        d, s = v["stirrup_diameter"], v["spacing"]
        actual = v["legs"] * math.pi * d**2 / 4.0 / (b * s)
        result["stirrup_ratio"] = 100.0 * actual
        if s > spacing * (1.0 + 1e-9):
            ctx.warn("spacing_too_wide", f"The spacing is above {spacing:.4g} mm.")
        if d < diameter * (1.0 - 1e-9):
            ctx.warn("stirrup_too_thin", f"The stirrups need a diameter of at least {diameter:.3g} mm.")
        if actual < ratio * (1.0 - 1e-9):
            ctx.warn("too_few_stirrups", f"The stirrup ratio is below {100.0 * ratio:.3g} %.")
        if multiple and v["legs"] < 3.0:
            ctx.warn("several_stirrups_needed", "So many compression bars need more than one stirrup in a section.")
    if by_strength:
        ctx.warn(
            "strength_check",
            "The concrete alone does not carry the shear force. Find the stirrups with R-2102 as well.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Rules for the stirrups of a beam: spacing, diameter and ratio (GB/T 50010)",
        version="1.0.0",
        summary="Where a beam needs stirrups, their largest spacing, least diameter and least ratio, also with compression bars, to GB/T 50010, 9.2.9.",
        keywords=(
            "stirrup spacing",
            "minimum stirrups",
            "stirrup diameter",
            "links",
            "detailing",
            "compression bars",
            "箍筋最大间距",
            "箍筋最小直径",
            "最小配箍率",
            "构造箍筋",
            "复合箍筋",
            "梁箍筋构造",
            "GB 50010",
        ),
        inputs=(
            not_negative("shear", "Design shear force.", "kN", "V"),
            positive("width", "Width of the beam, or of its web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            CONCRETE_GRADE,
            STIRRUP_STEEL,
            *LOAD_KIND,
            Param(
                "load_in_middle",
                "Whether a point load acts in the middle half of the span.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an even load",
            ),
            positive(
                "span", "Span of the beam, for the length of the stirrups at the ends of a low beam.", "m", "l_0", False
            ),
            positive(
                "thinnest_compression_bar",
                "Smallest diameter of the compression bars that the strength needs.",
                "mm",
                "d_1",
                False,
            ),
            positive("thickest_compression_bar", "Largest diameter of these bars.", "mm", "d_2", False),
            positive("compression_bars", "Number of these bars in one layer.", "1", "n_c", False),
            positive("stirrup_diameter", "Diameter of the chosen stirrups.", "mm", "d_v", False),
            positive("spacing", "Spacing of the chosen stirrups.", "mm", "s", False),
            Param(
                "legs",
                "Number of legs of one set of stirrups across the width.",
                unit="1",
                symbol="n",
                default=2.0,
                default_reason="one closed stirrup",
                hard_min=1.0,
                hard_max=12.0,
            ),
        ),
        outputs=(
            Output("largest_spacing", "Largest spacing.", "mm", "s_max"),
            Output("least_diameter", "Smallest diameter.", "mm", "d_min"),
            Output("minimum_ratio", "Smallest stirrup ratio.", "percent", "ρ_svm"),
            Output(
                "extent",
                "0: none needed, 1: only at the ends over a quarter of the span each, 2: over the whole beam.",
                "1",
                "k_e",
            ),
            Output("several_stirrups", "1: compression bars need more than one stirrup in a section.", "1", "k_m"),
            Output("end_length", "Length with stirrups at each end.", "m", "l_e"),
            Output("stirrup_ratio", "Ratio of the chosen stirrups.", "percent", "ρ_sv"),
            Output("shear_level", "Shear force over f_t·b·h_0.", "1", "r_v"),
        ),
        formulas=(
            "r_v = V/(f_t·b·h_0)",
            "s_max for r_v > 0.7: 150, 200, 250, 300 mm for h ≤ 300, 500, 800 mm and above",
            "s_max for r_v ≤ 0.7: 200, 300, 350, 400 mm",
            "compression bars: s_max ≤ 15·d_1 and 400 mm; more than 5 bars above 18 mm: 10·d_1",
            "d_min = 6 mm, 8 mm for h > 800 mm, d_2/4 with compression bars",
            "ρ_svm = 0.24·f_t/f_yv for r_v > 0.7, else 0",
            "ρ_sv = n·π·d_v²/(4·b·s), l_e = l_0/4",
        ),
        assumptions=("Compression bars count only when the strength in bending needs them.",),
        limitations=(
            SCOPE,
            "The strength in shear needs its own check (R-2102).",
            "Stirrups around compression bars must be closed, with straight ends of 5 diameters at the hooks.",
            "Torsion asks for more stirrups and hooks of 135° (R-2205).",
            "Laps of bars and the ends of frame beams in an earthquake need closer stirrups.",
        ),
        sources=(
            gb50010("9.2.9 and Table 9.2.9", "Rules for stirrups."),
            gb50010("6.3.4 and 6.3.7", "Shear force that the concrete carries alone."),
        ),
        related=(
            "mechanical/R-2102",
            "mechanical/R-2101",
            "mechanical/R-2205",
            "mechanical/R-2004",
        ),
        formula=_formula,
    )
)
