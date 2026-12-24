"""mechanical/R-1008 — Design stress curves of concrete (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    block,
    check_range,
    en1992,
    en_strains,
)

CALC_ID = "mechanical/R-1008"


def _formula(v, ctx):
    f = v["concrete_strength"]
    check_range("en1992", f, None, CALC_ID)
    design = v["long_term_factor"] * f / v["concrete_factor"]
    strains = en_strains(f)
    strain = strains.ultimate if v["strain"] is None else v["strain"] / 1e3
    if strain > strains.ultimate * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the strain is above {1e3 * strains.ultimate:.4g} mm/m, where the concrete crushes.",
            hint="Give the strain in mm/m. Leave it out for the largest strain.",
        )
    n, bend = strains.exponent, strains.parabola
    parabola = design * (1.0 - max(1.0 - strain / bend, 0.0) ** n)
    line = design * min(strain / strains.bilinear, 1.0)
    # full zone at the largest strain: area under the curve over f_cd·x, and centre from the edge over x
    top = strains.ultimate
    area = 1.0 - bend / (top * (n + 1.0))
    static = 0.5 - bend**2 / (top**2 * (n + 1.0) * (n + 2.0))
    corner = strains.bilinear / top
    area_line = 1.0 - corner / 2.0
    static_line = 0.5 - corner**2 / 6.0
    rules = block("en1992", f, 500.0)
    eta = 1.0 - max(f - 50.0, 0.0) / 200.0
    return {
        "design_strength": design,
        "parabola_stress": parabola,
        "line_stress": line,
        "block_stress": eta * design,
        "block_depth": rules.depth,
        "strength_share": eta,
        "parabola_force": area,
        "parabola_centre": 1.0 - static / area,
        "line_force": area_line,
        "line_centre": 1.0 - static_line / area_line,
        "block_force": eta * rules.depth,
        "block_centre": rules.depth / 2.0,
        "largest_strain": 1e3 * top,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design stress curves of concrete (EN 1992-1-1)",
        version="1.0.0",
        summary="Stress of concrete at a strain by the parabola-rectangle and the bilinear curve, and the force and lever of all three design shapes, to EN 1992-1-1, 3.1.7.",
        keywords=(
            "parabola-rectangle",
            "stress-strain curve",
            "bilinear diagram",
            "rectangular stress block",
            "stress block factors",
            "EN 1992",
            "Eurocode 2",
            "抛物线矩形应力图",
            "混凝土应力应变",
            "矩形应力图系数",
        ),
        inputs=(
            CYLINDER,
            positive(
                "strain",
                "Strain of the concrete, positive in compression. Without it, the largest strain counts.",
                "mm/m",
                "ε_c",
                False,
            ),
            ALPHA_CC,
            SAFETY,
        ),
        outputs=(
            Output("design_strength", "Design strength of the concrete.", "MPa", "f_cd"),
            Output("parabola_stress", "Stress at this strain by the parabola-rectangle.", "MPa", "σ_p"),
            Output("line_stress", "Stress at this strain by the bilinear curve.", "MPa", "σ_l"),
            Output("block_stress", "Stress of the rectangular block.", "MPa", "σ_b"),
            Output("block_depth", "Depth of the block over the depth of the neutral axis.", "1", "λ"),
            Output("strength_share", "Strength factor of the block.", "1", "η"),
            Output("parabola_force", "Force of the parabola-rectangle over b·x·f_cd.", "1", "k_p"),
            Output("parabola_centre", "Distance of this force from the pressed edge over x.", "1", "c_p"),
            Output("line_force", "Force of the bilinear shape over b·x·f_cd.", "1", "k_l"),
            Output("line_centre", "Distance of this force from the edge over x.", "1", "c_l"),
            Output("block_force", "Force of the block over b·x·f_cd.", "1", "k_b"),
            Output("block_centre", "Distance of this force from the edge over x.", "1", "c_b"),
            Output("largest_strain", "Strain at which the concrete crushes.", "mm/m", "ε_cu2"),
        ),
        formulas=(
            "f_cd = α_cc·f_ck/γ_c",
            "σ_p = f_cd·[1 − (1 − ε_c/ε_c2)^n] for ε_c ≤ ε_c2; σ_p = f_cd above",
            "σ_l = f_cd·min(ε_c/ε_c3, 1)",
            "σ_b = η·f_cd",
            "λ = 0.8, η = 1.0 for f_ck ≤ 50 MPa; λ = 0.8 − (f_ck − 50)/400, η = 1.0 − (f_ck − 50)/200 above",
            "k_p = 1 − ε_c2/[ε_cu2·(n + 1)]",
            "c_p = 1 − [0.5 − (ε_c2/ε_cu2)²/((n + 1)·(n + 2))]/k_p",
            "k_l = 1 − r/2, c_l = 1 − (0.5 − r²/6)/k_l, r = ε_c3/ε_cu2",
            "k_b = η·λ, c_b = λ/2",
        ),
        assumptions=(
            "The force and its centre are for a zone of constant width with the largest strain at its edge.",
            "Strains are in mm/m and count as positive in compression.",
        ),
        limitations=(
            SCOPE_EN,
            "If the pressed zone gets narrower towards its edge, as in a circle, the code lowers η·f_cd of the block by 10 %. This is not in the results.",
            "These curves are for the strength of sections. The real curve for deformations is another one, see 3.1.5.",
        ),
        sources=(
            en1992("3.1.7", "Parabola-rectangle, bilinear and rectangular stress shapes."),
            en1992("3.1.2", "Strains of Table 3.1."),
        ),
        related=(
            "mechanical/R-1007",
            "mechanical/R-2501",
            "mechanical/R-4506",
        ),
        formula=_formula,
    )
)
