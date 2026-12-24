"""mechanical/C-3103 — Settlement of a footing from blow counts (Hough)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, gec6

CALC_ID = "mechanical/C-3103"
SCOPE = "Follows FHWA GEC 6 and the FHWA soils and foundations manual. The method tends to give more settlement than is measured."
CURVES = (
    ((4, 10, 20, 30, 40, 50, 55.5), (47, 59, 87, 126, 177, 245, 300)),
    ((4, 10, 20, 30, 40, 50, 60, 70, 75), (42, 54, 77, 102, 132, 168, 214, 269, 300)),
    ((4, 10, 20, 30, 40, 50, 60, 70, 80, 89), (37, 48, 69, 90, 114, 140, 170, 207, 251, 300)),
    ((4, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100), (33, 41.5, 58, 76.5, 96, 118, 141, 165, 191, 220, 252)),
    ((4, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100), (28, 36, 50, 64.5, 80, 95, 111, 129, 148, 168, 190)),
    ((4, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100), (22, 29, 41, 54.5, 69, 84, 99, 114, 129, 144, 160)),
)


def _index(blows, soil):
    """Bearing capacity index read from the curves of Hough; the last point of a curve holds beyond it."""
    xs, ys = CURVES[soil - 1]
    for x1, x2, y1, y2 in zip(xs, xs[1:], ys, ys[1:], strict=False):
        if blows <= x2:
            return y1 + (y2 - y1) * (blows - x1) / (x2 - x1)
    return float(ys[-1])


def _formula(v, ctx):
    settlement = largest = height = 0.0
    first = None
    for number, row in enumerate(v["layers"], 1):
        soil = row["soil"]
        if soil != int(soil) or not 1 <= soil <= 6:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: soil in layer {number} must be a whole number from 1 to 6.",
                hint="1 clean uniform medium sand, 2 well graded silty sand and gravel, 3 clean well graded sand, 4 well graded silty sand, 5 sandy clay, 6 inorganic silt.",
            )
        if row["thickness"] <= 0.0 or row["initial_stress"] <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: layer {number} needs a thickness and a stress above 0.",
                hint="Take the stress at the middle of the layer.",
            )
        blows = row["blows"]
        if v["blow_count"] == "measured":
            blows *= min(math.sqrt(95.76 / row["initial_stress"]), 2.0)
        if blows < 4.0 * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: layer {number} has fewer than 4 corrected blows, below the curves.",
                hint="Such loose or soft soil needs laboratory tests or ground improvement.",
            )
        index = _index(max(blows, 4.0), int(soil))
        part = 1000.0 * row["thickness"] / index * math.log10(1.0 + row["stress_increase"] / row["initial_stress"])
        settlement += part
        largest = max(largest, part)
        height += row["thickness"]
        if first is None:
            first = (blows, index, part)
    return {
        "settlement": settlement,
        "first_layer_settlement": first[2],
        "first_layer_blows": first[0],
        "first_layer_index": first[1],
        "largest_layer_settlement": largest,
        "total_thickness": height,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a footing from blow counts (Hough)",
        version="1.0.0",
        summary="Settlement of a footing on sand, silt or sandy clay from standard penetration tests with the bearing capacity index of Hough, as in FHWA GEC 6.",
        keywords=(
            "Hough method",
            "bearing capacity index",
            "SPT settlement",
            "standard penetration test",
            "settlement of sand",
            "footing settlement",
            "FHWA",
            "标贯沉降",
            "砂土沉降",
            "标准贯入击数",
            "承载指数",
            "Hough 法",
        ),
        inputs=(
            Param(
                "layers",
                "Soil layers below the base. Layers of up to 3 m give a good result.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    Param("thickness", "Thickness of the layer.", unit="m", symbol="H_i", hard_min=0.0),
                    Param(
                        "blows",
                        "Blows of the standard penetration test for 0.3 m, mean of the layer.",
                        unit="1",
                        symbol="N_i",
                        hard_min=0.0,
                    ),
                    Param(
                        "soil",
                        "Kind of soil: 1 clean uniform medium sand, 2 well graded silty sand and gravel, 3 clean well graded fine to coarse sand, 4 well graded fine to medium silty sand, 5 sandy clay, 6 inorganic silt.",
                        unit="1",
                        symbol="k_i",
                        hard_min=0.0,
                    ),
                    Param(
                        "initial_stress",
                        "Effective stress from the soil weight at the middle of the layer.",
                        unit="kPa",
                        symbol="σ_0i",
                        hard_min=0.0,
                    ),
                    Param(
                        "stress_increase",
                        "Stress from the footing at the middle of the layer, for example from C-1303.",
                        unit="kPa",
                        symbol="Δσ_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "blow_count",
                "Whether the blows are as measured (corrected for energy only) or already corrected for the overburden.",
                kind="choice",
                choices=("measured", "corrected"),
            ),
        ),
        outputs=(
            Output("settlement", "Settlement of the footing.", "mm", "s"),
            Output("first_layer_settlement", "Part of the first layer.", "mm", "s_1"),
            Output("first_layer_blows", "Corrected blows of the first layer.", "1", "N_c1"),
            Output("first_layer_index", "Bearing capacity index of the first layer.", "1", "C_1"),
            Output("largest_layer_settlement", "Largest part of one layer.", "mm", "s_m"),
            Output("total_thickness", "Thickness of all layers.", "m", "H"),
        ),
        formulas=(
            "N_ci = N_i·√(95.76/σ_0i), at most 2·N_i; N_ci = N_i when corrected",
            "C_i from the curve of the soil at N_ci",
            "s_i = H_i/C_i·lg((σ_0i + Δσ_i)/σ_0i)",
            "s = Σ s_i",
        ),
        assumptions=(
            "The curves of Hough were read from the figure of GEC 6, to about two percent. Between the points they are straight.",
            "Beyond the end of a curve its last value is used, which is on the safe side.",
        ),
        limitations=(
            SCOPE,
            "For sand, silt and lean clay without much organic matter. Soft or plastic clay needs consolidation tests (C-3105).",
            "Records show that the method overestimates the settlement of sand, often by a factor of about two.",
            "The effect of time and of vibration is not included.",
        ),
        sources=(
            gec6(
                "5.3.4.1, Figure 5-19; Appendix B",
                "Formula, correction of the blows, curves, and a worked example of a bridge pier.",
            ),
            fhwa_soils("Appendix A.7", "Example of a layer of 11 ft with 0.90 in."),
        ),
        related=(
            "mechanical/C-3102",
            "mechanical/C-3104",
            "mechanical/C-1303",
        ),
        formula=_formula,
    )
)
