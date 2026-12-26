"""mechanical/X-5206 — packed bed for carbon dioxide in caustic soda."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import bisect, inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-5206"


REACTIVE = own(
    "Film theory with a second order reaction along a packed bed",
    "Implicit enhancement factor after van Krevelen and Hoftijzer, equal flux through both films, and the balance of "
    "carbon dioxide and hydroxide integrated over the bed.",
)


def _film(number):
    return number / math.tanh(number) if number > 1e-6 else 1.0 + number**2 / 3.0


def _formula(v, ctx):
    y_in, y_out = v["gas_inlet"], v["gas_outlet"]
    if y_out >= y_in:
        raise value_error(CALC_ID, "the outlet must be below the inlet.", "Exchange both contents.")
    inert = v["gas_flux"] * (1.0 - y_in)
    first, last = y_in / (1.0 - y_in), y_out / (1.0 - y_out)
    load, strong = v["liquid_load"] / 3600.0, 1000.0 * v["hydroxide"]
    weak = strong - 2.0 * inert * (first - last) / load
    if weak <= 1e-3 * strong:
        raise scope_error(CALC_ID, "the hydroxide is used up before the bottom.", "Use more or stronger liquid.")
    kg, kl, da = v["gas_coefficient"], v["liquid_coefficient"], v["gas_diffusivity"]
    ratio = v["hydroxide_diffusivity"] / da / 2.0

    def point(big):
        """Flux, enhancement and share of the gas resistance at a mole ratio."""
        base = strong - 2.0 * inert * (big - last) / load
        partial = 1000.0 * v["pressure"] * big / (1.0 + big)
        hatta = math.sqrt(v["rate_constant"] * base * da) / kl
        hidden = kg / v["solubility"]

        def state(left):
            """Enhancement, interface content and its limit for a share of hydroxide left at the interface."""
            factor = _film(hatta * math.sqrt(left))
            c = kg * partial / (factor * kl + hidden)
            return factor, c, 1.0 + ratio * base / c

        def excess(left):
            factor, _, limit = state(left)
            return factor - limit + left * (limit - 1.0)

        factor, c, _ = state(bisect(excess, 0.0, 1.0, 100))
        return factor * kl * c, factor, 1.0 - c / (v["solubility"] * partial)

    # Simpson's rule over ln Y
    steps = 200
    width = math.log(first / last) / steps
    total = 0.0
    for i in range(steps + 1):
        big = last * math.exp(i * width)
        weight = 1.0 if i in (0, steps) else 4.0 if i % 2 else 2.0
        total += weight * big / point(big)[0]
    top, bottom = point(last), point(first)
    use = 1.0 - weak / strong
    if use > 0.9:
        ctx.warn("nearly_used", "More than 90 % of the hydroxide is used: bicarbonate forms and slows the absorption.")
    return {
        "height": inert * total * width / 3.0 / v["interfacial_area"],
        "hydroxide_outlet": weak / 1000.0,
        "hydroxide_use": use,
        "removal": 1.0 - last / first,
        "top_enhancement": top[1],
        "bottom_enhancement": bottom[1],
        "top_gas_share": top[2],
        "bottom_gas_share": bottom[2],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Packed height to absorb carbon dioxide in caustic soda",
        version="1.0.0",
        summary=(
            "Height of a packed bed in which sodium hydroxide takes carbon dioxide out of a gas, integrated along "
            "the bed with the enhancement by the reaction at every point."
        ),
        keywords=(
            "carbon dioxide absorption sodium hydroxide",
            "caustic scrubber CO2 height",
            "reactive absorption packed bed height",
            "enhancement factor packed column",
            "decarbonation of air caustic",
            "碱液吸收二氧化碳",
            "氢氧化钠 吸收 CO2 填料高度",
            "化学吸收 填料高度",
            "碱洗塔 高度",
        ),
        inputs=(
            positive("gas_flux", "Gas at the inlet per cross section of the bed.", "mol/(m**2*s)", "G"),
            positive("pressure", "Absolute pressure.", "kPa", "P", default=101.325, default_reason="one atmosphere"),
            inner_fraction("gas_inlet", "Mole fraction of carbon dioxide at the inlet.", "y_1"),
            inner_fraction("gas_outlet", "Mole fraction wanted at the outlet.", "y_2"),
            positive("liquid_load", "Liquid per cross section.", "m**3/(m**2*h)", "u_L"),
            positive("hydroxide", "Sodium hydroxide in the liquid at the inlet.", "mol/L", "c_B"),
            positive("interfacial_area", "Wetted area per volume of the bed.", "m**2/m**3", "a"),
            positive("gas_coefficient", "Coefficient of the gas side.", "mol/(m**2*s*Pa)", "k_G"),
            positive("liquid_coefficient", "Coefficient of the liquid side without reaction.", "m/s", "k_L"),
            positive("solubility", "Carbon dioxide in the liquid over its partial pressure.", "mol/(m**3*Pa)", "H"),
            positive(
                "rate_constant", "Rate constant of the reaction with hydroxide, second order.", "m**3/(mol*s)", "k_2"
            ),
            positive("gas_diffusivity", "Diffusion coefficient of carbon dioxide in the liquid.", "m**2/s", "D_A"),
            positive("hydroxide_diffusivity", "Diffusion coefficient of the hydroxide.", "m**2/s", "D_B"),
        ),
        outputs=(
            Output("height", "Height of the bed.", "m", "Z"),
            Output("hydroxide_outlet", "Hydroxide in the liquid at the outlet.", "mol/L", "c_E"),
            Output("hydroxide_use", "Part of the hydroxide that is used.", "1", "η_B"),
            Output("removal", "Part of the carbon dioxide that is removed.", "1", "η"),
            Output("top_enhancement", "Enhancement factor at the top.", "1", "E_t"),
            Output("bottom_enhancement", "Enhancement factor at the bottom.", "1", "E_b"),
            Output("top_gas_share", "Part of the resistance in the gas at the top.", "1", "r_t"),
            Output("bottom_gas_share", "Part of the resistance in the gas at the bottom.", "1", "r_b"),
        ),
        formulas=(
            "Y = y/(1 − y), G_i = G·(1 − y_1)",
            "c(Y) = c_B − 2·G_i·(Y − Y_2)/u_L, c_E = c(Y_1)",
            "Ha = √(k_2·c·D_A)/k_L, E_i = 1 + D_B·c/(2·D_A·c_i)",
            "E = Ha_e/tanh(Ha_e), Ha_e = Ha·√[(E_i − E)/(E_i − 1)]",
            "flux J = k_G·(y·P − c_i/H) = E·k_L·c_i",
            "Z = ∫ G_i dY/(a·J) from Y_2 to Y_1",
            "r = 1 − c_i/(H·y·P)",
        ),
        assumptions=(
            (
                "Reaction CO2 + 2 NaOH to carbonate, irreversible, while hydroxide is left; no carbon dioxide in the "
                "bulk of the liquid."
            ),
            (
                "Gas and liquid without mixing in counterflow, constant temperature, constant coefficients along the "
                "bed."
            ),
        ),
        limitations=(
            (
                "Rate constant, solubility and diffusion coefficients change with temperature and with the salts in "
                "the liquid: take them for the mean of the bed."
            ),
            "When the hydroxide is used up, bicarbonate forms and the absorption becomes many times slower.",
            "The heat of reaction is left out.",
        ),
        sources=(REACTIVE,),
        related=(
            "mechanical/X-4101",
            "mechanical/X-5203",
            "mechanical/X-6101",
            "mechanical/X-6109",
        ),
        formula=_formula,
    )
)
