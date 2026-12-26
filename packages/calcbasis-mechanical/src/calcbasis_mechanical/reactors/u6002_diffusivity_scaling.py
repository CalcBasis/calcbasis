"""mechanical/U-6002 — diffusivity at another temperature and pressure."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ZERO, missing, positive, temperature
from ._particles import TRANSFER_CHAPTER

CALC_ID = "mechanical/U-6002"


def _formula(v, ctx):
    ratio = (v["temperature"] + ZERO) / (v["known_temperature"] + ZERO)
    if v["kind"] == "gas":
        factor = v["known_pressure"] / v["pressure"] * ratio**1.75
        if v["pressure"] > 50.0:
            ctx.warn("high_pressure", "At high pressure the diffusivity falls faster than the relation says.")
    elif v["kind"] == "knudsen":
        factor = math.sqrt(ratio)
    else:
        if v["known_viscosity"] is None or v["viscosity"] is None:
            raise missing(
                CALC_ID, "a liquid needs the viscosity at both temperatures.", "Give known_viscosity and viscosity."
            )
        factor = v["known_viscosity"] / v["viscosity"] * ratio
    return {"diffusivity": v["known_diffusivity"] * factor, "factor": factor}


register(
    Calculation(
        id=CALC_ID,
        name="Diffusivity converted to another temperature and pressure",
        version="1.0.0",
        summary=(
            "Converts a known molecular diffusivity of a gas pair, a Knudsen diffusivity, or a diffusivity in a "
            "liquid to another temperature, pressure or viscosity."
        ),
        keywords=(
            "diffusivity temperature correction",
            "diffusion coefficient pressure",
            "gas diffusivity T 1.75",
            "liquid diffusivity viscosity",
            "扩散系数换算",
            "气体扩散系数",
            "液体扩散系数",
            "温度压力修正",
            "分子扩散系数",
        ),
        inputs=(
            Param(
                "kind",
                "Kind of diffusion.",
                kind="choice",
                choices=("gas", "knudsen", "liquid"),
                default="gas",
                default_reason="most tables hold gas pairs",
            ),
            positive("known_diffusivity", "Known diffusivity.", "cm**2/s", "D_1"),
            temperature("known_temperature", "Temperature of the known value.", "t_1"),
            temperature("temperature", "Wanted temperature.", "t_2"),
            positive(
                "known_pressure",
                "Absolute pressure of the known value, for a gas.",
                "bar",
                "p_1",
                required=False,
                default=1.01325,
                default_reason="1 atm",
            ),
            positive(
                "pressure",
                "Wanted absolute pressure, for a gas.",
                "bar",
                "p_2",
                required=False,
                default=1.01325,
                default_reason="1 atm",
            ),
            positive(
                "known_viscosity",
                "Dynamic viscosity of the liquid at the first temperature.",
                "mPa*s",
                "μ_1",
                required=False,
            ),
            positive(
                "viscosity",
                "Dynamic viscosity of the liquid at the wanted temperature.",
                "mPa*s",
                "μ_2",
                required=False,
            ),
        ),
        outputs=(
            Output("diffusivity", "Diffusivity at the wanted conditions.", "cm**2/s", "D_2"),
            Output("factor", "Wanted over known value.", "1", "f_D"),
        ),
        formulas=(
            "gas: D_2 = D_1·(p_1/p_2)·(T_2/T_1)^1.75",
            "Knudsen: D_2 = D_1·√(T_2/T_1)",
            "liquid: D_2 = D_1·(μ_1/μ_2)·(T_2/T_1)",
        ),
        assumptions=("Two components, or a component in small amounts in a mixture.",),
        limitations=(
            "For gases at low and moderate pressure; not near the critical point.",
            "For liquids that are dilute and not strongly associating.",
        ),
        sources=(TRANSFER_CHAPTER,),
        related=(
            "mechanical/U-6001",
            "mechanical/U-6011",
        ),
        formula=_formula,
    )
)
