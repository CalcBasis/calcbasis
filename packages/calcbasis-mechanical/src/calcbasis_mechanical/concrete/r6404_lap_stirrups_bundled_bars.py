"""mechanical/R-6404 — Stirrups in a lap zone and bundled bars (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-6404"


def _formula(v, ctx):
    d, count = v["bar_diameter"], v["bars_in_bundle"]
    most = 3 if d <= 28.0 else 2 if d < 36.0 else 1
    if count > most:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at most {most:.0f} bar(s) of {d:.4g} mm may stand in one bundle.",
            hint="4.2.7: up to 28 mm three bars, 32 mm two, from 36 mm no bundle.",
        )
    thin = v["smallest_diameter"] if v["smallest_diameter"] is not None else d
    if thin > d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: smallest_diameter must not be above bar_diameter.",
            hint="bar_diameter is the thickest bar of the lap.",
        )
    equal = math.sqrt(count) * d
    small = math.sqrt(count) * thin
    beam = v["member"] == "beam_column"
    spacing = min((5.0 if beam else 10.0) * small, 100.0)
    length = v["lap_length"]
    needed = math.ceil(length / spacing * (1.0 - 1e-9)) + 1
    result = {
        "equivalent_diameter": equal,
        "stirrup_diameter": equal / 4.0,
        "largest_spacing": spacing,
        "stirrup_count": float(needed),
        "bundle_area": count * math.pi * d**2 / 4.0,
    }
    if beam:
        extra = 4 if v["compression"] == "yes" and equal > 25.0 else 0
        result |= {"end_stirrups": float(extra), "total_count": float(needed + extra)}
    if equal > 28.0 or (equal > 25.0 and v["compression"] == "no"):
        ctx.warn(
            "lap_not_advised",
            "8.4.2 advises against laps of bars above 25 mm in tension and above 28 mm in compression. Weld them or use couplers.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stirrups in a lap zone and bundled bars (GB/T 50010)",
        version="1.0.0",
        summary="Equivalent diameter of a bundle of bars, and the least diameter, spacing and number of stirrups along a lap splice.",
        keywords=(
            "lap splice",
            "lap zone stirrups",
            "bundled bars",
            "equivalent diameter",
            "GB/T 50010",
            "搭接区箍筋",
            "并筋",
            "等效直径",
            "绑扎搭接",
            "横向构造钢筋",
        ),
        inputs=(
            positive("bar_diameter", "Diameter of the thickest bar in the lap.", "mm", "d"),
            positive(
                "smallest_diameter", "Diameter of the thinnest bar in the lap. Left out: the same.", "mm", "d_1", False
            ),
            Param(
                "bars_in_bundle",
                "Number of bars that touch each other in one bundle.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
                default=1,
                default_reason="single bars",
            ),
            positive("lap_length", "Length of the lap.", "mm", "l_l"),
            Param(
                "member",
                "beam_column: beams, columns and braces. slab_wall: slabs and walls.",
                kind="choice",
                choices=("beam_column", "slab_wall"),
                default="beam_column",
                default_reason="laps with stirrups",
            ),
            Param(
                "compression",
                "Are the bars in compression?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="tension bars",
            ),
        ),
        outputs=(
            Output("equivalent_diameter", "Diameter of one bar with the area of the bundle.", "mm", "d_eq"),
            Output("stirrup_diameter", "Least diameter of the stirrups or cross bars.", "mm", "d_v"),
            Output("largest_spacing", "Largest spacing along the lap.", "mm", "s"),
            Output("stirrup_count", "Number of stirrups along the lap, one at each end.", "1", "n_v"),
            Output("end_stirrups", "Extra stirrups just outside the lap, two at each end within 100 mm.", "1", "n_e"),
            Output("total_count", "All stirrups of the lap.", "1", "n_t"),
            Output("bundle_area", "Area of the bundle.", "mm**2", "A_b"),
        ),
        formulas=(
            "d_eq = √n·d",
            "d_v = d_eq/4",
            "s = min(5·d_eq1, 100 mm) for beams and columns, min(10·d_eq1, 100 mm) for slabs and walls, d_eq1 = √n·d_1",
            "n_v = ⌈l_l/s⌉ + 1",
            "n_e = 4 for compression bars with d_eq > 25 mm, else 0",
        ),
        assumptions=("The bars of a bundle have the same diameter.",),
        limitations=(
            SCOPE,
            "The length of the lap comes from 8.4.3 to 8.4.5.",
            "The rule for beams and columns is 8.4.6. For slabs and walls the page uses the rule of 8.3.1 for anchorages with a cover up to 5·d.",
            "Laps in the end zone of a frame member need closer stirrups in an earthquake (11.3 and 11.4).",
        ),
        sources=(
            gb50010("4.2.7", "Bundled bars."),
            gb50010("8.3.1, 8.4.2, 8.4.6", "Cross bars along a lap."),
        ),
        related=(
            "mechanical/R-6403",
            "mechanical/R-6601",
        ),
        formula=_formula,
    )
)
