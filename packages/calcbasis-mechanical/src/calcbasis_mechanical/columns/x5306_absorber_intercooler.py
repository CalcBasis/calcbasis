"""mechanical/X-5306 — intercooler of an absorber."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._absorber import ratio, share
from ._common import R_GAS, ZERO, bisect, inner_fraction, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-5306"


COOLER = own(
    "Stages with a liquid that warms up and is cooled once",
    "Balance of the substance and of heat from the top of the tower down, stage by stage.",
)


def _formula(v, ctx):
    rich, lean, start = ratio(v["gas_in"]), ratio(v["gas_out"]), ratio(v["liquid_in"])
    if lean >= rich:
        raise value_error(CALC_ID, "the gas must leave leaner than it enters.", "Exchange gas_in and gas_out.")
    line, cold = v["liquid_ratio"], v["cooled_temperature"]
    t0 = v["liquid_temperature"] + ZERO
    per_mole = v["heat_of_absorption"] * 1000.0 / v["heat_capacity"]
    steep = v["heat_of_absorption"] * 1000.0 / R_GAS
    end = start + (rich - lean) / line

    def star(x, t):
        y = v["slope"] * math.exp(steep * (1.0 / t0 - 1.0 / (t + ZERO))) * share(x)
        return math.inf if y >= 1.0 else ratio(y)

    if star(start, v["liquid_temperature"]) >= lean:
        raise scope_error(
            CALC_ID,
            "the entering liquid already holds too much of the substance for this gas.",
            "Take leaner or colder liquid.",
        )

    def run(cooled):
        """Stages, temperature of the liquid ahead of the cooler, at the bottom; None if the gas is never reached."""
        from_x, from_t = start, v["liquid_temperature"]
        x_old, y, ahead = start, lean, None
        for n in range(1, 201):
            warm = lambda x: from_t + per_mole * (x - from_x)  # noqa: B023, E731
            if star(end, warm(end)) <= y:
                # The last stage would go beyond the bottom: count the part of it that is needed.
                x = bisect(lambda s: star(s, warm(s)) - y, x_old, max(2.0 * end, end + 1.0), 100)  # noqa: B023
                return n - 1 + (end - x_old) / (x - x_old), ahead, warm(end)
            x = bisect(lambda s: star(s, warm(s)) - y, x_old, end, 100)  # noqa: B023
            if x - x_old < 1e-9 * end:
                return None
            y = lean + line * (x - start)
            if n == cooled:
                ahead = warm(x)
                from_x, from_t = x, cold
            x_old = x
        return None

    plain = run(0)
    if v["cooler_stage"] is None:
        tries = [(run(k), k) for k in range(1, min(60, math.ceil(plain[0]) if plain else 60))]
        tries = [(r, k) for r, k in tries if r and r[1] is not None and r[1] > cold]
        if not tries:
            raise scope_error(
                CALC_ID,
                "one cooler at this temperature does not help on any stage.",
                "Take more liquid, a colder cooler or several coolers.",
            )
        best, stage = min(tries, key=lambda pair: pair[0][0])
    else:
        stage = round(v["cooler_stage"])
        best = run(stage)
        if best is None:
            raise scope_error(
                CALC_ID,
                "even with the cooler the liquid cannot take up the substance.",
                "Take more liquid, or put the cooler elsewhere.",
            )
        if best[1] is None:
            raise value_error(
                CALC_ID, f"the tower has no liquid below stage {stage}.", "Choose a stage nearer to the top."
            )
        if best[1] <= cold:
            raise value_error(
                CALC_ID,
                f"the liquid of stage {stage} is no warmer than behind the cooler.",
                "Choose a lower stage or a colder cooler.",
            )
    heat = line * v["heat_capacity"] * (best[1] - cold) / 1000.0
    out = {
        "stages_with": best[0],
        "used_stage": stage,
        "temperature_before": best[1],
        "temperature_out": best[2],
        "temperature_without": v["liquid_temperature"] + per_mole * (end - start),
        "heat": heat,
    }
    if plain:
        out["stages_without"] = plain[0]
        if best[0] >= plain[0]:
            ctx.warn("no_gain", "On this stage the cooler saves nothing.")
    else:
        ctx.warn("cooler_needed", "Without a cooler this amount of liquid cannot take up the substance.")
    if v["carrier_flow"] is not None:
        out["duty"] = v["carrier_flow"] * heat / 3.6
    if max(best[1], best[2]) - v["liquid_temperature"] > 30.0:
        ctx.warn(
            "large_rise", "The liquid warms by more than 30 K: consider several coolers and a balance stage by stage."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Intercooler of an absorber: best place, duty and stages saved",
        version="1.0.0",
        summary=(
            "Ideal stages of an absorber whose liquid warms up, without a cooler and with one cooler between two "
            "stages, the stage at which the cooler helps most, and its duty."
        ),
        keywords=(
            "absorber intercooler",
            "interstage cooling absorption",
            "side cooler absorber",
            "intercooled absorber stages",
            "absorption heat removal location",
            "级间冷却 吸收塔",
            "中间冷却器 位置",
            "吸收塔 段间冷却",
            "中段回流 冷却 吸收",
            "级间冷却 热负荷",
        ),
        inputs=(
            inner_fraction("gas_in", "Mole fraction of the substance in the entering gas.", "y_1"),
            inner_fraction("gas_out", "Mole fraction of the substance in the leaving gas.", "y_2"),
            Param(
                "liquid_in",
                "Mole fraction of the substance in the entering liquid.",
                symbol="x_2",
                default=0.0,
                default_reason="fresh solvent",
                hard_min=0.0,
                hard_max=0.95,
            ),
            positive(
                "slope",
                "Slope of the equilibrium line at the temperature of the entering liquid.",
                "1",
                "m",
                hard_max=1e6,
            ),
            temperature("liquid_temperature", "Temperature of the entering liquid.", "t_2"),
            positive("heat_of_absorption", "Heat set free per mole absorbed.", "kJ/mol", "H_A"),
            positive("heat_capacity", "Molar heat capacity of the solvent.", "J/(mol*K)", "c_L"),
            positive("liquid_ratio", "Solvent over carrier gas, both without the substance, in moles.", "1", "l_G"),
            temperature("cooled_temperature", "Temperature of the liquid behind the cooler.", "t_K"),
            Param(
                "cooler_stage",
                "Stage, counted from the top, whose liquid goes through the cooler. Without it the best stage is taken.",
                symbol="k",
                whole=True,
                hard_min=1.0,
                hard_max=100.0,
                required=False,
            ),
            positive("carrier_flow", "Flow of the carrier gas.", "kmol/h", "G_C", required=False),
        ),
        outputs=(
            Output("stages_without", "Ideal stages without a cooler.", "1", "N_0"),
            Output("stages_with", "Ideal stages with the cooler.", "1", "N_K"),
            Output("used_stage", "Stage whose liquid is cooled.", "1", "k_u"),
            Output("temperature_before", "Temperature of the liquid ahead of the cooler.", "degC", "t_v"),
            Output("temperature_out", "Temperature of the liquid at the bottom with the cooler.", "degC", "t_1"),
            Output("temperature_without", "The same without a cooler.", "degC", "t_1o"),
            Output("heat", "Duty of the cooler for each mole of carrier gas.", "kJ/mol", "q_K"),
            Output("duty", "Duty of the cooler.", "kW", "Q_K"),
        ),
        formulas=(
            "Y = y/(1 − y), X = x/(1 − x)",
            "Y_n+1 = Y_2 + l_G·(X_n − X_2)",
            "t = t_a + H_A·(X − X_a)/c_L, a: top or cooler",
            "m(t) = m·exp[H_A/R·(1/T_2 − 1/T)]",
            "stage: Y_n in equilibrium with X_n at t(X_n)",
            "k_u: smallest N_K",
            "q_K = l_G·c_L·(t_v − t_K), Q_K = G_C·q_K",
        ),
        assumptions=(
            (
                "All heat stays in the liquid, and the gas has the same temperature as the liquid on each stage only "
                "as far as the equilibrium counts."
            ),
            "The heat of absorption also sets how the equilibrium changes with temperature.",
            "All of the liquid of the stage goes through the cooler.",
        ),
        limitations=(
            (
                "A gas that carries heat or solvent vapour to the top moves the hottest place upwards. For the design "
                "take a balance stage by stage in both phases."
            ),
            "Stages are ideal; for trays divide by the efficiency, for packing the cooler sits between two beds.",
        ),
        sources=(COOLER,),
        related=(
            "mechanical/X-5301",
            "mechanical/X-5304",
            "mechanical/X-5001",
            "mechanical/X-5005",
        ),
        formula=_formula,
    )
)
