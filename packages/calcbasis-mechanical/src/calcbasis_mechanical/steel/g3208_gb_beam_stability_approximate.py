"""mechanical/G-3208 — approximate overall stability factor φ_b of I-section members, GB 50017 clause C.0.5."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3208"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="Appendix C, C.0.5",
    note="Approximate overall stability factor of uniformly bent I-section members with λ_y ≤ 120·ε_k: doubly "
    "symmetric, φ_b = 1.07 − λ_y²/(44000·ε_k²); singly symmetric, φ_b = 1.07 − W_1x/((2·α_b + 0.1)·A·h)·"
    "λ_y²/(14000·ε_k²); not above 1.0; the clause asks for no further correction of values above 0.6. Method cited; text "
    "not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-18.",
)


def _formula(v, ctx):
    eps2 = 235.0 / v["yield_strength"]
    lam = v["slenderness_y"]
    if lam > 120.0 * math.sqrt(eps2):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: λ_y = {lam:g} is above 120·ε_k = "
            f"{120.0 * math.sqrt(eps2):.1f}, the limit of the approximate formulae. No result is returned.",
            hint="Use the general formula of appendix C (G-3205).",
        )
    if v["section"] == "doubly_symmetric":
        value = 1.07 - lam**2 / (44000.0 * eps2)
    else:
        missing = [k for k in ("section_modulus_1x", "area", "depth", "alpha_b") if v[k] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs {', '.join(missing)} for a singly symmetric section. No result is returned.",
                hint="Give W_1x, A, h and α_b = I_1/(I_1 + I_2).",
            )
        shape = v["section_modulus_1x"] / ((2.0 * v["alpha_b"] + 0.1) * v["area"] * v["depth"])
        value = 1.07 - shape * lam**2 / (14000.0 * eps2)
    return {"stability_factor": min(value, 1.0), "epsilon_k": math.sqrt(eps2)}


register(
    Calculation(
        id=CALC_ID,
        name="Approximate beam stability factor φ_b (GB 50017 C.0.5)",
        version="1.0.0",
        summary=(
            "Approximate overall stability factor φ_b of a uniformly bent I-section member by GB 50017 appendix C, "
            "clause C.0.5, for λ_y up to 120·ε_k. Doubly symmetric sections: φ_b = 1.07 − λ_y²/(44000·ε_k²). Singly "
            "symmetric sections: φ_b = 1.07 − W_1x/((2·α_b + 0.1)·A·h)·λ_y²/(14000·ε_k²). The value is capped at "
            "1.0 and needs no further correction. It is mainly used in the out-of-plane check of beam-columns "
            "(G-4203)."
        ),
        keywords=(
            "GB 50017",
            "overall stability factor",
            "phi b",
            "approximate formula",
            "beam-column",
            "lateral-torsional buckling",
            "国标",
            "整体稳定系数",
            "近似公式",
            "压弯构件",
            "梁整体稳定",
        ),
        inputs=(
            Param(
                "section",
                "doubly_symmetric: I or H section with equal flanges. singly_symmetric: I section with unequal "
                "flanges.",
                kind="choice",
                choices=("doubly_symmetric", "singly_symmetric"),
            ),
            Param(
                "slenderness_y",
                "Slenderness λ_y = l_1/i_y of the member about its weak axis between lateral supports.",
                symbol="λ_y",
                **_POS,
            ),
            Param(
                "yield_strength",
                "Nominal yield strength of the grade, for example 235 MPa for Q235 and 355 MPa for Q355, used for "
                "ε_k = √(235/f_y).",
                unit="MPa",
                symbol="f_y",
                soft_min=235.0,
                soft_max=460.0,
                range_reason="Grades Q235 to Q460 of GB 50017.",
                **_POS,
            ),
            Param(
                "section_modulus_1x",
                "Gross section modulus about the x axis for the compression flange. Needed for singly_symmetric.",
                unit="mm**3",
                symbol="W_1x",
                required=False,
                **_POS,
            ),
            Param("area", "Gross area. Needed for singly_symmetric.", unit="mm**2", symbol="A", required=False, **_POS),
            Param(
                "depth", "Overall depth. Needed for singly_symmetric.", unit="mm", symbol="h", required=False, **_POS
            ),
            Param(
                "alpha_b",
                "α_b = I_1/(I_1 + I_2), with I_1 and I_2 the second moments of area of the compression and tension "
                "flanges about the y axis. Needed for singly_symmetric.",
                symbol="α_b",
                required=False,
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("stability_factor", "Approximate overall stability factor, at most 1.0.", "1", "φ_b"),
            Output("epsilon_k", "Steel grade correction factor √(235/f_y).", "1", "ε_k", intermediate=True),
        ),
        formulas=(
            "ε_k = √(235/f_y);   applies for λ_y ≤ 120·ε_k",
            "doubly symmetric: φ_b = 1.07 − λ_y²/(44000·ε_k²) ≤ 1.0",
            "singly symmetric: φ_b = 1.07 − W_1x/((2·α_b + 0.1)·A·h)·λ_y²/(14000·ε_k²) ≤ 1.0",
        ),
        assumptions=("Uniform bending about the strong axis; I-shaped section.",),
        limitations=(
            "T sections and double angles have their own approximate formulae in the same clause; not covered.",
            "For beams under general loading use the full formula (G-3205).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-3205", "mechanical/G-4203", "mechanical/G-3204"),
        formula=_formula,
    )
)
