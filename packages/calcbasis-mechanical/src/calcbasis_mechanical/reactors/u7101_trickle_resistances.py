"""mechanical/U-7101 — resistances in series in a three-phase catalytic reactor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, positive

CALC_ID = "mechanical/U-7101"


def _formula(v, ctx):
    h, k = v["solubility_ratio"], v["effectiveness"] * v["rate_constant"] * v["bulk_density"]
    parts = {
        "gas_share": 1.0 / (h * v["gas_side"]) if v["gas_side"] is not None else 0.0,
        "liquid_share": 1.0 / v["liquid_side"],
        "solid_share": 1.0 / v["solid_side"],
        "reaction_share": 1.0 / k,
    }
    total = sum(parts.values())
    rate = v["gas_concentration"] / h / total
    out = {n: r / total for n, r in parts.items()} | {
        "rate_mass": rate / v["bulk_density"],
        "rate_volume": rate,
        "overall_constant": 1.0 / total,
        "surface_concentration": rate / k,
    }
    if (v["gas_flow"] is None) != (v["conversion"] is None):
        raise missing(CALC_ID, "the catalyst mass needs gas_flow and conversion.", "Give both or neither.")
    if v["conversion"] is not None:
        volume = v["gas_flow"] / 3600.0 * h * total * -math.log1p(-v["conversion"])
        out |= {"catalyst_mass": volume * v["bulk_density"], "bed_volume": volume}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas, liquid and catalyst: resistances in series and catalyst mass",
        version="1.0.0",
        summary=(
            "Rate of a reaction of a gas that must dissolve and diffuse to the catalyst in a trickle bed or "
            "slurry, the share of each resistance, and the catalyst mass for a conversion of the gas."
        ),
        keywords=(
            "three-phase reactor resistances",
            "trickle bed design",
            "overall rate constant",
            "gas-liquid-solid mass transfer",
            "hydrogenation rate",
            "slurry reactor resistances",
            "滴流床设计",
            "气液固串联阻力",
            "总传质系数",
            "加氢反应速率",
            "催化剂用量",
            "三相反应器",
            "控制步骤",
        ),
        inputs=(
            positive("gas_concentration", "Concentration of the reactant in the gas.", "mol/m**3", "C_G"),
            positive(
                "solubility_ratio", "Concentration in the gas over that in the liquid at equilibrium.", "1", "H_c"
            ),
            positive(
                "gas_side", "Mass transfer coefficient on the gas side, per bed volume.", "1/s", "k_G·a", required=False
            ),
            positive("liquid_side", "Mass transfer coefficient on the liquid side, per bed volume.", "1/s", "k_L·a"),
            positive(
                "solid_side",
                "Mass transfer coefficient from the liquid to the particles, per bed volume.",
                "1/s",
                "k_c·a",
            ),
            positive("rate_constant", "First order rate constant per mass of catalyst.", "m**3/(kg*s)", "k"),
            Param(
                "effectiveness",
                "Effectiveness factor of the particle.",
                unit="1",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="no limit by diffusion in the pores",
            ),
            positive("bulk_density", "Mass of catalyst per bed or slurry volume.", "kg/m**3", "ρ_b"),
            positive("gas_flow", "Gas flow at the conditions of the reactor.", "m**3/h", "q_G", required=False),
            Param(
                "conversion",
                "Wanted conversion of the gas reactant.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_max=0.999999,
                required=False,
            ),
        ),
        outputs=(
            Output("rate_mass", "Rate per mass of catalyst.", "mol/(kg*s)", "r_m"),
            Output("rate_volume", "Rate per bed volume.", "mol/(m**3*s)", "r_V"),
            Output("overall_constant", "Overall constant, per liquid concentration at equilibrium.", "1/s", "K_o"),
            Output("gas_share", "Share of the gas side in the resistance.", "1", "s_G"),
            Output("liquid_share", "Share of the liquid side.", "1", "s_L"),
            Output("solid_share", "Share of the way from the liquid to the particle.", "1", "s_S"),
            Output("reaction_share", "Share of the reaction with diffusion in the pores.", "1", "s_R"),
            Output("surface_concentration", "Concentration in the liquid at the catalyst.", "mol/m**3", "C_s"),
            Output("catalyst_mass", "Catalyst for the conversion.", "kg", "W"),
            Output("bed_volume", "Bed volume for the conversion.", "m**3", "V_b"),
        ),
        formulas=(
            "1/K_o = 1/(H_c·k_G·a) + 1/(k_L·a) + 1/(k_c·a) + 1/(η·k·ρ_b)",
            "r_V = K_o·C_G/H_c, r_m = r_V/ρ_b, C_s = r_V/(η·k·ρ_b)",
            "V_b = (q_G·H_c/K_o)·ln[1/(1 − X)], W = V_b·ρ_b",
        ),
        assumptions=(
            (
                "First order in the dissolved gas; the liquid reactant is in excess and its concentration is part of "
                "the rate constant."
            ),
            (
                "All surfaces wetted, constant temperature. For the conversion the gas flows as a plug with constant "
                "volume flow."
            ),
        ),
        limitations=(
            (
                "If the liquid reactant runs short, or a dry surface takes up the gas directly, the sum of "
                "resistances does not hold."
            ),
            "For hydrogen that is recycled in excess use the rate, not the conversion.",
        ),
        sources=(
            own(
                "Resistances in series",
                "Every step carries the same flow in the steady state, so the resistances add up; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-7201",
            "mechanical/U-6001",
            "mechanical/U-7104",
            "mechanical/U-7004",
        ),
        formula=_formula,
    )
)
