"""mechanical/X-1105 — diffusion coefficient of a gas pair."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import ZERO, positive, temperature, value_error

CALC_ID = "mechanical/X-1105"


FULLER = Source(
    title="Diffusion coefficient: measurement and prediction, equation 2.46",
    publisher="NPTEL, Indian Institute of Technology Guwahati, Mass Transfer Operation I",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103035/module2/lec4.pdf",
    note="Open lecture notes.",
)


def _formula(v, ctx):
    t, pressure = v["temperature"] + ZERO, v["pressure"]
    names = ("molar_mass_1", "molar_mass_2", "diffusion_volume_1", "diffusion_volume_2")
    given = [name for name in names if v[name] is not None]
    if (v["known_diffusivity"] is None) == (not given):
        raise CalcError(
            "invalid_value" if given else "missing_input",
            f"{CALC_ID}: give molar masses with diffusion volumes, or one measured value.",
            hint="A measured value with its temperature is the better start.",
        )
    if given:
        if len(given) < 4:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: both molar masses and both diffusion volumes are needed.",
                hint="Give all.",
            )
        m1, m2, v1, v2 = (v[name] for name in names)
        size = (v1 ** (1.0 / 3.0) + v2 ** (1.0 / 3.0)) ** 2
        value = 1.0133e-7 * t**1.75 * math.sqrt(1.0 / m1 + 1.0 / m2) / (pressure / 100.0 * size)
    else:
        if v["known_temperature"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: known_temperature is missing.", hint="It belongs to the measured value."
            )
        start = v["known_temperature"] + ZERO
        if start <= 0.0:
            raise value_error(CALC_ID, "the measured value lies at absolute zero.", "Check its temperature.")
        value = v["known_diffusivity"] * (t / start) ** 1.75 * v["known_pressure"] / pressure
    if t <= 0.0:
        raise value_error(CALC_ID, "the temperature is absolute zero.", "Check the temperature.")
    out = {"diffusivity": value, "temperature_effect": 1.75 / t}
    if v["kinematic_viscosity"] is not None:
        out["schmidt"] = v["kinematic_viscosity"] / value
    if pressure > 1000.0:
        ctx.warn("high_pressure", "Above about 10 bar the coefficient falls faster than the pressure rises.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Diffusion coefficient of two gases (Fuller, Schettler and Giddings)",
        version="1.0.0",
        summary=(
            "Diffusion coefficient of a gas or vapour in another gas from molar masses and diffusion volumes, or "
            "converted from a measured value to another temperature and pressure, with the Schmidt number."
        ),
        keywords=(
            "Fuller Schettler Giddings equation",
            "gas phase diffusion coefficient",
            "diffusivity of a vapour in air",
            "diffusion volume",
            "Schmidt number of a gas",
            "diffusivity temperature pressure correction",
            "气相扩散系数",
            "富勒公式",
            "扩散体积",
            "气体扩散系数换算",
            "施密特数",
            "蒸气在空气中的扩散系数",
        ),
        inputs=(
            temperature("temperature", "Temperature.", "t"),
            positive("pressure", "Absolute pressure.", "kPa", "P", default=101.325, default_reason="normal atmosphere"),
            positive("molar_mass_1", "Molar mass of gas 1.", "g/mol", "M_1", required=False),
            positive("molar_mass_2", "Molar mass of gas 2.", "g/mol", "M_2", required=False),
            positive(
                "diffusion_volume_1",
                "Diffusion volume of gas 1 after Fuller, summed over its atoms.",
                "1",
                "v_1",
                required=False,
                hard_max=2000.0,
            ),
            positive("diffusion_volume_2", "Diffusion volume of gas 2.", "1", "v_2", required=False, hard_max=2000.0),
            positive(
                "known_diffusivity",
                "Measured diffusion coefficient; replaces molar masses and volumes.",
                "m**2/s",
                "D_1",
                required=False,
            ),
            temperature("known_temperature", "Temperature of the measured value.", "t_1", required=False),
            positive(
                "known_pressure",
                "Pressure of the measured value.",
                "kPa",
                "P_1",
                default=101.325,
                default_reason="normal atmosphere",
            ),
            positive(
                "kinematic_viscosity",
                "Kinematic viscosity of the gas mixture, for the Schmidt number.",
                "m**2/s",
                "ν",
                required=False,
            ),
        ),
        outputs=(
            Output("diffusivity", "Diffusion coefficient.", "m**2/s", "D"),
            Output("schmidt", "Schmidt number.", "1", "Sc"),
            Output("temperature_effect", "Change of the coefficient with each kelvin, relative.", "1/K", "e_T"),
        ),
        formulas=(
            (
                "D = 1.0133·10^−7·T^1.75·(1/M_1 + 1/M_2)^(1/2)/{P·[v_1^(1/3) + v_2^(1/3)]^2}, T in K, P in bar, D in "
                "m²/s"
            ),
            "from a measured value: D = D_1·(T/T_1)^1.75·P_1/P",
            "Sc = ν/D, e_T = 1.75/T",
        ),
        assumptions=(
            "Two gases at low pressure, up to about 10 bar.",
            "The coefficient does not depend on the composition.",
        ),
        limitations=(
            "The error is about 5 to 10 % for most pairs of gases without strong polarity.",
            (
                "The diffusion volumes are fitted numbers of Fuller and coworkers, not molar volumes: take them from "
                "their table."
            ),
            "Diffusion in fine pores (Knudsen) is slower.",
        ),
        sources=(FULLER,),
        related=(
            "mechanical/X-1107",
            "mechanical/X-5106",
            "mechanical/X-5102",
        ),
        formula=_formula,
    )
)
