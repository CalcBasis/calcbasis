"""mechanical/R-7202 — Crack control of a prestressed member by stress (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE_GRADE,
)
from ._prestress import (
    CONCRETE,
    SCOPE,
    gb50010,
    signed,
)

CALC_ID = "mechanical/R-7202"


def _formula(v, ctx):
    kind = v["crack_class"]
    ftk = CONCRETE[v["concrete"]][2]
    limit = 0.0 if kind == "one" else ftk

    def edge(moment, force):
        return moment * 1e6 / v["section_modulus"] + force * 1e3 / v["section_area"]

    stress = edge(v["moment"], v["axial_force"])
    rest = stress - v["prestress"]
    result = {
        "edge_stress": stress,
        "net_stress": rest,
        "stress_limit": limit,
        "utilization": 100.0 * stress / (v["prestress"] + limit),
        "needed_prestress": max(stress - limit, 0.0),
        "zero_moment": max(v["prestress"] - v["axial_force"] * 1e3 / v["section_area"], 0.0)
        * v["section_modulus"]
        / 1e6,
    }
    if rest > limit * (1.0 + 1e-9) + 1e-9:
        ctx.warn(
            "tension_too_high",
            "The tension at the edge is above the limit of this class. Use more prestress or a larger section.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crack control of a prestressed member by stress (GB/T 50010)",
        version="1.0.0",
        summary="Tension at the edge of a prestressed member under service loads and its limit for the crack classes one, two and three (environment 2a), to GB/T 50010, 7.1.1 and 7.1.5.",
        keywords=(
            "crack control",
            "decompression",
            "full prestress",
            "serviceability",
            "tensile stress",
            "GB/T 50010",
            "抗裂验算",
            "裂缝控制等级",
            "一级",
            "二级",
            "受拉边缘应力",
        ),
        inputs=(
            Param(
                "crack_class",
                "one: no tension at all, for environment 3. two: tension up to f_tk, for environment 2b. three_2a: the extra check of class three in environment 2a (Table 3.4.5).",
                kind="choice",
                choices=("one", "two", "three_2a"),
            ),
            not_negative(
                "moment",
                "Moment, with the secondary moment, positive for tension at the edge you check. Characteristic load for classes one and two, quasi-permanent load for three_2a.",
                "kN*m",
                "M_k",
            ),
            signed("axial_force", "Axial force of the same load, tension positive.", "kN", "N_k", 0.0, "bending alone"),
            positive("section_modulus", "Section modulus of the transformed section for this edge.", "mm**3", "W_0"),
            positive("section_area", "Area of the transformed section.", "mm**2", "A_0"),
            positive(
                "prestress",
                "Compression at this edge from the prestress after all losses (mechanical/R-7201).",
                "MPa",
                "σ_pc",
            ),
            CONCRETE_GRADE,
        ),
        outputs=(
            Output("net_stress", "Stress at the edge with the prestress. Above zero means tension.", "MPa", "σ_net"),
            Output("stress_limit", "Limit of this stress.", "MPa", "σ_lim"),
            Output("edge_stress", "Stress from the loads alone.", "MPa", "σ_ck"),
            Output("utilization", "Stress from the loads over prestress and limit together.", "percent", "η"),
            Output("needed_prestress", "Smallest prestress at the edge for this load.", "MPa", "σ_req"),
            Output("zero_moment", "Moment at which the stress at the edge is zero.", "kN*m", "M_0"),
        ),
        formulas=(
            "σ_ck = M_k/W_0 + N_k/A_0",
            "σ_net = σ_ck − σ_pc ≤ σ_lim",
            "Class one: σ_lim = 0. Class two and three_2a: σ_lim = f_tk",
            "η = σ_ck/(σ_pc + σ_lim)",
            "σ_req = σ_ck − σ_lim",
            "M_0 = (σ_pc − N_k/A_0)·W_0",
        ),
        assumptions=("The section is not cracked.",),
        limitations=(
            SCOPE,
            "Class two does not mean that there are surely no cracks. The standard only makes them unlikely.",
            "In class three the crack width counts too (mechanical/R-7204).",
            "The main stresses in the web of classes one and two need their own check (7.1.6).",
            "Trusses, brackets and two-way slabs in environment 1 follow class two, and roof beams and one-way slabs there follow the rules of environment 2a (Table 3.4.5, note 3).",
        ),
        sources=(
            gb50010("7.1.1, 7.1.5", "Limits and stresses at the edge."),
            gb50010("3.4.5", "Crack classes and environment."),
        ),
        related=(
            "mechanical/R-7201",
            "mechanical/R-7204",
            "mechanical/R-7208",
        ),
        formula=_formula,
    )
)
