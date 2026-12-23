"""mechanical/C-4507 — Starter bars of a column in its footing (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, STEEL, gb50010
from ._gb import SCOPE, gb50007, positive
from .c1411_anchorage_lap import _formula as anchorage

CALC_ID = "mechanical/C-4507"

_SEISMIC = {"none": 1.0, "one": 1.15, "two": 1.15, "three": 1.05, "four": 1.0}


def _formula(v, ctx):
    d, height, below = v["bar_diameter"], v["footing_height"], v["bottom_cover"]
    room = height - below
    if room <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bottom_cover must be less than footing_height.",
            hint="It goes from the bottom of the footing to the foot of the starter bars.",
        )
    basic = anchorage({**v, "cover": None, "disturbed": "no", "stress_share": 100.0, "lap_share": 50.0}, ctx)
    length = basic["anchorage_length"]
    needed = _SEISMIC[v["seismic_grade"]] * length
    result = {
        "seismic_length": needed,
        "anchorage_length": length,
        "available_length": room,
        "straight_minimum": 20.0 * d,
        "height_for_straight": needed + below,
        "straight_utilization": 100.0 * needed / room,
    }
    if room >= needed * (1.0 - 1e-9):
        result["bar_end"] = 1.0
        free = height >= (1200.0 if v["compression"] == "small_eccentricity" else 1400.0) * (1.0 - 1e-9)
        result["corner_bars_only"] = 1.0 if free else 0.0
    elif room >= 20.0 * d * (1.0 - 1e-9):
        result["bar_end"] = 2.0
        result["bend_length"] = max(needed - room, 150.0)
    else:
        result["bar_end"] = 3.0
        ctx.warn(
            "footing_too_thin",
            f"The straight part must be at least 20 bar diameters, {20.0 * d:.4g} mm. Use thinner bars or a higher footing.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Starter bars of a column in its footing (GB 50007)",
        version="1.0.0",
        summary="Anchorage of the column bars in a footing with the earthquake factor, whether they fit straight or need a bend, and which of them must reach the bottom bars, to GB 50007-2011, 8.2.2 and 8.2.3.",
        keywords=(
            "starter bars",
            "column dowels",
            "anchorage in footing",
            "seismic anchorage",
            "柱插筋",
            "基础插筋",
            "抗震锚固长度",
            "laE",
            "弯折长度",
            "GB 50007",
        ),
        inputs=(
            positive(
                "bar_diameter",
                "Diameter of the column bars. The starter bars have the same size, number and grade.",
                "mm",
                "d",
                hard_max=50.0,
                range_reason="the standard covers bars up to 50 mm",
            ),
            Param("concrete", "Strength grade of the footing concrete.", kind="choice", choices=tuple(CONCRETE)),
            Param(
                "steel",
                "Grade of the bars.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade",
            ),
            positive("footing_height", "Height of the footing at the column.", "mm", "h"),
            positive(
                "bottom_cover",
                "Distance from the bottom of the footing to the foot of the starter bars, which stand on the bottom bars.",
                "mm",
                "a_s",
            ),
            Param(
                "seismic_grade",
                "Seismic grade of the column.",
                kind="choice",
                choices=("none", "one", "two", "three", "four"),
                default="none",
                default_reason="no earthquake design is asked for",
            ),
            Param(
                "compression",
                "Compression in the column with small eccentricity (or none), or with large eccentricity.",
                kind="choice",
                choices=("small_eccentricity", "large_eccentricity"),
                default="large_eccentricity",
                default_reason="the stricter case",
            ),
            Param(
                "coating",
                "Coating of the bars.",
                kind="choice",
                choices=("none", "epoxy"),
                default="none",
                default_reason="most bars have no coating",
            ),
        ),
        outputs=(
            Output("bar_end", "1: straight bars fit. 2: they need a bend. 3: the footing is too thin.", "1", "m"),
            Output("seismic_length", "Needed anchorage length, with the earthquake factor.", "mm", "l_aE"),
            Output("anchorage_length", "Anchorage length without earthquake.", "mm", "l_a"),
            Output("available_length", "Straight length in the footing.", "mm", "l_s"),
            Output("bend_length", "Length of the bend in case 2.", "mm", "l_w"),
            Output("straight_minimum", "Smallest straight length with a bend.", "mm", "l_min"),
            Output("height_for_straight", "Footing height from which straight bars fit.", "mm", "h_l"),
            Output("straight_utilization", "Needed over straight length.", "percent", "η"),
            Output(
                "corner_bars_only",
                "1: only the corner bars must reach the bottom bars, the others may end at l_aE. 0: all must.",
                "1",
                "m_c",
            ),
        ),
        formulas=(
            "l_a from GB/T 50010, 8.3.1, see mechanical/C-1411",
            "l_aE = 1.15·l_a (grades one and two), 1.05·l_a (three), l_a (four)",
            "l_s = h − a_s, η = l_aE/l_s, h_l = l_aE + a_s",
            "η above 100 %: l_s ≥ l_min = 20·d and l_w = max(l_aE − l_s, 150 mm)",
            "m_c = 1 for h ≥ 1200 mm (small eccentricity) or 1400 mm (large)",
        ),
        assumptions=("The column bars are used to their full strength.",),
        limitations=(
            SCOPE,
            "Even where straight bars fit, the code wants a hook at the foot of the bars that stand on the bottom mesh.",
            "The laps of the starter bars with the column bars follow GB/T 50010, 8.4 and 11.1.7, see mechanical/C-1411.",
            "For the bars of precast columns in a socket see mechanical/C-4504.",
        ),
        sources=(
            gb50007("8.2.2 and 8.2.3", "Anchorage of column bars and starter bars."),
            gb50010("8.3.1", "Anchorage length."),
        ),
        related=(
            "mechanical/C-1411",
            "mechanical/C-4504",
            "mechanical/C-4106",
            "mechanical/C-4204",
        ),
        formula=_formula,
    )
)
