"""mechanical/U-9006 — half-life and dosing of an initiator."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import GAS_CONSTANT, ZERO, exp_or_zero, missing, own, positive, scope_error, temperature
from ._polymer import CARBON_LECTURE

CALC_ID = "mechanical/U-9006"


def _formula(v, ctx):
    base, known, t = v["reference_temperature"] + ZERO, v["reference_half_life"], v["temperature"] + ZERO
    second = (v["second_temperature"], v["second_half_life"])
    if v["activation_energy"] is not None:
        if second != (None, None):
            raise CalcError("invalid_value", f"{CALC_ID}: too many inputs.", hint="Give one of the two ways only.")
        slope = 1000.0 * v["activation_energy"] / GAS_CONSTANT
    elif None in second:
        raise missing(
            CALC_ID, "the change with temperature is missing.", "Give activation_energy or both second values."
        )
    else:
        other = second[0] + ZERO
        if other == base:
            raise scope_error(CALC_ID, "the two temperatures are equal.", "Give two different temperatures.")
        slope = math.log(known / second[1]) / (1.0 / base - 1.0 / other)
        if slope <= 0.0:
            raise scope_error(CALC_ID, "the half-life must fall with the temperature.", "Check the two pairs.")
    exponent = slope * (1.0 / t - 1.0 / base)
    if abs(exponent) > 600.0:
        raise scope_error(CALC_ID, "the half-life leaves the range of numbers.", "Check the temperatures.")
    half = known * math.exp(exponent)
    k = math.log(2.0) / (3600.0 * half)
    out = {"half_life": half, "decomposition_constant": k, "energy_used": slope * GAS_CONSTANT / 1000.0}
    if v["time"] is not None:
        out["share_left"] = exp_or_zero(-math.log(2.0) * v["time"] / half)
    if v["wanted_half_life"] is not None:
        inverse = 1.0 / base + math.log(v["wanted_half_life"] / known) / slope
        if not 1.0 / 5000.0 < inverse < 1.0 / 50.0:
            raise scope_error(CALC_ID, "no sensible temperature gives this half-life.", "Check wanted_half_life.")
        out["temperature_wanted"] = 1.0 / inverse - ZERO
    if v["concentration"] is not None and v["volume"] is not None:
        out["dosing_start"] = 1000.0 * v["concentration"] * v["volume"]
        out["dosing"] = 3600.0 * k * out["dosing_start"]
    if abs(t - base) > 50.0:
        ctx.warn("far_from_data", "More than 50 K from the known half-life: the result is uncertain.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Initiator half-life at a temperature, use and dosing rate",
        version="1.0.0",
        summary=(
            "Half-life and decomposition constant of a peroxide or azo initiator at a temperature from one "
            "half-life and the activation energy or from two half-lives, the temperature for a wanted half-life, "
            "the share left after a time and the dosing rate that keeps the concentration."
        ),
        keywords=(
            "initiator half-life",
            "peroxide decomposition",
            "10 hour half-life temperature",
            "initiator dosing",
            "AIBN BPO half-life",
            "decomposition constant",
            "引发剂半衰期",
            "过氧化物分解",
            "十小时半衰期温度",
            "引发剂滴加速度",
            "分解速率常数",
            "偶氮引发剂",
        ),
        inputs=(
            temperature("reference_temperature", "Temperature of the known half-life.", "t_1"),
            positive("reference_half_life", "Half-life at this temperature, from the data sheet.", "h", "θ_1"),
            positive(
                "activation_energy",
                "Activation energy of the decomposition. Give this or a second half-life.",
                "kJ/mol",
                "E_g",
                required=False,
            ),
            temperature("second_temperature", "Temperature of a second half-life.", "t_2", required=False),
            positive("second_half_life", "Half-life at the second temperature.", "h", "θ_2", required=False),
            temperature("temperature", "Temperature of the reaction.", "t"),
            positive("time", "Time at this temperature, for the share left.", "h", "θ_t", required=False),
            positive("wanted_half_life", "Half-life for which the temperature is wanted.", "h", "θ_w", required=False),
            positive(
                "concentration",
                "Concentration of the initiator to be kept, for the dosing.",
                "mol/L",
                "I_0",
                required=False,
            ),
            positive("volume", "Volume of the content, for the dosing.", "m**3", "V", required=False),
        ),
        outputs=(
            Output("half_life", "Half-life at the temperature.", "h", "θ_h"),
            Output("decomposition_constant", "Rate constant of the decomposition.", "1/s", "k_d"),
            Output("energy_used", "Activation energy.", "kJ/mol", "E"),
            Output("share_left", "Share of the initiator left after the time.", "1", "f_I"),
            Output("temperature_wanted", "Temperature for the wanted half-life.", "degC", "t_w"),
            Output("dosing", "Initiator to add to keep the concentration.", "mol/h", "F_I"),
            Output("dosing_start", "Initiator to put in at the start.", "mol", "n_I"),
        ),
        formulas=(
            "E = R·ln(θ_1/θ_2)/(1/T_1 − 1/T_2) or E_g",
            "θ_h = θ_1·exp[(E/R)·(1/T − 1/T_1)], k_d = ln 2/(3600·θ_h)",
            "f_I = 2^(−θ_t/θ_h), 1/T_w = 1/T_1 + (R/E)·ln(θ_w/θ_1)",
            "n_I = 1000·I_0·V, F_I = 3600·k_d·n_I",
        ),
        assumptions=(
            "Decomposition of first order without attack by radicals or other substances.",
            "For the dosing the volume does not change much.",
        ),
        limitations=(
            "The half-life depends on the solvent. Metals, amines and acids can shorten it a lot.",
            "Two half-lives close to each other give an uncertain activation energy.",
            "Organic peroxides decompose violently when heated: follow the storage temperature of the supplier.",
        ),
        sources=(
            CARBON_LECTURE,
            own(
                "Half-life of a first order decomposition",
                "Half-life and rate constant are tied by ln 2; both follow the Arrhenius equation.",
            ),
        ),
        related=(
            "mechanical/U-9004",
            "mechanical/U-9005",
            "mechanical/U-2003",
        ),
        formula=_formula,
    )
)
