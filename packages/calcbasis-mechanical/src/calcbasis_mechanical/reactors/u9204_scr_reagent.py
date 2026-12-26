"""mechanical/U-9204 — reagent use and storage of an SCR plant."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, positive
from ._treatment import BURNER, M_NO2, MOLAR_MASS, SCR_MANUAL, SOLUTION, needs_density, solution

CALC_ID = "mechanical/U-9204"


def _formula(v, ctx):
    if needs_density(v):
        raise missing(CALC_ID, "the density belongs to another strength.", "Give solution_density.")
    kind = v["reagent"]
    ratio = v["stoichiometric_ratio"] or (1.05 if kind == "ammonia" else 0.525)
    removed = 0.0036 * v["nox_in"] * v["heat_input"] * v["removal"]
    if ratio < (1.0 if kind == "ammonia" else 0.5):
        ctx.warn("little_reagent", "Less reagent than the reaction needs.")
    out = solution(v, removed * ratio * MOLAR_MASS[kind] / M_NO2)
    return {**out, "nox_removed": removed, "ratio_used": ratio}


register(
    Calculation(
        id=CALC_ID,
        name="Ammonia or urea use and storage tank of an SCR plant",
        version="1.0.0",
        summary=(
            "Reagent for selective catalytic reduction from the heat input, the inlet NOx, the removal and the "
            "stoichiometric ratio, with the flow of the stored solution and the tank for a number of days."
        ),
        keywords=(
            "SCR ammonia consumption",
            "urea consumption SCR",
            "aqueous ammonia storage tank",
            "reagent flow DeNOx",
            "stoichiometric ratio factor",
            "氨耗量",
            "尿素耗量",
            "氨水储罐",
            "脱硝还原剂",
            "SCR还原剂用量",
        ),
        inputs=(
            *BURNER,
            Param(
                "removal",
                "Share of the NOx to be removed.",
                unit="1",
                symbol="η_N",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99,
            ),
            positive(
                "stoichiometric_ratio",
                "Moles of reagent injected per mole of NOx removed.",
                "1",
                "r_s",
                required=False,
                default_reason="1.05 for ammonia, 0.525 for urea, the typical values of the manual",
            ),
            *SOLUTION,
        ),
        outputs=(
            Output("reagent_flow", "Pure reagent.", "kg/h", "m_r"),
            Output("solution_flow", "Stored solution.", "kg/h", "m_s"),
            Output("solution_volume", "Volume flow of the stored solution.", "L/h", "V_s"),
            Output("tank_volume", "Volume of solution for the storage time.", "m**3", "V_t"),
            Output("nox_removed", "NOx removed, as NO2.", "kg/h", "m_N"),
            Output("ratio_used", "Moles of reagent per mole of NOx removed.", "1", "r_u"),
        ),
        formulas=(
            "m_N = 0.0036·x_N·Q_B·η_N",
            "m_r = m_N·r_u·M_r/46.01, M_r = 17.03 for ammonia, 60.06 for urea",
            "m_s = m_r/w_s, V_s = 1000·m_s/ρ_s, V_t = 24·V_s·t_s/1000",
        ),
        assumptions=(
            "NOx counted as NO2 on the gross heating value.",
            "Full load; the tank is not reduced for part load.",
        ),
        limitations=("Safety rules for stored ammonia limit quantity and strength; they are not checked here.",),
        sources=(SCR_MANUAL,),
        related=(
            "mechanical/U-9201",
            "mechanical/U-9202",
            "mechanical/U-9206",
        ),
        formula=_formula,
    )
)
