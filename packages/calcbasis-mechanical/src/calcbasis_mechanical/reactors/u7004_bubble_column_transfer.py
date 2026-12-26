"""mechanical/U-7004 — volumetric mass transfer coefficient of a bubble column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._bubbles import BUBBLE_REVIEW, GAS_VELOCITY, GRAVITY, LIQUID, WIDTH, Liquid, akita_holdup
from ._common import nonnegative, positive, scope_error

CALC_ID = "mechanical/U-7004"


def _formula(v, ctx):
    u, d, fluid = v["gas_velocity"], v["column_diameter"], Liquid(v)
    diffusivity = v["diffusivity"] / 1e4
    e = akita_holdup(fluid, u, d) if v["holdup"] is None else v["holdup"]
    schmidt = fluid.viscosity / (fluid.density * diffusivity)
    bond, scale = fluid.bond(d), diffusivity / d**2
    main = 0.6 * scale * math.sqrt(schmidt) * bond**0.62 * fluid.galilei(d) ** 0.31 * e**1.1
    reynolds = d * u * fluid.density / fluid.viscosity
    out = {
        "coefficient": main,
        "coefficient_kawase": 0.452
        * scale
        * math.sqrt(schmidt)
        * reynolds**0.75
        * bond**0.6
        * (u**2 / (GRAVITY * d)) ** (7.0 / 60.0),
        "holdup_result": e,
        "transfer_time": (1.0 - e) / main,
    }
    if v["water"] == "yes":
        out["coefficient_shah"] = 0.467 * u**0.82
    if v["saturation"] is not None:
        if v["bulk"] > v["saturation"]:
            raise scope_error(CALC_ID, "the bulk holds more gas than at saturation.", "Check bulk and saturation.")
        out["transfer_rate"] = 3600.0 * main * (v["saturation"] - v["bulk"])
    values = [out[k] for k in ("coefficient", "coefficient_kawase", "coefficient_shah") if k in out]
    if max(values) > 2.0 * min(values):
        ctx.warn("wide_spread", "The correlations differ by more than a factor of two: use the lowest or test.")
    if d > 0.6:
        ctx.warn("wide_column", "Above some 0.6 m the correlation of Akita and Yoshida is extrapolated.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mass transfer coefficient of a bubble column",
        version="1.0.0",
        summary=(
            "Volumetric mass transfer coefficient on the liquid side of a bubble column by Akita and Yoshida, "
            "Kawase and Moo-Young and, for water, Shah, with the oxygen or gas that can dissolve."
        ),
        keywords=(
            "kLa bubble column",
            "volumetric mass transfer coefficient",
            "Akita Yoshida kLa",
            "oxygen transfer bubble column",
            "Kawase Moo-Young",
            "鼓泡塔传质系数",
            "体积传质系数",
            "氧传递",
            "鼓泡塔kLa",
            "气体溶解速率",
        ),
        inputs=(
            GAS_VELOCITY,
            WIDTH,
            *LIQUID,
            positive("diffusivity", "Diffusivity of the dissolved gas in the liquid.", "cm**2/s", "D_L"),
            Param(
                "holdup",
                "Gas holdup, if it is measured.",
                unit="1",
                symbol="ε_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.7,
                required=False,
                default_reason="Akita and Yoshida, coefficient 0.20",
            ),
            positive(
                "saturation", "Concentration of the gas in the liquid at saturation.", "mol/m**3", "C_s", required=False
            ),
            nonnegative(
                "bulk",
                "Concentration in the bulk of the liquid.",
                "mol/m**3",
                "C_b",
                required=False,
                default=0.0,
                default_reason="gas used up at once",
            ),
            Param(
                "water",
                "The liquid is water or close to it: adds the correlation of Shah.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="not known",
            ),
        ),
        outputs=(
            Output(
                "coefficient",
                "Volumetric coefficient by Akita and Yoshida, per volume of liquid and gas.",
                "1/s",
                "β_A",
            ),
            Output("coefficient_kawase", "By Kawase and Moo-Young.", "1/s", "β_K"),
            Output("coefficient_shah", "By Shah, for water.", "1/s", "β_S"),
            Output("holdup_result", "Gas holdup used.", "1", "ε_G"),
            Output("transfer_rate", "Gas that dissolves per volume, by Akita and Yoshida.", "mol/(m**3*h)", "N_V"),
            Output("transfer_time", "Time in which the difference to saturation falls to 37 %.", "s", "t_β"),
        ),
        formulas=(
            "β_A·d_c²/D_L = 0.6·Sc^0.5·Bo^0.62·Ga^0.31·ε_G^1.1",
            "β_K·d_c²/D_L = 0.452·Sc^0.5·(d_c·u_G·ρ_L/μ_L)^0.75·Bo^0.6·[u_G²/(g·d_c)]^(7/60)",
            "β_S = 0.467·u_G^0.82 (1/s, u_G in m/s, water)",
            "Sc = μ_L/(ρ_L·D_L), Bo = g·d_c²·ρ_L/σ_L, Ga = g·d_c³·ρ_L²/μ_L²",
            "N_V = 3600·β_A·(C_s − C_b), t_β = (1 − ε_G)/β_A",
        ),
        assumptions=(
            "Resistance on the liquid side only, as for gases that dissolve little. Well mixed liquid.",
            "No reaction in the film.",
        ),
        limitations=(
            "Take the lower value for design: the correlations easily differ by a factor of two.",
            (
                "In wide columns the effect of the diameter in Akita and Yoshida is thought to end; tests went up to "
                "about 0.6 m."
            ),
            "Antifoam lowers the coefficient, salts raise it.",
            "The gas gets thinner on its way up: use the mean saturation.",
        ),
        sources=(BUBBLE_REVIEW,),
        related=(
            "mechanical/U-7001",
            "mechanical/U-7003",
            "mechanical/U-7201",
            "mechanical/U-7202",
        ),
        formula=_formula,
    )
)
