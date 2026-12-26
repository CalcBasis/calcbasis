"""mechanical/U-3304 — selectivity of parallel reactions."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GAS_CONSTANT, LECTURE_SELECTIVITY, ZERO, missing, positive, temperature
from ._thermal import gauss

CALC_ID = "mechanical/U-3304"


def _formula(v, ctx):
    a0, b0, x = v["concentration_a"], v["concentration_b"], v["conversion"]
    gap_a = v["wanted_order_a"] - v["unwanted_order_a"]
    gap_b = v["wanted_order_b"] - v["unwanted_order_b"]
    if b0 is None and (v["wanted_order_b"] > 0.0 or v["unwanted_order_b"] > 0.0):
        raise missing(CALC_ID, "the orders in B need its concentration.", "Give concentration_b.")
    if b0 is not None and a0 * x >= b0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: B runs out before this conversion.", hint="Lower conversion or feed more B."
        )
    ratio = v["wanted_constant"] / v["unwanted_constant"]
    out = {"order_gap_a": gap_a, "order_gap_b": gap_b}
    energies = (v["wanted_energy"], v["unwanted_energy"])
    if None not in energies:
        out["energy_gap"] = energies[0] - energies[1]
    if v["temperature"] is not None:
        if v["reference_temperature"] is None or None in energies:
            raise missing(
                CALC_ID,
                "another temperature needs the activation energies.",
                "Give reference_temperature, wanted_energy and unwanted_energy.",
            )
        step = 1.0 / (v["reference_temperature"] + ZERO) - 1.0 / (v["temperature"] + ZERO)
        ratio *= math.exp(max(min(1000.0 * (energies[0] - energies[1]) / GAS_CONSTANT * step, 300.0), -300.0))

    def selectivity(done):
        return ratio * (a0 * (1.0 - done)) ** gap_a * ((b0 - a0 * done) ** gap_b if b0 is not None else 1.0)

    def share(done):
        s = selectivity(done)
        return s / (1.0 + s)

    # The substitution done = 1 − exp(−w) keeps the end of the reaction smooth.
    end = -math.log1p(-x)
    plug = gauss(lambda w: math.exp(-w) * share(-math.expm1(-w)), 0.0, end) / x if x > 0.0 else share(0.0)
    tank = share(x)
    out |= {
        "selectivity_feed": selectivity(0.0),
        "selectivity_end": selectivity(x),
        "share_plug_flow": plug,
        "share_tank": tank,
        "yield_plug_flow": plug * x,
        "yield_tank": tank * x,
    }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Selectivity of parallel reactions and how to feed the reactor",
        version="1.0.0",
        summary=(
            "Selectivity of a wanted reaction against an unwanted one that uses the same reactants, at a point "
            "and over a plug flow or batch reactor and a stirred tank, with the effect of concentration and "
            "temperature."
        ),
        keywords=(
            "parallel reactions selectivity",
            "competing reactions",
            "instantaneous selectivity",
            "selectivity plug flow or stirred tank",
            "choice of reactor selectivity",
            "平行反应",
            "选择性",
            "竞争反应",
            "瞬时选择性",
            "加料方式",
            "反应器选型",
        ),
        inputs=(
            positive(
                "wanted_constant",
                "Rate constant of the wanted reaction with mol/L and min, at the reference temperature.",
                "1",
                "k_D",
            ),
            positive("unwanted_constant", "Rate constant of the unwanted reaction in the same units.", "1", "k_U"),
            Param(
                "wanted_order_a",
                "Order of the wanted reaction in A.",
                unit="1",
                symbol="α_1",
                hard_min=0.0,
                hard_max=4.0,
            ),
            Param(
                "unwanted_order_a",
                "Order of the unwanted reaction in A.",
                unit="1",
                symbol="α_2",
                hard_min=0.0,
                hard_max=4.0,
            ),
            Param(
                "wanted_order_b",
                "Order of the wanted reaction in B.",
                unit="1",
                symbol="β_1",
                hard_min=0.0,
                hard_max=4.0,
                required=False,
                default=0.0,
                default_reason="A alone",
            ),
            Param(
                "unwanted_order_b",
                "Order of the unwanted reaction in B.",
                unit="1",
                symbol="β_2",
                hard_min=0.0,
                hard_max=4.0,
                required=False,
                default=0.0,
                default_reason="A alone",
            ),
            positive("concentration_a", "Concentration of A in the feed.", "mol/L", "C_A0"),
            positive("concentration_b", "Concentration of B in the feed.", "mol/L", "C_B0", required=False),
            Param("conversion", "Conversion of A.", unit="1", symbol="X", hard_min=0.0, hard_max=0.9999),
            temperature("reference_temperature", "Temperature of the rate constants.", "t_R", required=False),
            temperature("temperature", "Temperature of the reactor, if it is another one.", "t", required=False),
            positive("wanted_energy", "Activation energy of the wanted reaction.", "kJ/mol", "E_D", required=False),
            positive("unwanted_energy", "Activation energy of the unwanted reaction.", "kJ/mol", "E_U", required=False),
        ),
        outputs=(
            Output("selectivity_feed", "Wanted over unwanted rate at the feed composition.", "1", "S_0"),
            Output("selectivity_end", "Wanted over unwanted rate at the final composition.", "1", "S_1"),
            Output(
                "share_plug_flow",
                "Share of the converted A that becomes the wanted product in a plug flow or batch reactor.",
                "1",
                "φ_P",
            ),
            Output("share_tank", "The same in one stirred tank.", "1", "φ_T"),
            Output("yield_plug_flow", "Yield of the wanted product in a plug flow or batch reactor.", "1", "Y_P"),
            Output("yield_tank", "Yield in one stirred tank.", "1", "Y_T"),
            Output("order_gap_a", "Difference of the orders in A: above 0 keep A high.", "1", "Δ α"),
            Output("order_gap_b", "Difference of the orders in B: above 0 keep B high.", "1", "Δ β"),
            Output("energy_gap", "Difference of the activation energies: above 0 run hot.", "kJ/mol", "Δ E"),
        ),
        formulas=(
            "S = r_D/r_U = (k_D/k_U)·C_A^(α_1−α_2)·C_B^(β_1−β_2)",
            "φ = S/(1 + S)",
            "φ_P = mean of φ over C_A from C_A0 to C_A0·(1 − X), φ_T = φ at the outlet",
            "Y = φ·X; k at T as in mechanical/U-2001",
        ),
        assumptions=(
            "Both reactions use one mole of A, and of B if there is one, and give one mole of product.",
            "Constant density and temperature.",
        ),
        limitations=(
            (
                "Feeding B slowly or in portions keeps it low; that case lies between the two reactors and is not "
                "calculated."
            ),
            "If the product reacts on, use mechanical/U-3007.",
        ),
        sources=(LECTURE_SELECTIVITY,),
        related=(
            "mechanical/U-3007",
            "mechanical/U-1001",
            "mechanical/U-3002",
            "mechanical/U-2001",
        ),
        formula=_formula,
    )
)
