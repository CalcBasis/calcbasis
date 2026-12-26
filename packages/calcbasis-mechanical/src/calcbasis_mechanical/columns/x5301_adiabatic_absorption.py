"""mechanical/X-5301 — warming of the liquid in an adiabatic absorber."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._absorber import ideal_stages, ratio, share, smallest_ratio, straight
from ._common import R_GAS, ZERO, inner_fraction, one_of, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-5301"


WARMING = own(
    "Heat balance of the liquid with the equilibrium of the warmer liquid",
    "All heat stays in the liquid, and the equilibrium constant follows the relation of van 't Hoff.",
)


def _formula(v, ctx):
    start, t0 = ratio(v["liquid_in"]), v["liquid_temperature"] + ZERO
    per_mole = v["liquid_share"] * v["heat_of_absorption"] * 1000.0 / v["heat_capacity"]
    steep = v["heat_of_absorption"] * 1000.0 / R_GAS

    def slope(x):
        return v["slope"] * math.exp(steep * (1.0 / t0 - 1.0 / (t0 + per_mole * max(x - start, 0.0))))

    def star(x):
        y = slope(x) * share(x)
        return math.inf if y >= 1.0 else ratio(y)

    rich = ratio(v["gas_in"])
    if one_of(CALC_ID, v, "gas_out", "removal") == "gas_out":
        lean = ratio(v["gas_out"])
        if lean >= rich:
            raise value_error(CALC_ID, "the gas must leave leaner than it enters.", "Exchange gas_in and gas_out.")
    else:
        lean = rich * (1.0 - v["removal"])
    least, _ = smallest_ratio(CALC_ID, star, start, lean, rich)
    cold = straight(v["slope"])
    ideal, _ = smallest_ratio(CALC_ID, cold, start, lean, rich)
    line = v["liquid_ratio"]
    if one_of(CALC_ID, v, "liquid_ratio", "excess") == "excess":
        line = v["excess"] * least
    if line <= least * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the solvent is not above the least amount, a ratio of {least:.5g}.",
            f"Take more liquid or cool the tower; at constant temperature {ideal:.5g} would do.",
        )
    end = start + (rich - lean) / line
    rise = per_mole * (end - start)
    if rise > 20.0:
        ctx.warn("large_rise", "The liquid warms by more than 20 K: a balance stage by stage or cooling is needed.")
    return {
        "temperature_out": v["liquid_temperature"] + rise,
        "temperature_rise": rise,
        "slope_out": slope(end),
        "minimum_ratio": least,
        "isothermal_minimum": ideal,
        "used_ratio": line,
        "liquid_out": share(end),
        "stages": ideal_stages(CALC_ID, star, line, start, lean, rich),
        "isothermal_stages": ideal_stages(CALC_ID, cold, line, start, lean, rich),
        "cooling": v["liquid_share"] * v["heat_of_absorption"] * (rich - lean),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Adiabatic absorption: warming of the liquid, least solvent and stages",
        version="1.0.0",
        summary=(
            "Temperature of the loaded liquid in an absorber without cooling, the equilibrium at that "
            "temperature, and how much more solvent and how many more stages it needs than a tower at constant "
            "temperature."
        ),
        keywords=(
            "adiabatic absorption",
            "heat of absorption temperature rise",
            "non-isothermal absorber",
            "absorber temperature bulge",
            "cooling of an absorber",
            "minimum solvent adiabatic",
            "绝热吸收",
            "吸收热 温升",
            "非等温吸收",
            "吸收塔冷却",
            "溶解热",
            "绝热吸收 最小液气比",
        ),
        inputs=(
            Param(
                "gas_in",
                "Mole fraction of the substance in the entering gas.",
                symbol="y_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.95,
            ),
            Param(
                "gas_out",
                "The same in the leaving gas.",
                symbol="y_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.95,
                required=False,
            ),
            inner_fraction("removal", "Share of the substance that is absorbed.", "η", required=False),
            Param(
                "liquid_in",
                "Mole fraction of the substance in the entering liquid.",
                symbol="x_2",
                default=0.0,
                default_reason="fresh solvent",
                hard_min=0.0,
                hard_max=0.95,
            ),
            Param(
                "slope",
                "Slope of the equilibrium line at the temperature of the entering liquid.",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            temperature("liquid_temperature", "Temperature of the entering liquid.", "t_2"),
            positive("heat_of_absorption", "Heat set free per mole absorbed.", "kJ/mol", "H_A"),
            positive("heat_capacity", "Molar heat capacity of the solvent.", "J/(mol*K)", "c_L"),
            Param(
                "liquid_share",
                "Share of the heat that stays in the liquid.",
                symbol="f_Q",
                default=1.0,
                default_reason="nothing goes into the gas or through the wall",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "liquid_ratio",
                "Solvent over carrier gas, both without the substance, in moles.",
                "1",
                "l_G",
                required=False,
            ),
            positive("excess", "Solvent over the least amount, above 1.", "1", "f_L", required=False, hard_max=1000.0),
        ),
        outputs=(
            Output("temperature_out", "Temperature of the loaded liquid.", "degC", "t_1"),
            Output("temperature_rise", "Its rise.", "K", "Δt_L"),
            Output("slope_out", "Slope of the equilibrium line at that temperature.", "1", "m_1"),
            Output("minimum_ratio", "Least solvent over carrier gas.", "1", "l_m"),
            Output("isothermal_minimum", "The same at constant temperature.", "1", "l_i"),
            Output("used_ratio", "Solvent over carrier gas.", "1", "l_u"),
            Output("liquid_out", "Mole fraction in the loaded liquid.", "1", "x_1"),
            Output("stages", "Ideal stages; the last one is counted as a part.", "1", "N_S"),
            Output("isothermal_stages", "The same at constant temperature.", "1", "N_i"),
            Output("cooling", "Cooling that would keep the liquid cold, per mole of carrier gas.", "kJ/mol", "q_C"),
        ),
        formulas=(
            "t = t_2 + f_Q·H_A·(X − X_2)/c_L",
            "m(t) = m·exp[H_A/R·(1/T_2 − 1/T)]",
            "y* = m(t)·x, Y* = y*/(1 − y*), X = x/(1 − x)",
            "l_m = largest (Y* − Y_2)/(X − X_2) up to Y* = Y_1",
            "Y = Y_2 + l_u·(X − X_2)",
            "Δt_L = f_Q·H_A·(X_1 − X_2)/c_L",
            "q_C = f_Q·H_A·(Y_1 − Y_2)",
        ),
        assumptions=(
            "The liquid carries the heat; its temperature depends only on how much it has taken up.",
            "The heat of absorption also sets how the equilibrium changes with temperature.",
            "Heat capacity of the solvent alone, without the absorbed substance.",
        ),
        limitations=(
            (
                "A gas that leaves warm or evaporates solvent takes heat to the top: the hottest place is then inside "
                "the tower and hotter than the outlet."
            ),
            "Above a rise of about 20 K compute the tower stage by stage with heat balances.",
        ),
        sources=(WARMING,),
        related=(
            "mechanical/X-5001",
            "mechanical/X-5003",
            "mechanical/X-6001",
            "mechanical/S-4108",
        ),
        formula=_formula,
    )
)
