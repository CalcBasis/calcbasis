"""mechanical/U-8104 — critical temperature of a stirred or liquid content."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import GAS_CONSTANT, ZERO, bisect, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-8104"


def _formula(v, ctx):
    base = v["reference_temperature"] + ZERO
    ratio = 1000.0 * v["activation_energy"] / GAS_CONSTANT
    transfer = v["heat_transfer"] * v["area"]
    strength = math.log(v["mass"] * v["heat_rate"]) + ratio / base

    def log_heat(kelvin):
        return strength - ratio / kelvin

    # The slope of the heat release rises up to E_a/(2·R).
    low, high = 20.0, ratio / 2.0
    if high <= low:
        raise scope_error(CALC_ID, "the activation energy is too low for a runaway.", "Check activation_energy.")

    def slope(kelvin):
        return log_heat(kelvin) + math.log(ratio / kelvin**2)

    if not slope(low) < math.log(transfer) < slope(high):
        raise scope_error(CALC_ID, "there is no critical temperature in a sensible range.", "Check the inputs.")
    point = bisect(lambda x: slope(x) - math.log(transfer), low, high)
    gap = point**2 / ratio
    ambient = point - gap
    if point > 1000.0 or ambient <= 0.0:
        raise scope_error(CALC_ID, "the critical temperature lies outside a sensible range.", "Check the inputs.")
    out = {"critical_ambient": ambient - ZERO, "no_return": point - ZERO, "critical_difference": gap}
    if v["ambient_temperature"] is not None:
        actual = v["ambient_temperature"] + ZERO
        out["margin"] = ambient - actual

        def excess(kelvin):
            return math.exp(log_heat(kelvin)) / transfer - (kelvin - actual)

        if actual < ambient:
            out["steady_temperature"] = bisect(lambda x: -excess(x), actual, point) - ZERO
            top = point + gap
            while excess(top) < 0.0 and top < ratio:
                top += gap
            if excess(top) >= 0.0:
                out["unstable_temperature"] = bisect(excess, point, top) - ZERO
        else:
            ctx.warn("runs_away", "The surroundings are warmer than the critical temperature: the content runs away.")
        root = actual * (1.0 - 4.0 * actual / ratio)
        if root > 0.0:
            # T − R·T²/E = T_a, the smaller root.
            hot = ratio / 2.0 * (1.0 - math.sqrt(1.0 - 4.0 * actual / ratio))
            out["transfer_needed"] = math.exp(slope(hot))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Critical temperature of a liquid content cooled through its wall (Semenov)",
        version="1.0.0",
        summary=(
            "Highest temperature of the surroundings or coolant at which a self-heating liquid of uniform "
            "temperature stays under control, its temperature at this point, and the margin or steady temperature "
            "at the actual surroundings."
        ),
        keywords=(
            "Semenov",
            "critical ambient temperature",
            "thermal explosion theory",
            "self-heating liquid storage",
            "temperature of no return",
            "runaway tank",
            "谢苗诺夫",
            "临界温度",
            "不归还温度",
            "热爆炸",
            "自加热",
            "储罐失控温度",
        ),
        inputs=(
            positive("heat_rate", "Heat released per mass at the reference temperature.", "W/kg", "q_0"),
            temperature("reference_temperature", "Temperature of the heat release.", "t_0"),
            positive("activation_energy", "Activation energy of the heat release.", "kJ/mol", "E_a"),
            positive("mass", "Mass of the content.", "kg", "m"),
            positive(
                "heat_transfer",
                "Overall heat transfer coefficient to the surroundings or the coolant.",
                "W/(m**2*K)",
                "U",
            ),
            positive("area", "Surface that gives off the heat.", "m**2", "A_h"),
            temperature(
                "ambient_temperature", "Actual temperature of the surroundings or the coolant.", "t_a", required=False
            ),
        ),
        outputs=(
            Output("critical_ambient", "Critical temperature of the surroundings or the coolant.", "degC", "t_ac"),
            Output("no_return", "Temperature of the content at this point, beyond which it runs away.", "degC", "t_nr"),
            Output("critical_difference", "Difference of both.", "delta_degC", "Δ t_c"),
            Output("margin", "Critical less actual temperature of the surroundings.", "delta_degC", "Δ_a"),
            Output("steady_temperature", "Steady temperature of the content.", "degC", "t_s"),
            Output(
                "unstable_temperature",
                "Temperature above which the content runs away at the actual surroundings.",
                "degC",
                "t_u",
            ),
            Output("transfer_needed", "Least coefficient times area for the actual surroundings.", "W/K", "U_A"),
        ),
        formulas=(
            "q(T) = q_0·exp[(E_a/R)·(1/T_0 − 1/T)]",
            "m·q(T_nr)·E_a/(R·T_nr²) = U·A_h",
            "Δt_c = R·T_nr²/E_a, t_ac = t_nr − Δt_c",
            "m·q(T_s) = U·A_h·(t_s − t_a)",
        ),
        assumptions=(
            "The content has one temperature: stirred, or a thin liquid that moves by itself.",
            "The reactant is not used up, which is on the safe side.",
        ),
        limitations=(
            "Solids and thick liquids have a hot core; use U-8105.",
            (
                "This is not the self-accelerating decomposition temperature of the transport rules, which has its "
                "own test."
            ),
            "Autocatalytic decompositions are not covered.",
            (
                "Use measured heats and rates from calorimetry. A safety assessment needs a specialist and the local "
                "rules."
            ),
        ),
        sources=(
            own(
                "Heat released equal to heat given off, with equal slopes",
                "Both conditions together give the last steady state; the full equation of Arrhenius is used without expansion.",
            ),
        ),
        related=(
            "mechanical/U-8105",
            "mechanical/U-8101",
            "mechanical/U-5004",
            "mechanical/U-8107",
        ),
        formula=_formula,
    )
)
