"""mechanical/C-8006 — Soil pressure below a machine foundation with the dynamic reduction factor (GB 50040)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, not_negative, positive
from ._machine import SCOPE, SOIL_CLASS

CALC_ID = "mechanical/C-8006"
_SETTLEMENT = {"1": 1.0, "2": 1.3, "3": 2.0, "4": 3.0}


def _formula(v, ctx):
    result = {}
    kind = v["machine"]
    if kind == "hammer":
        if v["acceleration"] is None or v["soil_class"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a hammer needs acceleration and soil_class.",
                hint="acceleration is that of the foundation, soil_class comes from Table 3.3.5.",
            )
        beta = _SETTLEMENT[v["soil_class"]]
        factor = 1.0 / (1.0 + beta * v["acceleration"] / 9.8)
        result["settlement_factor"] = beta
    else:
        factor = 0.8 if kind == "rotating" else 1.0
    allowable = factor * v["bearing_capacity"]
    use = 100.0 * v["pressure"] / allowable
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("pressure_exceeded", f"The pressure uses {use:.4g} % of the allowed value: make the base larger.")
    return {"utilization": use, "allowable_pressure": allowable, "reduction_factor": factor, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Soil pressure below a machine foundation with the dynamic reduction factor (GB 50040)",
        version="1.0.0",
        summary="Check of the mean static pressure below a machine foundation against the bearing capacity reduced for vibration, for rotating machines, forging hammers and others, to GB 50040-2020, 3.3.1 to 3.3.5.",
        keywords=(
            "machine foundation",
            "bearing capacity",
            "dynamic reduction factor",
            "forging hammer",
            "dynamic settlement",
            "动力机器基础",
            "动力折减系数",
            "动沉陷影响系数",
            "基底平均静压力",
            "锻锤基础",
            "地基承载力",
            "GB 50040",
        ),
        inputs=(
            Param("machine", "Kind of machine.", kind="choice", choices=("rotating", "hammer", "other")),
            positive(
                "pressure",
                "Mean static pressure below the base from the block, the soil on it, the machine and other loads.",
                "kPa",
                "p",
            ),
            positive(
                "bearing_capacity",
                "Characteristic bearing capacity, corrected for depth and width (C-2001).",
                "kPa",
                "f_a",
            ),
            not_negative("acceleration", "Acceleration of the foundation. For hammers only.", "m/s**2", "a", False),
            SOIL_CLASS,
        ),
        outputs=(
            Output("utilization", "Pressure over the allowed value.", "percent", "η"),
            Output("allowable_pressure", "Allowed mean pressure.", "kPa", "p_a"),
            Output("reduction_factor", "Reduction for vibration.", "1", "α_v"),
            Output(
                "settlement_factor", "Factor of the soil for settlement under vibration. For hammers only.", "1", "β_v"
            ),
        ),
        formulas=(
            "p ≤ p_a = α_v·f_a",
            "rotating: α_v = 0.8",
            "hammer: α_v = 1/(1 + β_v·a/g), g = 9.8 m/s²",
            "other: α_v = 1.0",
            "β_v = 1.0, 1.3, 2.0, 3.0 for soil class 1, 2, 3, 4",
            "η = p/p_a",
        ),
        assumptions=(
            "The pressure is the characteristic value from static loads only (3.3.2).",
            "For piles the class is that of the soil at their tips (3.3.4).",
        ),
        limitations=(
            SCOPE,
            "The table of soil classes (3.3.5) is a picture that the readable copy does not show. Read the class in the standard.",
            "The pressure at the edges from an eccentric load is not checked here (C-2004).",
        ),
        sources=(gb50040("3.3.1 to 3.3.5", "Pressure below the base, reduction factor and factor for settlement."),),
        related=(
            "mechanical/C-2001",
            "mechanical/C-8007",
            "mechanical/C-8405",
            "mechanical/C-8008",
        ),
        formula=_formula,
    )
)
