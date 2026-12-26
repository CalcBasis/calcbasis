"""mechanical/U-7001 — gas holdup in a bubble column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._bubbles import BUBBLE_REVIEW, GAS_VELOCITY, GRAVITY, LIQUID, WIDTH, Liquid, akita_holdup
from ._common import positive, scope_error

CALC_ID = "mechanical/U-7001"


def _formula(v, ctx):
    u, d, fluid = v["gas_velocity"], v["column_diameter"], Liquid(v)
    gas, thin = v["gas_density"], v["gas_viscosity"] / 1000.0
    rho, mu, sigma = fluid.density, fluid.viscosity, fluid.tension
    if gas >= rho:
        raise scope_error(CALC_ID, "the gas is denser than the liquid.", "Check the densities.")
    found = {
        "holdup": akita_holdup(fluid, u, d, 0.25 if v["electrolyte"] == "yes" else 0.20),
        "holdup_hughmark": 1.0 / (2.0 + 0.35 / u * (rho / 1000.0 * sigma / 0.072) ** (1.0 / 3.0)),
        "holdup_hikita_1974": 0.505 * u**0.47 * (0.072 / sigma) ** (2.0 / 3.0) * (0.001 / mu) ** 0.05,
        "holdup_hikita_1980": 0.672
        * v["ionic_factor"]
        * (u * mu / sigma) ** 0.578
        * fluid.morton() ** -0.131
        * (gas / rho) ** 0.062
        * (thin / mu) ** 0.107,
        "holdup_schumpe": 0.2
        * fluid.bond(d) ** -0.13
        * fluid.galilei(d) ** 0.11
        * (u / math.sqrt(GRAVITY * d)) ** 0.54,
    }
    if u <= 0.10:
        z = u * (rho**2 / (sigma * (rho - gas) * GRAVITY)) ** 0.25
        found["holdup_kumar"] = 0.728 * z - 0.485 * z**2 + 0.0975 * z**3
    if d >= 0.15:
        found["holdup_reilly"] = 296.0 * u**0.44 * rho**-0.98 * sigma**-0.16 * gas**0.19 + 0.009
    values = {k: e for k, e in found.items() if 0.0 < e < 0.7}
    if len(values) < len(found):
        ctx.warn("left_out", "A correlation gives an impossible holdup for these data and is left out.")
    out = {**values, "lowest": min(values.values()), "highest": max(values.values())}
    if "holdup" in values and v["clear_height"] is not None:
        out["aerated_height"] = v["clear_height"] / (1.0 - values["holdup"])
    if d < 0.15:
        ctx.warn("narrow_column", "Below a diameter of about 0.15 m the wall changes the holdup.")
    if out["highest"] > 2.0 * out["lowest"]:
        ctx.warn("wide_spread", "The correlations differ by more than a factor of two: test this liquid.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas holdup in a bubble column by seven correlations",
        version="1.0.0",
        summary=(
            "Share of gas in a bubble column from the superficial gas velocity by the correlations of Akita and "
            "Yoshida, Hughmark, Hikita, Kumar, Reilly and Schumpe, with the level of the aerated liquid."
        ),
        keywords=(
            "bubble column gas holdup",
            "Akita Yoshida",
            "Hughmark correlation",
            "Hikita",
            "aerated liquid height",
            "gas fraction bubble column",
            "鼓泡塔气含率",
            "气含率关联式",
            "充气液位",
            "鼓泡反应器",
            "气液反应器",
        ),
        inputs=(
            GAS_VELOCITY,
            WIDTH,
            *LIQUID,
            positive(
                "gas_density",
                "Density of the gas at the conditions in the column.",
                "kg/m**3",
                "ρ_G",
                required=False,
                default=1.2,
                default_reason="air at room conditions",
            ),
            positive(
                "gas_viscosity",
                "Viscosity of the gas.",
                "mPa*s",
                "μ_G",
                required=False,
                default=0.018,
                default_reason="air at room temperature",
            ),
            Param(
                "electrolyte",
                "Electrolyte in the liquid: the factor of Akita and Yoshida is then 0.25 instead of 0.20.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="pure liquid",
            ),
            Param(
                "ionic_factor",
                "Factor of Hikita (1980) for ions in the liquid.",
                unit="1",
                symbol="f_i",
                hard_min=1.0,
                hard_max=2.0,
                required=False,
                default=1.0,
                default_reason="no ions",
            ),
            positive("clear_height", "Height of the liquid without gas.", "m", "H_0", required=False),
        ),
        outputs=(
            Output("holdup", "Gas holdup by Akita and Yoshida.", "1", "ε_AY"),
            Output("holdup_hughmark", "By Hughmark.", "1", "ε_H"),
            Output("holdup_hikita_1974", "By Hikita and Kikukawa.", "1", "ε_HK"),
            Output("holdup_hikita_1980", "By Hikita and others, 1980.", "1", "ε_H8"),
            Output("holdup_kumar", "By Kumar and others.", "1", "ε_K"),
            Output("holdup_reilly", "By Reilly and others, for columns from 0.15 m.", "1", "ε_R"),
            Output("holdup_schumpe", "By Schumpe and Deckwer, for large bubbles and viscous liquids.", "1", "ε_S"),
            Output("lowest", "Lowest value.", "1", "ε_l"),
            Output("highest", "Highest value.", "1", "ε_h"),
            Output("aerated_height", "Height with gas, by Akita and Yoshida.", "m", "H_g"),
        ),
        formulas=(
            "ε_AY/(1 − ε_AY)^4 = c_1·Bo^(1/8)·Ga^(1/12)·Fr, c_1 = 0.20 or 0.25",
            "Bo = g·d_c²·ρ_L/σ_L, Ga = g·d_c³·ρ_L²/μ_L², Fr = u_G/√(g·d_c), Mo = g·μ_L⁴/(ρ_L·σ_L³)",
            "ε_H = 1/{2 + (0.35/u_G)·[(ρ_L/1000)·(σ_L/0.072)]^(1/3)}",
            "ε_HK = 0.505·u_G^0.47·(0.072/σ_L)^(2/3)·(0.001/μ_L)^0.05",
            "ε_H8 = 0.672·f_i·(u_G·μ_L/σ_L)^0.578·Mo^(−0.131)·(ρ_G/ρ_L)^0.062·(μ_G/μ_L)^0.107",
            "ε_K = 0.728·U − 0.485·U² + 0.0975·U³, U = u_G·{ρ_L²/[σ_L·(ρ_L − ρ_G)·g]}^(1/4)",
            "ε_R = 296·u_G^0.44·ρ_L^(−0.98)·σ_L^(−0.16)·ρ_G^0.19 + 0.009",
            "ε_S = 0.2·Bo^(−0.13)·Ga^0.11·Fr^0.54, H_g = H_0/(1 − ε_AY), all in SI units",
        ),
        assumptions=(
            "Liquid at rest or slow against the gas, coarse sparger, no solids.",
            "The mean holdup of the whole column at the mean pressure.",
        ),
        limitations=(
            (
                "The correlations differ by a third and more, even for water and air: take the spread as the "
                "uncertainty."
            ),
            "Fine spargers, alcohols, surfactants and salts give smaller bubbles and up to twice the holdup.",
            "A high pressure raises the holdup; of the seven only those with the density of the gas follow it.",
            "Kumar was measured below 0.10 m/s and is left out above, as is Reilly below a diameter of 0.15 m.",
        ),
        sources=(BUBBLE_REVIEW,),
        related=(
            "mechanical/U-7002",
            "mechanical/U-7003",
            "mechanical/U-7004",
            "mechanical/S-7009",
        ),
        formula=_formula,
    )
)
