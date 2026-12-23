"""mechanical/C-4201 — Soil pressure and critical sections of a pad footing (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import SCOPE_CODES as SCOPE
from ._codes import aci318
from ._gb import not_negative, positive

CALC_ID = "mechanical/C-4201"


def _formula(v, ctx):
    c1, c2 = v["column_length"], v["column_width"]
    if v["column_shape"] == "rectangle":
        if c1 is None or c2 is None or v["column_area"] is not None:
            raise CalcError(
                "missing_input" if c1 is None or c2 is None else "invalid_value",
                f"{CALC_ID}: a rectangular column needs column_length and column_width, and no column_area.",
                hint="Use column_shape polygon_or_circle to give the area.",
            )
    else:
        if v["column_area"] is None or c1 is not None or c2 is not None:
            raise CalcError(
                "missing_input" if v["column_area"] is None else "invalid_value",
                f"{CALC_ID}: a round or regular many-sided column needs only its column_area.",
                hint="The area of a round column is π·D²/4.",
            )
        c1 = c2 = math.sqrt(v["column_area"])
    b, length, d = v["width"], v["length"], v["effective_depth"] / 1000.0
    a1, a2 = c1 / 1000.0, c2 / 1000.0
    if a1 >= length or a2 >= b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column must be smaller than the footing.",
            hint="width and length are in m, the column sizes in mm unless you give other units.",
        )
    dead, live = v["dead_load"], v["live_load"]
    area = b * length
    factored = 1.4 * dead + 1.7 * live
    within = min(a1 + d, length) * min(a2 + d, b)
    result = {
        "factored_load": factored,
        "factored_pressure": factored / area,
        "service_pressure": (dead + live) / area,
        "square_length": c1,
        "square_width": c2,
        "moment_overhang_l": (length - a1) / 2.0,
        "moment_overhang_b": (b - a2) / 2.0,
        "shear_overhang_l": max((length - a1) / 2.0 - d, 0.0),
        "shear_overhang_b": max((b - a2) / 2.0 - d, 0.0),
        "punching_perimeter": 2.0 * (a1 + a2 + 2.0 * d),
        "punching_force": factored * (1.0 - within / area),
    }
    allowed = v["net_allowable_pressure"]
    if allowed is not None:
        result["needed_area"] = (dead + live) / allowed
        result["soil_utilization"] = 100.0 * result["service_pressure"] / allowed
        if result["soil_utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "soil_pressure_exceeded", f"The footing needs at least {result['needed_area']:.4g} m² of base area."
            )
    if min((length - a1) / 2.0, (b - a2) / 2.0) <= d / 2.0:
        ctx.warn(
            "thick_footing", "The perimeter for punching reaches the edge of the footing, so punching cannot happen."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Soil pressure and critical sections of a pad footing (ACI 318-95)",
        version="1.0.0",
        summary="Size of a pad footing from the loads without factors, soil pressure with load factors, and the places where moment and shear are checked, for square, round and other columns, to ACI 318-95, chapter 15.",
        keywords=(
            "pad footing",
            "isolated footing",
            "spread footing",
            "critical section",
            "factored soil pressure",
            "ACI 318",
            "equivalent square column",
            "独立基础",
            "临界截面",
            "基础净反力",
            "美标基础",
            "圆柱等效方柱",
        ),
        inputs=(
            not_negative("dead_load", "Dead load of the column, without load factor.", "kN", "D"),
            not_negative("live_load", "Live load of the column, without load factor.", "kN", "L_l"),
            positive("width", "Width of the footing.", "m", "B"),
            positive("length", "Length of the footing.", "m", "L"),
            positive("effective_depth", "Effective depth of the footing.", "mm", "d"),
            Param(
                "column_shape",
                "Section of the column.",
                kind="choice",
                choices=("rectangle", "polygon_or_circle"),
                default="rectangle",
                default_reason="most columns are rectangular",
            ),
            positive("column_length", "Side of the column along the length of the footing.", "mm", "c_1", False),
            positive("column_width", "Side of the column along the width of the footing.", "mm", "c_2", False),
            positive("column_area", "Area of a round or regular many-sided column.", "mm**2", "A_c", False),
            positive(
                "net_allowable_pressure",
                "Allowable soil pressure less the weight of the footing and the soil on it.",
                "kPa",
                "q_a",
                False,
            ),
        ),
        outputs=(
            Output("factored_pressure", "Net soil pressure with load factors.", "kPa", "q_u"),
            Output("factored_load", "Load with load factors.", "kN", "P_u"),
            Output("service_pressure", "Net soil pressure without load factors.", "kPa", "q_s"),
            Output("needed_area", "Base area that the soil needs.", "m**2", "A_req"),
            Output("soil_utilization", "Service pressure over the allowable net pressure.", "percent", "η_s"),
            Output(
                "square_length",
                "Side of the column along the length, or of the square that stands for it.",
                "mm",
                "c_1e",
            ),
            Output("square_width", "Side of the column along the width, or of the same square.", "mm", "c_2e"),
            Output("moment_overhang_l", "Overhang from the section for the moment, along the length.", "m", "l_1"),
            Output("moment_overhang_b", "The same along the width.", "m", "l_2"),
            Output("shear_overhang_l", "Overhang from the section for one-way shear, along the length.", "m", "l_v1"),
            Output("shear_overhang_b", "The same along the width.", "m", "l_v2"),
            Output("punching_perimeter", "Perimeter for two-way shear, at d/2 from the column.", "m", "b_0"),
            Output("punching_force", "Load that this perimeter carries.", "kN", "V_u"),
        ),
        formulas=(
            "P_u = 1.4·D + 1.7·L_l, q_u = P_u/(B·L)",
            "q_s = (D + L_l)/(B·L), A_req = (D + L_l)/q_a, η_s = q_s/q_a",
            "round or many-sided column: c_1e = c_2e = √A_c",
            "l_1 = (L − c_1e)/2, l_2 = (B − c_2e)/2, l_v1 = l_1 − d, l_v2 = l_2 − d",
            "b_0 = 2·(c_1e + c_2e + 2·d)",
            "V_u = P_u − q_u·(c_1e + d)·(c_2e + d)",
        ),
        assumptions=(
            "The column stands in the middle of the footing and the load is centred.",
            "The weight of the footing and of the soil on it causes no shear and no moment.",
        ),
        limitations=(
            SCOPE,
            "Wind and earthquake need the further load combinations of 9.2.",
            "Below a column with a steel base plate the sections lie halfway between the column face and the edge of the plate: enter this middle line as the column size.",
            "Below a masonry wall see mechanical/C-4006.",
        ),
        sources=(aci318("9.2.1, 11.12.1, 15.2 to 15.5", "Loads, base area and critical sections."),),
        related=(
            "mechanical/C-4202",
            "mechanical/C-4203",
            "mechanical/C-4204",
            "mechanical/C-4006",
        ),
        formula=_formula,
    )
)
