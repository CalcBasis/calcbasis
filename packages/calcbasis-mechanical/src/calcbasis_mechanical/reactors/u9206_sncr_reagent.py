"""mechanical/U-9206 — SNCR reagent and stoichiometric ratio."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, positive, scope_error
from ._treatment import BURNER, LB_MMBTU, M_NO2, MOLAR_MASS, SNCR_MANUAL, SOLUTION, needs_density, solution

CALC_ID = "mechanical/U-9206"


def _formula(v, ctx):
    if needs_density(v):
        raise missing(CALC_ID, "the density belongs to another strength.", "Give solution_density.")
    kind = v["reagent"]
    ratio = v["normalized_ratio"]
    if ratio is None:
        if kind != "urea":
            raise missing(CALC_ID, "the estimate is for urea only.", "Give normalized_ratio.")
        if v["removal"] > 0.5:
            raise scope_error(CALC_ID, "the estimate ends at 50 % removal.", "Give normalized_ratio.")
        nox = v["nox_in"] / LB_MMBTU
        ratio = (2.0 * nox + 0.7) * v["removal"] / nox
    if ratio < v["removal"]:
        raise scope_error(CALC_ID, "there is less reagent than NOx to be removed.", "Raise normalized_ratio.")
    groups = 1.0 if kind == "ammonia" else 2.0
    inlet = 0.0036 * v["nox_in"] * v["heat_input"]
    return {
        "ratio_used": ratio,
        "ratio_reagent": ratio / groups,
        "utilization": v["removal"] / ratio,
        **solution(v, inlet * ratio / groups * MOLAR_MASS[kind] / M_NO2),
        "nox_removed": inlet * v["removal"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reagent of an SNCR plant and normalized stoichiometric ratio",
        version="1.0.0",
        summary=(
            "Normalized stoichiometric ratio for selective noncatalytic reduction in a furnace, estimated for "
            "urea or given, with the use of the reagent, the stored solution and the tank."
        ),
        keywords=(
            "SNCR",
            "selective noncatalytic reduction",
            "normalized stoichiometric ratio",
            "NSR",
            "urea injection furnace",
            "reagent utilization",
            "SNCR脱硝",
            "炉内喷尿素",
            "归一化摩尔比",
            "氨氮比",
            "尿素溶液用量",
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
                hard_max=0.9,
            ),
            positive(
                "normalized_ratio",
                "Moles of NH2 groups injected per mole of NOx in the gas.",
                "1",
                "r_n",
                required=False,
                default_reason="estimated for urea from the inlet NOx and the removal; valid up to 50 % removal",
            ),
            *SOLUTION,
        ),
        outputs=(
            Output("ratio_used", "Normalized stoichiometric ratio.", "1", "r_u"),
            Output("ratio_reagent", "Moles of reagent per mole of NOx in the gas.", "1", "r_a"),
            Output("utilization", "Share of the reagent that reacts with NOx.", "1", "η_r"),
            Output("reagent_flow", "Pure reagent.", "kg/h", "m_r"),
            Output("solution_flow", "Stored solution.", "kg/h", "m_s"),
            Output("solution_volume", "Volume flow of the stored solution.", "L/h", "V_s"),
            Output("tank_volume", "Volume of solution for the storage time.", "m**3", "V_t"),
            Output("nox_removed", "NOx removed, as NO2.", "kg/h", "m_N"),
        ),
        formulas=(
            "r_u = (2·x_N + 0.7)·η_N/x_N with x_N in lb/MMBtu, for urea",
            "r_a = r_u/s_r, s_r = 1 for ammonia, 2 for urea; η_r = η_N/r_u",
            "m_r = 0.0036·x_N·Q_B·r_a·M_r/46.01",
            "m_s = m_r/w_s, V_s = 1000·m_s/ρ_s, V_t = 24·V_s·t_s/1000",
            "m_N = 0.0036·x_N·Q_B·η_N",
        ),
        assumptions=("NOx counted as NO2 on the gross heating value.",),
        limitations=(
            (
                "The manual says that the estimated ratio must not be used for the design of equipment or for "
                "guarantees."
            ),
            "The furnace must offer the temperature window and the residence time; the supplier checks this.",
        ),
        sources=(SNCR_MANUAL,),
        related=(
            "mechanical/U-9204",
            "mechanical/U-9201",
        ),
        formula=_formula,
    )
)
