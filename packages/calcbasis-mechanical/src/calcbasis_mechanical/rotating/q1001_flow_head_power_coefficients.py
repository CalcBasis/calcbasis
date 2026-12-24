"""mechanical/Q-1001 — flow, head and power coefficients of a pump, fan or compressor stage."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SIMILARITY, G, one_of, scope_error

CALC_ID = "mechanical/Q-1001"


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("head", "pressure_rise"))
    rho, power = v["density"], v["shaft_power"]
    if rho is None and (given == "pressure_rise" or power is not None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the density is needed with a pressure rise or a power.",
            hint="Give the density at the inlet.",
        )
    q, d = v["flow"] / 3600.0, v["impeller_diameter"] / 1000.0
    omega = v["speed"] * math.pi / 30.0
    tip = 0.5 * omega * d
    disc = math.pi / 4.0 * d * d
    work = G * v["head"] if given == "head" else 1000.0 * v["pressure_rise"] / rho
    out = {
        "flow_coefficient": q / (disc * tip),
        "head_coefficient": 2.0 * work / tip**2,
        "tip_speed": tip,
        "flow_coefficient_angular": q / (omega * d**3),
        "head_coefficient_angular": work / (omega * d) ** 2,
        "specific_work": work,
    }
    if power is not None:
        watts = 1000.0 * power
        efficiency = rho * q * work / watts
        if efficiency > 1.0:
            raise scope_error(
                CALC_ID,
                f"the fluid would take up {efficiency:.3g} times the shaft power.",
                "Check the units of flow, head and power.",
            )
        out["power_coefficient"] = watts / (0.5 * rho * disc * tip**3)
        out["power_coefficient_angular"] = watts / (rho * omega**3 * d**5)
        out["efficiency"] = efficiency
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flow, head and power coefficients of a pump, fan or compressor stage",
        version="1.0.0",
        summary="Dimensionless coefficients of a flow machine from its flow, head or pressure rise, speed and impeller diameter, in the form with the tip speed and in the form with the angular speed, with the efficiency when the power is known.",
        keywords=(
            "flow coefficient",
            "head coefficient",
            "pressure coefficient",
            "power coefficient",
            "dimensionless pump performance",
            "流量系数",
            "扬程系数",
            "压力系数",
            "功率系数",
            "无量纲性能",
        ),
        inputs=(
            Param(
                "flow", "Volume flow at the inlet.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("speed", "Speed of the shaft.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "impeller_diameter",
                "Outer diameter of the impeller.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head",
                "Head of the stage. Give this or the pressure rise.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_rise",
                "Total pressure rise of the stage. It needs the density.",
                unit="kPa",
                symbol="Δp",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the fluid. Needed with the pressure rise or the power.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_power",
                "Shaft power, for the power coefficient and the efficiency.",
                unit="kW",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("flow_coefficient", "Flow over tip speed and disc area.", "1", "φ"),
            Output("head_coefficient", "Specific work over half the square of the tip speed.", "1", "ψ"),
            Output("tip_speed", "Speed of the impeller tip.", "m/s", "u_2"),
            Output("flow_coefficient_angular", "Flow over angular speed and cube of the diameter.", "1", "C_Q"),
            Output(
                "head_coefficient_angular", "Specific work over the square of angular speed times diameter.", "1", "C_H"
            ),
            Output("power_coefficient", "Shaft power over density, tip speed cubed and disc area, halved.", "1", "λ_P"),
            Output(
                "power_coefficient_angular",
                "Shaft power over density, cube of the angular speed and fifth power of the diameter.",
                "1",
                "C_P",
            ),
            Output("efficiency", "Power given to the fluid over shaft power.", "1", "η"),
            Output("specific_work", "Energy given to each kg.", "J/kg", "Y"),
        ),
        formulas=(
            "u_2 = π·D·N",
            "φ = Q/(π/4·D²·u_2), C_Q = Q/(ω·D³)",
            "Y = g·H or Δp/ρ",
            "ψ = 2·Y/u_2², C_H = Y/(ω·D)²",
            "λ_P = P/(ρ/2·π/4·D²·u_2³), C_P = P/(ρ·ω³·D⁵)",
            "η = ρ·Q·Y/P = φ·ψ/λ_P",
        ),
        assumptions=(
            "The head or pressure rise is the total one, with the velocity at inlet and outlet.",
            "Compressibility is small, or the values belong to one stage and the flow is that at its inlet.",
        ),
        limitations=("Books differ in these definitions. Compare only coefficients that are defined in the same way.",),
        sources=(SIMILARITY,),
        related=(
            "mechanical/P-339",
            "mechanical/P-340",
            "mechanical/Q-1005",
        ),
        formula=_formula,
    )
)
