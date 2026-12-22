"""mechanical/F-1105 — viscosity of hydraulic oil under pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import pressure
from ._oil import positive

CALC_ID = "mechanical/F-1105"

IMD_PRESSURE = Source(
    title="Hydraulic oil viscosity at extreme pressure: 12,000 psi calculations",
    publisher="Industrial Monitor Direct",
    license_status="method_cited",
    url="https://industrialmonitordirect.com/blogs/knowledgebase/"
    "hydraulic-oil-viscosity-at-extreme-pressure-12000-psi-calculations",
    note="Read for the rule that the viscosity of mineral oil doubles about every 350 bar and for its table at "
    "12 000 psi: 7, 15, 32 and 46 mm²/s become 36, 77, 164 and 236 mm²/s.",
)
BARUS = Source(
    title="CalcBasis derivation: exponential law of viscosity and pressure",
    license_status="own_derivation",
    note="Doubling every p_2 bar is the same as e^(α·p) with α = ln 2/p_2.",
)


def _formula(v, ctx):
    if v["pressure_coefficient"] is not None and v["reference_viscosity_ratio"] is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give pressure_coefficient or reference_viscosity_ratio, not both.",
            hint="Both describe the same property of the oil.",
        )
    if v["pressure_coefficient"] is not None:
        alpha = v["pressure_coefficient"]
    elif v["reference_viscosity_ratio"] is not None:
        alpha = math.log(v["reference_viscosity_ratio"]) / v["reference_pressure"]
    else:
        alpha = math.log(2.0) / v["reference_pressure"]
    factor = math.exp(alpha * v["pressure"])
    out = {
        "viscosity_factor": factor,
        "viscosity_at_pressure": factor * v["kinematic_viscosity"],
        "pressure_coefficient_used": alpha,
        "doubling_pressure": math.log(2.0) / alpha,
    }
    if v["pressure"] > 1000.0:
        ctx.warn("pressure_very_high", "Above about 1000 bar oils thicken less than this law says.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Viscosity of hydraulic oil under pressure",
        version="1.0.0",
        summary=(
            "How much thicker mineral oil becomes under pressure: viscosity at a working pressure from the value "
            "at atmospheric pressure, with the rule that it doubles about every 350 bar or with the pressure "
            "coefficient of your oil."
        ),
        keywords=(
            "viscosity under pressure",
            "pressure viscosity coefficient",
            "Barus equation",
            "oil thickens with pressure",
            "high pressure viscosity",
            "粘压特性",
            "粘压系数",
            "压力对粘度的影响",
            "高压下变稠",
            "Barus",
        ),
        inputs=(
            positive(
                "kinematic_viscosity",
                "Kinematic viscosity at the working temperature and atmospheric pressure, see mechanical/F-1103.",
                "mm**2/s",
                "ν_0",
            ),
            pressure("pressure", "Working pressure.", "p"),
            positive(
                "reference_pressure",
                "Pressure at which the viscosity has grown to the reference ratio.",
                "bar",
                "p_2",
                required=False,
                default=350.0,
                default_reason="mineral oil doubles about every 350 bar",
            ),
            Param(
                "reference_viscosity_ratio",
                "Viscosity at the reference pressure over that at atmospheric pressure, if it is not 2.",
                symbol="r_2",
                required=False,
                hard_min=1.0,
                hard_min_exclusive=True,
            ),
            positive(
                "pressure_coefficient",
                "Pressure coefficient of the oil from its data sheet, in place of the other two.",
                "1/bar",
                "α_p",
                required=False,
            ),
        ),
        outputs=(
            Output("viscosity_at_pressure", "Kinematic viscosity at the pressure.", "mm**2/s", "ν"),
            Output("viscosity_factor", "Viscosity at the pressure over that at atmospheric pressure.", "1", "f_ν"),
            Output("doubling_pressure", "Pressure rise that doubles the viscosity.", "bar", "p_d"),
            Output("pressure_coefficient_used", "Pressure coefficient used.", "1/bar", "α", intermediate=True),
        ),
        formulas=(
            "α = ln(r_2)/p_2, with r_2 = 2 for mineral oil, or α = α_p",
            "f_ν = e^(α·p)",
            "ν = ν_0·f_ν",
            "p_d = ln 2/α",
        ),
        assumptions=(
            ("The temperature stays the same."),
            ("The small change of density is left out, so the factor holds for the dynamic viscosity too."),
        ),
        limitations=(
            ("The rule of 350 bar is for mineral oils. Water-based fluids change far less."),
            (
                "The effect is weaker when the oil is hot and stronger for thick oils; use the coefficient of "
                "your oil where it matters."
            ),
        ),
        sources=(
            IMD_PRESSURE,
            BARUS,
        ),
        related=(
            "mechanical/F-1103",
            "mechanical/F-1405",
            "mechanical/F-1406",
            "mechanical/F-1202",
        ),
        formula=_formula,
    )
)
