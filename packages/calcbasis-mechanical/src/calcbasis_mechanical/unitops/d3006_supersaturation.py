"""mechanical/D-3006 — supersaturation in its usual forms."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SUPERSATURATION, positive

CALC_ID = "mechanical/D-3006"

GAS_CONSTANT = 8.314463


def _formula(v, ctx):
    ratio = v["concentration"] / v["solubility"]
    out = {
        "concentration_difference": v["concentration"] - v["solubility"],
        "supersaturation_ratio": ratio,
        "relative_supersaturation": ratio - 1.0,
        "log_supersaturation": math.log(ratio),
    }
    if ratio < 1.0:
        ctx.warn("undersaturated", "The solution is undersaturated: crystals dissolve in it.")
    if v["solubility_slope"] is not None:
        out["undercooling"] = out["concentration_difference"] / v["solubility_slope"]
    if v["temperature"] is not None:
        kelvin = v["temperature"] + 273.15
        out["driving_force"] = v["ions"] * GAS_CONSTANT * kelvin * math.log(ratio) / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Supersaturation of a solution",
        version="1.0.0",
        summary=(
            "Supersaturation as a difference, a ratio and a relative value from the concentration and the "
            "solubility, with the undercooling that belongs to it and the thermodynamic driving force of "
            "crystallization."
        ),
        keywords=(
            "supersaturation ratio",
            "relative supersaturation",
            "undercooling",
            "driving force crystallization",
            "metastable zone",
            "saturation index",
            "过饱和度",
            "过饱和比",
            "相对过饱和度",
            "过冷度",
            "结晶推动力",
            "介稳区",
        ),
        inputs=(
            positive("concentration", "Concentration of the solution, kg of solute per kg of solvent.", "1", "c"),
            positive("solubility", "Solubility at the same temperature, in the same form.", "1", "c_s"),
            positive(
                "solubility_slope",
                "Rise of the solubility per degree near this temperature.",
                "1/K",
                "k_s",
                required=False,
            ),
            Param(
                "temperature",
                "Temperature of the solution, for the driving force.",
                unit="degC",
                symbol="t",
                required=False,
                hard_min=-100.0,
                hard_max=1000.0,
            ),
            positive(
                "ions",
                "Ions each formula unit gives: 1 for sugar, 2 for NaCl.",
                "1",
                "ν",
                required=False,
                default=1.0,
                default_reason="a substance that does not split into ions",
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("concentration_difference", "Concentration above the solubility.", "1", "Δc"),
            Output("supersaturation_ratio", "Concentration over the solubility.", "1", "S"),
            Output("relative_supersaturation", "Excess over the solubility.", "1", "σ"),
            Output("log_supersaturation", "Natural logarithm of the ratio.", "1", "l_S"),
            Output("undercooling", "Temperature below the saturation temperature.", "delta_degC", "Δt_u"),
            Output("driving_force", "Difference of the chemical potential per mole.", "kJ/mol", "Δμ"),
        ),
        formulas=(
            "Δc = c − c_s",
            "S = c/c_s, σ = S − 1, l_S = ln S",
            "Δt_u = Δc/k_s",
            "Δμ = ν·R·(t + 273.15)·ln S/1000",
        ),
        assumptions=(("The activity of the solute grows in proportion to its concentration."),),
        limitations=(
            ("Concentrated salt solutions need activities instead of concentrations for the driving force."),
            ("How far a solution can be supersaturated before crystals appear must be measured."),
        ),
        sources=(SUPERSATURATION,),
        related=(
            "mechanical/D-3001",
            "mechanical/D-3201",
        ),
        formula=_formula,
    )
)
