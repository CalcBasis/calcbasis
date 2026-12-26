"""mechanical/U-2001 — rate constant at another temperature."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import GAS_CONSTANT, LECTURE_RATES, ZERO, missing, one_of, positive, scope_error, temperature

CALC_ID = "mechanical/U-2001"


def _formula(v, ctx):
    slope = 1000.0 * v["activation_energy"] / GAS_CONSTANT
    known = one_of(CALC_ID, v, ("rate_constant", "pre_exponential"), required=v["rate_ratio"] is None)
    start = None if v["reference_temperature"] is None else v["reference_temperature"] + ZERO
    if known != "pre_exponential" and start is None:
        raise missing(
            CALC_ID, "a known rate constant or a wanted factor needs its temperature.", "Give reference_temperature."
        )
    if one_of(CALC_ID, v, ("temperature", "rate_ratio")) == "temperature":
        end = v["temperature"] + ZERO
    else:
        if start is None:
            raise missing(CALC_ID, "a wanted factor needs reference_temperature.", "Give the temperature it refers to.")
        inverse = 1.0 / start - math.log(v["rate_ratio"]) / slope
        if inverse <= 0.0:
            raise scope_error(CALC_ID, "no temperature makes the reaction that fast.", "Lower rate_ratio.")
        end = 1.0 / inverse
        if end > 5000.0 + ZERO:
            raise scope_error(CALC_ID, "the temperature would pass 5000 °C.", "Lower rate_ratio.")
    out = {"temperature_result": end - ZERO}
    change = None if start is None else slope * (1.0 / start - 1.0 / end)
    if known == "pre_exponential":
        log = math.log(v["pre_exponential"])
    elif known == "rate_constant":
        log = math.log(v["rate_constant"]) + slope / start
    else:
        log = None
    if max(abs(change or 0.0), abs((log or 0.0) - slope / end)) > 690.0:
        raise scope_error(CALC_ID, "the rate constant leaves the range of numbers.", "Check the temperatures.")
    if change is not None:
        out["rate_ratio_result"] = math.exp(change)
    if log is not None:
        out["rate_constant_result"] = math.exp(log - slope / end)
        if abs(log) < 700.0:
            out["pre_exponential_result"] = math.exp(log)
    double = 1.0 / end - math.log(2.0) / slope
    if double > 0.0:
        out["doubling_rise"] = 1.0 / double - end
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Arrhenius equation: rate constant at another temperature",
        version="1.0.0",
        summary=(
            "Rate constant at a new temperature from one known value or from the pre-exponential factor, with the "
            "activation energy; or the temperature at which a reaction runs a wanted number of times faster."
        ),
        keywords=(
            "Arrhenius equation",
            "rate constant temperature",
            "activation energy",
            "pre-exponential factor",
            "reaction speed temperature rule",
            "frequency factor",
            "阿伦尼乌斯公式",
            "速率常数",
            "活化能",
            "指前因子",
            "反应速率与温度",
        ),
        inputs=(
            positive("activation_energy", "Activation energy.", "kJ/mol", "E_a"),
            positive(
                "rate_constant",
                "Known rate constant, as a number in any unit; the results have the same unit. Give this or the pre-exponential factor.",
                "1",
                "k_a",
                required=False,
            ),
            temperature("reference_temperature", "Temperature of the known rate constant.", "t_a", required=False),
            positive(
                "pre_exponential",
                "Pre-exponential factor, as a number in the unit of the rate constant.",
                "1",
                "A_g",
                required=False,
            ),
            temperature("temperature", "New temperature. Give this or the wanted factor.", "t_b", required=False),
            positive("rate_ratio", "Wanted ratio of the new to the known rate constant.", "1", "R_g", required=False),
        ),
        outputs=(
            Output(
                "rate_constant_result", "Rate constant at the new temperature, in the unit of the input.", "1", "k_b"
            ),
            Output("rate_ratio_result", "New over known rate constant.", "1", "R_k"),
            Output("temperature_result", "New temperature.", "degC", "t"),
            Output("pre_exponential_result", "Pre-exponential factor, in the unit of the rate constant.", "1", "A"),
            Output(
                "doubling_rise",
                "Rise of temperature from the new temperature that doubles the rate.",
                "delta_degC",
                "Δ t_2",
            ),
        ),
        formulas=(
            "k_b = k_a·exp[(E_a/R)·(1/T_a − 1/T_b)], R_k = k_b/k_a",
            "A = k_a·exp[E_a/(R·T_a)], k_b = A·exp[−E_a/(R·T_b)]",
            "1/T_b = 1/T_a − (R/E_a)·ln R_g",
            "Δt_2 = 1/[1/T_b − (R/E_a)·ln 2] − T_b",
        ),
        assumptions=("One reaction with one activation energy over the whole range of temperature.",),
        limitations=(
            (
                "In porous catalysts diffusion lowers the apparent activation energy at high temperature, so the rate "
                "grows less than calculated."
            ),
            "Enzymes and catalysts lose activity above a certain temperature, which the equation does not know.",
        ),
        sources=(LECTURE_RATES,),
        related=(
            "mechanical/U-2002",
            "mechanical/U-2004",
            "mechanical/U-2005",
        ),
        formula=_formula,
    )
)
