"""mechanical/C-6705 — Elastic shortening of a pile (JGJ 94, FHWA GEC 12)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec12, jgj94, positive
from ._lateral import between

CALC_ID = "mechanical/C-6705"
SCOPE = "Follows JGJ 94-2008 or FHWA GEC 12 (2016)."


def _formula(v, ctx):
    full = 1000.0 * v["load"] * v["pile_length"] / (v["elastic_modulus"] * 1000.0 * v["area"])
    factor = 1.0
    result = {}
    if v["method"] == "jgj94" and v["pile_kind"] == "friction":
        if v.get("pile_size") is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: pile_size is missing.",
                hint="The factor of a friction pile depends on l/d.",
            )
        slender = v["pile_length"] / v["pile_size"]
        factor = between(slender, (30.0, 50.0), (2.0 / 3.0, 0.5))
        result["slenderness"] = slender
    return {
        "shortening": factor * full,
        "shortening_factor": factor,
        "full_shortening": full,
        "stress": v["load"] / v["area"] / 1000.0,
        "axial_stiffness": 1000.0 * v["load"] / (factor * full),
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Elastic shortening of a pile (JGJ 94, FHWA GEC 12)",
        version="1.0.0",
        summary="Elastic shortening of a pile under its load, with the part of the load that friction takes out on the way, to JGJ 94-2008, 5.5.14, or FHWA GEC 12, 7.3.5.1.",
        keywords=(
            "how much shorter a pile gets under load",
            "桩受压后缩短多少",
            "桩会缩短多少",
            "elastic compression",
            "pile shortening",
            "pile settlement",
            "axial deformation",
            "PL/AE",
            "桩身压缩",
            "桩身弹性压缩",
            "桩的压缩变形",
            "桩身压缩系数",
            "单桩沉降",
            "JGJ 94",
            "GEC 12",
        ),
        inputs=(
            Param(
                "method",
                "Formula: jgj94 (with a factor for friction piles), or gec12 (the full load reaches the tip).",
                kind="choice",
                choices=("jgj94", "gec12"),
                default="jgj94",
                default_reason="it counts the friction",
            ),
            Param(
                "pile_kind",
                "Jgj94: does the pile stand on its tip, or does friction carry most of the load?",
                kind="choice",
                choices=("end_bearing", "friction"),
                default="end_bearing",
                default_reason="the larger value",
            ),
            positive("load", "Load at the pile head, without factors.", "kN", "Q"),
            positive("pile_length", "Length of the pile.", "m", "l"),
            positive("area", "Area of the pile section, of the wall for a pipe.", "m**2", "A_ps"),
            positive("elastic_modulus", "Elastic modulus of the pile.", "MPa", "E_c"),
            positive("pile_size", "Diameter or width, for l/d of a friction pile.", "m", "d", False),
        ),
        outputs=(
            Output("shortening", "Elastic shortening of the pile.", "mm", "s_e"),
            Output("shortening_factor", "Factor for the load that friction takes out.", "1", "ξ_e"),
            Output("full_shortening", "Shortening with the full load over the whole length.", "mm", "s_0"),
            Output("stress", "Stress at the pile head.", "MPa", "σ"),
            Output("axial_stiffness", "Load over shortening.", "kN/m", "k"),
            Output("slenderness", "Length over diameter.", "1", "l/d"),
        ),
        formulas=(
            "s_e = ξ_e·s_0, s_0 = Q·l/(E_c·A_ps)",
            "end-bearing pile, and gec12: ξ_e = 1",
            "friction pile: l/d ≤ 30: ξ_e = 2/3; l/d ≥ 50: ξ_e = 1/2; linear between",
            "σ = Q/A_ps, k = Q/s_e",
        ),
        assumptions=(
            "The section and the modulus stay the same over the length.",
            "The factor 2/3 stands for friction that grows with depth, 1/2 for a load that is used up evenly along the pile.",
        ),
        limitations=(
            SCOPE,
            "Only the pile itself. The settlement of the soil below the tip comes on top (C-6701, C-6706).",
            "Creep of the concrete makes the shortening larger over the years.",
            "GEC 12 says that the full formula gives too much for piles with large friction.",
        ),
        sources=(
            jgj94("5.5.14, equation 5.5.14-3", "Shortening with the factor for friction piles."),
            gec12("7.3.5.1, equation 7-48", "Shortening with the full load."),
        ),
        related=(
            "mechanical/C-6701",
            "mechanical/C-6706",
            "mechanical/C-6612",
        ),
        formula=_formula,
    )
)
