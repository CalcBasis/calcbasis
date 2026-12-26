"""mechanical/X-5011 — bubble column or spray tower as absorber."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, inner_fraction, own, positive, scope_error

CALC_ID = "mechanical/X-5011"


MIXED = own(
    "Transfer with one phase mixed",
    "Balance over the absorber and exponential approach of the phase that is not mixed.",
)


def _formula(v, ctx):
    gas, liquid, m = v["gas_flow"], v["liquid_flow"], v["equilibrium_slope"]
    rich, lean = v["gas_inlet"], v["liquid_inlet"]
    if m * lean >= rich:
        raise scope_error(CALC_ID, "the liquid gives solute off instead of taking it up.", "Use leaner liquid.")
    strip = m * gas / liquid
    units = v["transfer_coefficient"] * v["volume"] / gas
    bubble = v["kind"] == "bubble_column"
    drive = 1.0 - m * lean / rich

    def removal(e):
        """Part of the solute removed for an approach e of the phase that is not mixed."""
        return e * drive / (1.0 + e * strip) if bubble else e * drive / (e + strip)

    done = removal(-math.expm1(-units * (1.0 if bubble else strip)))
    most = removal(1.0)
    log = units * (1.0 - strip)
    if abs(1.0 - strip) < 1e-9:
        rest = 1.0 / (1.0 + units)
    elif log > 600.0:
        rest = 0.0
    else:
        rest = (1.0 - strip) / (math.exp(log) - strip)
    out = {
        "transfer_units": units,
        "gas_outlet": rich * (1.0 - done),
        "liquid_outlet": lean + gas / liquid * rich * done,
        "removal": done,
        "counterflow_removal": drive * (1.0 - rest),
        "largest_removal": most,
    }
    if out["liquid_outlet"] > 0.2 or rich > 0.2:
        ctx.warn("not_dilute", "Above a mole fraction of 0.2 the flows are no longer constant.")
    wanted = v["wanted_removal"]
    if wanted is not None:
        if wanted >= most * (1.0 - 1e-9):
            raise scope_error(CALC_ID, f"with one phase mixed at most {most:.4g} is removed.", "Use more liquid.")
        e = wanted / (drive - wanted * strip) if bubble else wanted * strip / (drive - wanted)
        need = -math.log1p(-e) / (1.0 if bubble else strip)
        out["needed_volume"] = need * gas / v["transfer_coefficient"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bubble column or spray tower as absorber: removal with one phase mixed",
        version="1.0.0",
        summary=(
            "Gas cleaned in a bubble column, where the liquid is mixed, or in a spray tower, where the gas is "
            "mixed, compared with true counterflow, and the volume for a wanted removal."
        ),
        keywords=(
            "bubble column absorber",
            "spray tower absorption transfer units",
            "mixed liquid absorber",
            "back mixing absorber",
            "bubble column removal",
            "鼓泡塔 吸收",
            "喷雾塔 吸收",
            "返混 吸收塔",
            "鼓泡吸收 传质单元数",
        ),
        inputs=(
            Param("kind", "Kind of absorber.", kind="choice", choices=("bubble_column", "spray_tower")),
            positive("gas_flow", "Gas flow.", "kmol/h", "G"),
            positive("liquid_flow", "Liquid flow.", "kmol/h", "L"),
            positive("equilibrium_slope", "Equilibrium ratio y/x.", "1", "m"),
            inner_fraction("gas_inlet", "Mole fraction of the solute in the gas at the inlet.", "y_1"),
            fraction(
                "liquid_inlet",
                "Mole fraction in the liquid at the inlet.",
                "x_2",
                default=0.0,
                default_reason="fresh liquid",
            ),
            positive(
                "transfer_coefficient",
                "Overall coefficient for the gas side times the area per volume.",
                "kmol/(m**3*h)",
                "K_y",
            ),
            positive("volume", "Volume in which gas and liquid meet.", "m**3", "V_R"),
            inner_fraction("wanted_removal", "Removal wanted, for the volume it needs.", "η_w", required=False),
        ),
        outputs=(
            Output("transfer_units", "Transfer units of the gas side.", "1", "N_G"),
            Output("gas_outlet", "Mole fraction in the gas at the outlet.", "1", "y_2"),
            Output("liquid_outlet", "Mole fraction in the liquid at the outlet.", "1", "x_1"),
            Output("removal", "Part of the solute that is removed.", "1", "η"),
            Output("counterflow_removal", "Removal in counterflow without mixing.", "1", "η_c"),
            Output("largest_removal", "Removal with an endless volume.", "1", "η_m"),
            Output("needed_volume", "Volume for the wanted removal.", "m**3", "V_w"),
        ),
        formulas=(
            "N_G = K_y·V_R/G",
            "bubble column: y_2 = y_1 − E·(y_1 − m·x_1), E = 1 − exp(−N_G)",
            "spray tower: x_1 = x_2 + E·(y_2/m − x_2), E = 1 − exp(−N_G·m·G/L)",
            "G·(y_1 − y_2) = L·(x_1 − x_2)",
            "η = 1 − y_2/y_1; η_m with E = 1",
            "counterflow, λ = m·G/L: (y_1 − m·x_2)/(y_2 − m·x_2) = [exp(N_G·(1 − λ)) − λ]/(1 − λ)",
            "V_w from the same equations solved for N_G",
        ),
        assumptions=(
            "Dilute gas, straight equilibrium line, no reaction.",
            (
                "Bubble column: gas without mixing, liquid fully mixed. Spray tower: drops without mixing, gas fully "
                "mixed."
            ),
        ),
        limitations=(
            "Tall slender bubble columns lie between this result and counterflow.",
            "The coefficient has to be measured at the same gas velocity.",
            "With a fast reaction the back pressure of the liquid is zero: enter a very small slope.",
        ),
        sources=(MIXED,),
        related=(
            "mechanical/S-4107",
            "mechanical/S-5008",
            "mechanical/X-5004",
            "mechanical/X-5005",
        ),
        formula=_formula,
    )
)
