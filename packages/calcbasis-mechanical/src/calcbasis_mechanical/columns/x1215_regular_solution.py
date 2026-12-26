"""mechanical/X-1215 — regular solution activity coefficients."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import R_GAS, ZERO, inner_fraction, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-1215"


THEORY = own(
    "Regular solution theory of Hildebrand and Scatchard",
    "The excess energy V·φ_1·φ_2·(δ_1 − δ_2)² gives the coefficients; its curvature gives the split.",
)


def _formula(v, ctx):
    x, one, two = v["light_fraction"], v["volume_1"], v["volume_2"]
    kelvin = v["temperature"] + ZERO
    if kelvin <= 0.0:
        raise value_error(CALC_ID, "the temperature must be above absolute zero.", "Check the temperature.")
    rt = R_GAS * kelvin  # J/mol = MPa·cm³/mol
    volume = x * one + (1.0 - x) * two
    share = x * one / volume
    gap = (v["parameter_1"] - v["parameter_2"]) ** 2
    logs = [one * (1.0 - share) ** 2 * gap / rt, two * share**2 * gap / rt, one * gap / rt, two * gap / rt]
    if max(logs) > 100.0:
        raise scope_error(CALC_ID, "the solubility parameters are too far apart.", "Check the parameters.")
    middle = two / (one + math.sqrt(one * one - one * two + two * two))
    mixed = middle * one + (1.0 - middle) * two
    critical = 2.0 * middle * (1.0 - middle) * (one * two) ** 2 * gap / (R_GAS * mixed**3)
    if 2.0 * x * (1.0 - x) * (one * two) ** 2 * gap / (R_GAS * volume**3) > kelvin:
        ctx.warn("two_liquids", "The liquid is not stable at this composition: it splits into two layers.")
    elif critical > kelvin:
        ctx.warn("split_near", "At this temperature the two liquids do not mix in all proportions.")
    return {
        "activity_1": math.exp(logs[0]),
        "activity_2": math.exp(logs[1]),
        "dilute_1": math.exp(logs[2]),
        "dilute_2": math.exp(logs[3]),
        "mixture_parameter": share * v["parameter_1"] + (1.0 - share) * v["parameter_2"],
        "critical_temperature": critical,
        "critical_fraction": middle,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Activity coefficients from solubility parameters: regular solution of two liquids",
        version="1.0.0",
        summary=(
            "Activity coefficients of two nonpolar liquids from their solubility parameters and molar volumes "
            "alone, with the limits at infinite dilution and the temperature below which the liquid splits."
        ),
        keywords=(
            "regular solution theory",
            "Scatchard-Hildebrand",
            "solubility parameter",
            "Hildebrand parameter",
            "activity coefficient without data",
            "正规溶液",
            "溶解度参数",
            "活度系数 估算",
            "非极性 混合物",
            "Hildebrand",
        ),
        inputs=(
            inner_fraction("light_fraction", "Mole fraction of component 1 in the liquid.", "x_1"),
            temperature("temperature", "Temperature of the liquid.", "t"),
            positive("volume_1", "Molar volume of liquid 1.", "cm**3/mol", "V_1"),
            positive("volume_2", "Molar volume of liquid 2.", "cm**3/mol", "V_2"),
            positive("parameter_1", "Solubility parameter of component 1.", "MPa**0.5", "δ_1", hard_max=100.0),
            positive("parameter_2", "Solubility parameter of component 2.", "MPa**0.5", "δ_2", hard_max=100.0),
        ),
        outputs=(
            Output("activity_1", "Activity coefficient of component 1.", "1", "γ_1"),
            Output("activity_2", "Activity coefficient of component 2.", "1", "γ_2"),
            Output("dilute_1", "Activity coefficient of a trace of component 1 in component 2.", "1", "γ_A"),
            Output("dilute_2", "Activity coefficient of a trace of component 2 in component 1.", "1", "γ_B"),
            Output("mixture_parameter", "Solubility parameter of the mixture.", "MPa**0.5", "δ_m"),
            Output(
                "critical_temperature", "Highest temperature at which this theory lets the liquid split.", "K", "T_c"
            ),
            Output("critical_fraction", "Mole fraction of component 1 at this point.", "1", "x_c"),
        ),
        formulas=(
            "φ_1 = x_1·V_1/(x_1·V_1 + x_2·V_2), δ_m = φ_1·δ_1 + φ_2·δ_2",
            "ln γ_i = V_i·(δ_i − δ_m)²/(R·T)",
            "ln γ_A = V_1·(δ_1 − δ_2)²/(R·T), ln γ_B = V_2·(δ_1 − δ_2)²/(R·T)",
            "x_c = V_2/(V_1 + √(V_1² − V_1·V_2 + V_2²))",
            "T_c = 2·x_c·(1 − x_c)·V_1²·V_2²·(δ_1 − δ_2)²/[R·(x_c·V_1 + (1 − x_c)·V_2)³]",
        ),
        assumptions=(
            (
                "The molecules mix at random and without change of volume. The attraction between unlike molecules is "
                "the geometric mean of the two pure ones."
            ),
            ("The solubility parameters may be those for 25 °C at any temperature: their difference changes little."),
        ),
        limitations=(
            (
                "For nonpolar liquids such as hydrocarbons only. With water, alcohols, acids or amines the result is "
                "wrong."
            ),
            (
                "The theory gives only coefficients above 1. For design take measured data and fit them, for instance "
                "with mechanical/X-1207."
            ),
        ),
        sources=(THEORY,),
        related=(
            "mechanical/X-1203",
            "mechanical/X-1207",
            "mechanical/X-1204",
            "mechanical/X-1210",
        ),
        formula=_formula,
    )
)
