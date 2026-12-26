"""mechanical/U-1007 — feed of a reactor from the yearly output."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MOLE_BALANCE, positive

CALC_ID = "mechanical/U-1007"


def _formula(v, ctx):
    rate = 1000.0 * v["annual_output"] / v["operating_hours"]
    made = rate / (v["recovery"] * v["product_molar_mass"])
    fed = made * v["reactant_coefficient"] / (v["product_coefficient"] * v["conversion"] * v["selectivity"])
    raw = fed * v["reactant_molar_mass"] / v["purity"]
    out = {
        "product_rate": rate,
        "product_made": made,
        "reactant_flow": fed,
        "raw_material_rate": raw,
        "raw_material_per_product": 1000.0 * raw / rate,
    }
    if v["batch_cycle"] is not None:
        turns = math.floor(v["operating_hours"] / v["batch_cycle"] * (1.0 + 1e-12))
        if turns < 1:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: one batch takes longer than the year.", hint="Check batch_cycle."
            )
        batches = v["reactors"] * turns
        out["batches_per_year"] = batches
        out["product_per_batch"] = 1000.0 * v["annual_output"] / batches
        out["raw_material_per_batch"] = out["product_per_batch"] * raw / rate
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reactor feed and batch size from the yearly output",
        version="1.0.0",
        summary=(
            "Feed of the key reactant per hour and per batch, product per batch and number of batches from the "
            "yearly output, the conversion, the selectivity and the losses behind the reactor."
        ),
        keywords=(
            "production rate reactor feed",
            "annual capacity to feed rate",
            "batch size from annual output",
            "raw material consumption",
            "number of batches per year",
            "年产量",
            "投料量",
            "每批投料",
            "原料单耗",
            "反应器进料量",
        ),
        inputs=(
            positive("annual_output", "Product per year, as pure substance.", "t", "m_a"),
            positive("operating_hours", "Operating time per year.", "h", "h_a", hard_max=8784.0),
            positive("product_molar_mass", "Molar mass of the product.", "g/mol", "M_P"),
            positive("reactant_molar_mass", "Molar mass of the key reactant.", "g/mol", "M_A"),
            Param(
                "conversion",
                "Conversion of the key reactant.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "selectivity",
                "Selectivity to the product.",
                unit="1",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="no side reaction",
            ),
            Param(
                "recovery",
                "Share of the product that survives separation and purification.",
                unit="1",
                symbol="η_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="no loss",
            ),
            Param(
                "purity",
                "Mass fraction of the key reactant in the raw material.",
                unit="1",
                symbol="w_A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="pure raw material",
            ),
            positive(
                "reactant_coefficient",
                "Moles of the key reactant in the equation of the reaction.",
                "1",
                "a",
                required=False,
                default=1.0,
                default_reason="one mole",
            ),
            positive(
                "product_coefficient",
                "Moles of the product in the equation of the reaction.",
                "1",
                "p",
                required=False,
                default=1.0,
                default_reason="one mole",
            ),
            positive(
                "batch_cycle",
                "Time from one batch to the next in one reactor, for batch operation.",
                "h",
                "τ_c",
                required=False,
            ),
            positive(
                "reactors",
                "Number of reactors that work side by side.",
                "1",
                "N_r",
                required=False,
                whole=True,
                default=1.0,
                default_reason="one reactor",
            ),
        ),
        outputs=(
            Output("product_rate", "Product per hour of operation.", "kg/h", "m_h"),
            Output("product_made", "Product that has to be formed in the reactor.", "kmol/h", "F_P"),
            Output("reactant_flow", "Key reactant fed.", "kmol/h", "F_A0"),
            Output("raw_material_rate", "Raw material fed.", "kg/h", "m_r"),
            Output(
                "raw_material_per_product",
                "Raw material per tonne of product, unconverted reactant not recycled.",
                "kg/t",
                "e_r",
            ),
            Output("batches_per_year", "Batches per year in all reactors, whole number.", "1", "N_b"),
            Output("product_per_batch", "Pure product per batch.", "kg", "m_b"),
            Output("raw_material_per_batch", "Raw material per batch.", "kg", "m_c"),
        ),
        formulas=(
            "m_h = 1000·m_a/h_a, F_P = m_h/(η_r·M_P)",
            "F_A0 = F_P·a/(p·X·S), m_r = F_A0·M_A/w_A, e_r = 1000·m_r/m_h",
            "N_b = N_r·floor(h_a/τ_c)",
            "m_b = 1000·m_a/N_b, m_c = m_b·e_r/1000",
        ),
        assumptions=("Production is spread evenly over the operating time.",),
        limitations=(
            (
                "Unconverted reactant is taken as lost. If it is recycled, use the conversion of the whole loop, see "
                "mechanical/U-1006."
            ),
            "The volume of the vessel and the number of vessels are in mechanical/S-7009.",
        ),
        sources=(MOLE_BALANCE,),
        related=(
            "mechanical/U-1001",
            "mechanical/U-1006",
            "mechanical/S-7009",
        ),
        formula=_formula,
    )
)
