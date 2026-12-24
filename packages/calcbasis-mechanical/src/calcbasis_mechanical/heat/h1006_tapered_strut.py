"""mechanical/H-1006 — heat flow along a strut of changing section."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FOURIER, positive, temperature

CALC_ID = "mechanical/H-1006"


def _formula(v, ctx):
    a1, a2 = v["area_1"], v["area_2"]
    if v["taper"] == "diameter":
        area = math.sqrt(a1) * math.sqrt(a2)
        middle = math.sqrt(a2) / (math.sqrt(a1) + math.sqrt(a2))
    elif abs(a2 / a1 - 1.0) < 1e-6:
        area, middle = (a1 + a2) / 2.0, 0.5
    else:
        log = math.log(a2 / a1)
        area, middle = (a2 - a1) / log, math.log((1.0 + a2 / a1) / 2.0) / log
    resistance = v["length"] / 1000.0 / (v["conductivity"] * area * 1e-6)
    drop = v["temperature_1"] - v["temperature_2"]
    flow = drop / resistance
    if abs(math.sqrt(a1) - math.sqrt(a2)) > 0.6 * v["length"]:
        ctx.warn("steep_taper", "The sides are steep: the heat no longer flows along the axis only.")
    return {
        "equivalent_area": area,
        "resistance": resistance,
        "heat_flow": flow,
        "total_heat_flow": flow * v["count"],
        "largest_flux": flow / (min(a1, a2) * 1e-6),
        "middle_temperature": v["temperature_1"] - middle * drop,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat flow along a tapered strut, leg or hanger",
        version="1.0.0",
        summary=(
            "Heat flow along supports whose cross section changes from one end to the other, for a linear change "
            "of the diameter (cone) or of the area (wedge), with the equivalent constant area and the temperature "
            "halfway."
        ),
        keywords=(
            "tapered strut conduction",
            "variable cross section conduction",
            "cone conduction",
            "support leg heat loss",
            "hanger heat leak",
            "变截面导热",
            "锥形支腿导热",
            "吊杆散热",
            "支座漏热",
        ),
        inputs=(
            Param(
                "taper",
                "What changes linearly along the length: the diameter of a cone, or the area of a wedge.",
                kind="choice",
                choices=("diameter", "area"),
            ),
            positive("area_1", "Cross section at end 1.", "mm**2", "A_1"),
            positive("area_2", "Cross section at end 2.", "mm**2", "A_2"),
            positive("length", "Length between the ends.", "mm", "L"),
            positive("conductivity", "Mean thermal conductivity.", "W/(m*K)", "k"),
            temperature("temperature_1", "Temperature at end 1.", "t_1"),
            temperature("temperature_2", "Temperature at end 2.", "t_2"),
            Param(
                "count",
                "Number of equal supports.",
                unit="1",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one support",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("equivalent_area", "Constant cross section that conducts the same heat.", "mm**2", "A_e"),
            Output("resistance", "Resistance of one support.", "K/W", "R_s"),
            Output("heat_flow", "Heat flow along one support from end 1 to end 2.", "W", "Q_1"),
            Output("total_heat_flow", "Heat flow along all supports.", "W", "Q"),
            Output("largest_flux", "Heat flux at the smaller end.", "W/m**2", "q_m"),
            Output("middle_temperature", "Temperature halfway along the length.", "degC", "t_m"),
        ),
        formulas=(
            "A_e = √(A_1·A_2) (diameter), (A_2 − A_1)/ln(A_2/A_1) (area)",
            "R_s = L/(k·A_e), Q_1 = (t_1 − t_2)/R_s, Q = n·Q_1",
            "q_m = Q_1/min(A_1, A_2)",
            "t_m = t_1 − f_m·(t_1 − t_2)",
            "f_m = √A_2/(√A_1 + √A_2) (diameter), ln((A_1 + A_2)/(2·A_1))/ln(A_2/A_1) (area)",
        ),
        assumptions=(
            "Steady heat flow along the axis with one temperature in each cross section.",
            "No heat passes through the sides.",
        ),
        limitations=(
            (
                "The slope of the sides should be small. Heat exchanged along the sides is in mechanical/H-1306 for a "
                "constant section."
            ),
        ),
        sources=(FOURIER,),
        related=(
            "mechanical/H-1001",
            "mechanical/H-1306",
        ),
        formula=_formula,
    )
)
