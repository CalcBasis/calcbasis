"""mechanical/Y-8105 — nitriding depth and time from a trial."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import PARABOLA, need, one_of, reject_unused, scope_error

CALC_ID = "mechanical/Y-8105"


GAS = 8.314462618e-3  # kJ/(mol·K)
SECOND = ("second_depth", "second_time", "second_temperature")


def _formula(v, ctx):
    first = v["trial_depth"] ** 2 / v["trial_time"]
    base = v["trial_temperature"] + 273.15
    job = base if v["temperature"] is None else v["temperature"] + 273.15
    energy, out = v["activation_energy"], {}
    if any(v[k] is not None for k in SECOND):
        need(CALC_ID, v, SECOND, "the second trial")
        reject_unused(CALC_ID, v, ("activation_energy",), "the second trial gives the activation energy")
        other = v["second_temperature"] + 273.15
        if abs(other - base) < 1.0:
            raise scope_error(
                CALC_ID, "both trials have the same temperature.", "Run the second one at least 1 K apart."
            )
        growth = 2.0 * math.log(v["second_depth"] / v["trial_depth"]) + math.log(v["trial_time"] / v["second_time"])
        energy = GAS * growth / (1.0 / base - 1.0 / other)
        if energy <= 0.0:
            raise scope_error(CALC_ID, "the layer grows more slowly at the higher temperature.", "Check both trials.")
    if energy is None and job != base:
        need(CALC_ID, v, ("activation_energy",), "a job at another temperature")
    constant = first
    if energy is not None:
        out["energy"] = energy
        constant = first * math.exp(-energy / GAS * (1.0 / job - 1.0 / base))
    out["growth_constant"] = constant
    if one_of(CALC_ID, v, ("wanted_depth", "time")) == "time":
        out["job_depth"] = math.sqrt(constant * v["time"])
    else:
        out["job_time"] = v["wanted_depth"] ** 2 / constant
    if abs(job - base) > 40.0:
        ctx.warn("far_from_trial", "The job is more than 40 K away from the trial: confirm it with a test piece.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Nitriding depth and time from a trial",
        version="1.0.0",
        summary="Growth constant of a nitrided layer from one trial, its change with temperature from a second one, and the time for a wanted depth or the depth after a time.",
        keywords=(
            "nitriding",
            "case depth",
            "nitriding time",
            "parabolic growth",
            "渗氮",
            "氮化",
            "渗氮层深度",
            "渗氮时间",
            "抛物线规律",
        ),
        inputs=(
            Param(
                "trial_depth",
                "Depth measured in a trial.",
                unit="mm",
                symbol="x_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("trial_time", "Time of the trial.", unit="h", symbol="t_1", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "trial_temperature",
                "Temperature of the trial.",
                unit="degC",
                symbol="T_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "second_depth",
                "Depth of a second trial at another temperature.",
                unit="mm",
                symbol="x_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_time",
                "Time of the second trial.",
                unit="h",
                symbol="t_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_temperature",
                "Temperature of the second trial.",
                unit="degC",
                symbol="T_2",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "activation_energy",
                "Activation energy, when there is no second trial.",
                unit="kJ/mol",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Temperature of the job. Without it, that of the trial.",
                unit="degC",
                symbol="T",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_depth",
                "Depth wanted. Give this or time.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "time", "Time of the job.", unit="h", symbol="t", required=False, hard_min=0.0, hard_min_exclusive=True
            ),
        ),
        outputs=(
            Output("growth_constant", "Growth constant at the temperature of the job.", "mm**2/h", "K_p"),
            Output("energy", "Activation energy used.", "kJ/mol", "Q_u"),
            Output("job_time", "Time for the wanted depth.", "h", "t_n"),
            Output("job_depth", "Depth after the time.", "mm", "x_n"),
        ),
        formulas=(
            "x² = K_p·t",
            "K_p(T) = K_p(T_1)·exp(−Q/R·(1/T − 1/T_1))",
            "Q = R·ln(K_2/K_1)/(1/T_1 − 1/T_2)",
        ),
        assumptions=(
            "The layer grows by diffusion through itself, so its depth follows the square root of the time.",
            "Steel, gas or plasma and the way the depth is measured stay the same.",
        ),
        limitations=(
            "The first hours in which the layer starts to form are not covered, so the trial should not be much shorter than the job.",
            "Alloy content sets the constant: a trial with one steel says nothing about another.",
        ),
        sources=(PARABOLA,),
        related=(
            "mechanical/Y-8102",
            "mechanical/Y-8106",
            "mechanical/Y-8010",
        ),
        formula=_formula,
    )
)
