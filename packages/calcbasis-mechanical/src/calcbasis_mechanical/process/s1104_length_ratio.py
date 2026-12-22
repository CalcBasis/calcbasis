"""mechanical/S-1104 — length to diameter ratio by pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, RATIO_BANDS, RATIO_LINES, positive

CALC_ID = "mechanical/S-1104"

PSI = 6.894757293168361  # kPa


def usual_ratio(gauge):
    """Middle value and range of L/D for a gauge pressure in kPa."""
    psi = gauge / PSI
    if psi <= 250.0:
        return 1.5 + 1.5 * psi / 250.0, (1.5, 3.0)
    if psi <= 500.0:
        return 2.0 + psi / 250.0, (3.0, 4.0)
    return 5.0, (4.0, 6.0)


def _diameter(volume, ratio):
    return (4.0 * volume / (math.pi * (ratio + 1.0 / 3.0))) ** (1.0 / 3.0)


def _formula(v, ctx):
    ratio, (low, high) = usual_ratio(v["pressure"])
    out = {"usual_ratio": ratio, "least_ratio": low, "greatest_ratio": high}
    volume, given = v["volume"], v["diameter"]
    if given is not None and volume is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: volume is needed to check a diameter.",
            hint="Give the volume of the vessel with its heads.",
        )
    if volume is None:
        return out
    d = _diameter(volume, ratio)
    if given is not None:
        d = given / 1000.0
        ratio = 4.0 * volume / (math.pi * d**3) - 1.0 / 3.0
        if ratio <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the two heads alone hold more than the volume. No result is returned.",
                hint="Take a smaller diameter.",
            )
        if not low * (1.0 - 1e-9) <= ratio <= high * (1.0 + 1e-9):
            ctx.warn("unusual_ratio", f"L/D is {ratio:.3g}; {low:g} to {high:g} is usual at this pressure.")
    out["diameter"] = d * 1000.0
    out["length"] = ratio * d
    out["ratio"] = ratio
    out["slender_diameter"] = _diameter(volume, high) * 1000.0
    out["stout_diameter"] = _diameter(volume, low) * 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Usual length to diameter ratio of a vessel by pressure",
        version="1.0.0",
        summary=(
            "Usual ratio of length to diameter of a separator or drum for its pressure, and the diameter and "
            "length that a given volume then has. Checks a chosen diameter as well."
        ),
        keywords=(
            "L/D ratio by pressure",
            "separator length to diameter",
            "slenderness ratio vessel",
            "drum proportions",
            "vessel aspect ratio",
            "长径比",
            "长径比推荐范围",
            "分离器长径比",
            "容器高径比",
            "按压力选长径比",
        ),
        inputs=(
            Param(
                "pressure", "Design or operating pressure above the atmosphere.", unit="kPa", symbol="p", hard_min=0.0
            ),
            positive(
                "volume", "Volume of the vessel with its two 2:1 semi-ellipsoidal heads.", "m**3", "V", required=False
            ),
            positive("diameter", "Inside diameter of your choice, to check it.", "mm", "D_g", required=False),
        ),
        outputs=(
            Output("usual_ratio", "Usual ratio of the length between the head seams to the diameter.", "1", "x_u"),
            Output("least_ratio", "Lower end of the usual range.", "1", "x_1"),
            Output("greatest_ratio", "Upper end of the usual range.", "1", "x_2"),
            Output("diameter", "Inside diameter.", "mm", "D"),
            Output("length", "Length between the head seams.", "m", "L"),
            Output("ratio", "Ratio of this vessel.", "1", "x"),
            Output("slender_diameter", "Diameter at the upper end of the range.", "mm", "D_2"),
            Output("stout_diameter", "Diameter at the lower end of the range.", "mm", "D_1"),
        ),
        formulas=(
            "x_u = 1.5 + 1.5·p/250 psi, 1.5 … 3 (p ≤ 250 psi)",
            "x_u = 2 + p/250 psi, 3 … 4 (p ≤ 500 psi)",
            "x_u = 5, 4 … 6 (p > 500 psi)",
            "V = π·D²·L/4 + π·D³/12, x = L/D",
            "D = [4·V/(π·(x + 1/3))]^(1/3), D_1 = D(x_1), D_2 = D(x_2)",
        ),
        assumptions=(("Vessels with heavier walls get slender, because the diameter sets the wall thickness."),),
        limitations=(
            ("This is a habit of design and not a limit. The lightest vessel follows from mechanical/S-1105."),
            ("The gas velocity, the levels and the space on site can ask for another shape."),
        ),
        sources=(
            RATIO_LINES,
            RATIO_BANDS,
            MECHANICS,
        ),
        related=(
            "mechanical/S-1105",
            "mechanical/S-2002",
            "mechanical/S-1103",
        ),
        formula=_formula,
    )
)
