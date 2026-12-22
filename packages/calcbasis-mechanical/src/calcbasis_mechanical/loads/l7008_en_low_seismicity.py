"""mechanical/L-7008 — low and very low seismicity, EN 1998-1 3.2.1(4) and (5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_seismic import GRAVITY, GROUND_ACCELERATION, en1998_1

CALC_ID = "mechanical/L-7008"

# criterion -> (very low, low), as multiples of g
LIMIT = {"ground_acceleration": (0.04, 0.08), "with_soil_factor": (0.05, 0.10)}


def _formula(v, ctx):
    very_low, low = (x * GRAVITY for x in LIMIT[v["criterion"]])
    soil = v["soil_factor"] if v["criterion"] == "with_soil_factor" else 1.0
    value = v["ground_acceleration"] * soil
    if value <= very_low * (1.0 + 1e-9):
        index = 0
        ctx.warn("very_low_seismicity", "Very low seismicity: the provisions of EN 1998 need not be observed.")
    elif value <= low * (1.0 + 1e-9):
        index = 1
        ctx.warn("low_seismicity", "Low seismicity: reduced or simplified design may be used for some structures.")
    else:
        index = 2
    return {
        "seismicity_index": index,
        "compared_acceleration": value,
        "low_threshold": low,
        "very_low_threshold": very_low,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Low and very low seismicity check (EN 1998-1)",
        version="1.0.0",
        summary="Whether a site is a case of low or very low seismicity by EN 1998-1 3.2.1(4) and (5), from a_g or a_g S and the recommended thresholds 0.08 g, 0.10 g, 0.04 g and 0.05 g.",
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "low seismicity",
            "very low seismicity",
            "seismic design required",
            "欧标低地震区",
            "极低地震区",
            "要不要按欧标抗震设计",
        ),
        inputs=(
            GROUND_ACCELERATION,
            Param(
                "criterion",
                "Compare a_g on type A ground, or a_g S. The National Annex says which.",
                kind="choice",
                choices=tuple(LIMIT),
                default="with_soil_factor",
                default_reason="Uses the real ground of the site.",
            ),
            Param(
                "soil_factor",
                "Soil factor of the ground type (mechanical/L-7003), for criterion with_soil_factor.",
                symbol="S",
                hard_min=0.5,
                hard_max=3.0,
                default=1.0,
                default_reason="Ground type A.",
            ),
        ),
        outputs=(
            Output("seismicity_index", "0 = very low, 1 = low, 2 = neither.", "1", "class"),
            Output("compared_acceleration", "Acceleration compared with the thresholds.", "m/s^2", "a"),
            Output("low_threshold", "Upper limit of low seismicity.", "m/s^2", "a_low"),
            Output("very_low_threshold", "Upper limit of very low seismicity.", "m/s^2", "a_very low"),
        ),
        formulas=(
            "low: a_g ≤ 0.08 g or a_g S ≤ 0.10 g",
            "very low: a_g ≤ 0.04 g or a_g S ≤ 0.05 g",
        ),
        assumptions=(
            "The thresholds are taken with g = 9.80665 m/s²; the code prints them rounded to 0.78, 0.98, 0.39 and 0.49 m/s².",
        ),
        limitations=("The National Annex selects the criterion, the thresholds and the structures concerned.",),
        sources=(en1998_1("3.2.1(4) and (5), Notes", "Thresholds 0.08 g, 0.10 g, 0.04 g and 0.05 g."),),
        related=(
            "mechanical/L-7002",
            "mechanical/L-7003",
        ),
        formula=_formula,
    )
)
