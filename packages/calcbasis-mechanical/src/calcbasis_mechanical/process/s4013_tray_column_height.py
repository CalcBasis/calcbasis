"""mechanical/S-4013 — height of a tray column."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, TRIESTE, positive

CALC_ID = "mechanical/S-4013"


def _formula(v, ctx):
    wide = v["wide_gaps"]
    gaps = v["trays"] - 1.0
    if wide > gaps:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there are only {gaps:g} gaps between the trays.",
            hint="Lower wide_gaps; it counts the gaps with a manhole or feed inlet among them.",
        )
    if wide > 0.0 and v["wide_spacing"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: wide_gaps needs wide_spacing.",
            hint="Give the distance between the trays at the manholes and feeds.",
        )
    if v["bottom_flow"] > 0.0 and v["residence_time"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: bottom_flow needs residence_time.",
            hint="Give the minutes that the sump shall hold the bottom product.",
        )
    stack = ((gaps - wide) * v["tray_spacing"] + wide * (v["wide_spacing"] or 0.0)) / 1000.0
    volume = v["bottom_flow"] / 60.0 * (v["residence_time"] or 0.0)
    sump = 4.0 * volume / (math.pi * v["column_diameter"] ** 2)
    height = stack + v["top_space"] + v["bottom_space"] + sump
    ratio = height / v["column_diameter"]
    return {
        "height": height,
        "tray_section": stack,
        "sump_level": sump,
        "sump_volume": volume,
        "slenderness": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Height of a tray column between the tangent lines",
        version="1.0.0",
        summary=(
            "Height of a column from the number of trays and their spacing, wider gaps at manholes and feeds, the "
            "space above the top tray, the space below the bottom tray and the liquid held in the sump."
        ),
        keywords=(
            "column height",
            "tower height",
            "number of trays height",
            "tray spacing height",
            "column sump volume",
            "bottom residence time",
            "tangent to tangent height",
            "塔高",
            "塔高计算",
            "塔釜容积",
            "塔釜停留时间",
            "板式塔高度",
        ),
        inputs=(
            positive("trays", "Number of actual trays.", "1", "N", whole=True),
            positive("tray_spacing", "Usual distance between the trays.", "mm", "H_t"),
            positive("column_diameter", "Inside diameter of the column at the sump.", "m", "D"),
            Param(
                "wide_gaps",
                "Number of gaps between trays that are wider, for manholes or feeds.",
                symbol="n_w",
                required=False,
                default=0.0,
                default_reason="all gaps are equal",
                hard_min=0.0,
                whole=True,
            ),
            positive(
                "wide_spacing",
                "Distance between the trays at those gaps; needed with wide_gaps.",
                "mm",
                "H_w",
                required=False,
            ),
            positive(
                "top_space",
                "Height above the top tray up to the tangent line.",
                "m",
                "Z_t",
                required=False,
                default=1.0,
                default_reason="guide value of the lecture slides",
            ),
            positive(
                "bottom_space",
                "Height from the highest sump level to the bottom tray.",
                "m",
                "Z_b",
                required=False,
                default=2.0,
                default_reason="guide value of the lecture slides, 2 to 3 m",
            ),
            Param(
                "bottom_flow",
                "Liquid leaving the bottom, for the sump.",
                unit="m**3/h",
                symbol="Q_b",
                required=False,
                default=0.0,
                default_reason="no liquid held in the sump",
                hard_min=0.0,
            ),
            positive(
                "residence_time",
                "Time the sump holds that flow; needed with bottom_flow.",
                "min",
                "t_b",
                required=False,
            ),
        ),
        outputs=(
            Output("height", "Height between the tangent lines.", "m", "Z"),
            Output("tray_section", "Height from the bottom to the top tray.", "m", "Z_N"),
            Output("sump_level", "Height of the liquid in the sump above the tangent line.", "m", "h_s"),
            Output("sump_volume", "Liquid held in the sump, without the head.", "m**3", "V_s"),
            Output("slenderness", "Height over diameter.", "1", "x_Z"),
        ),
        formulas=(
            "Z_N = (N − 1 − n_w)·H_t + n_w·H_w",
            "V_s = Q_b·t_b, h_s = 4·V_s/(π·D²)",
            "Z = Z_N + Z_t + Z_b + h_s",
            "x_Z = Z/D",
        ),
        assumptions=(("One diameter over the whole height; the volume in the bottom head is not counted."),),
        limitations=(
            ("Slender columns need a check for wind and vibration."),
            ("The skirt, the heads and a reboiler level are not part of the height."),
        ),
        sources=(
            TRIESTE,
            MECHANICS,
        ),
        related=(
            "mechanical/S-4010",
            "mechanical/S-4001",
            "mechanical/S-1103",
        ),
        formula=_formula,
    )
)
