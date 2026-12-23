"""mechanical/A-2103 — aluminium column with one axis of symmetry (GB 50429-2007)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import (
    COLUMN,
    EPS,
    GB_NOTE,
    HARDENING,
    PROOF,
    STRENGTH,
    YOUNG,
    bad,
    check_strength,
    gb50429,
    load,
    passes,
    perry,
    positive,
)

CALC_ID = "mechanical/A-2103"
SHAPE = {"weak": 2.4, "strong": 3.2}


def _formula(v, ctx):
    check_strength(v, CALC_ID)
    area, hardening, proof = v["area"], v["hardening"], v["proof_strength"]
    effective = v["effective_area"] or area
    if effective > area:
        raise bad("effective_area is above the gross area.", "Check the areas.")
    reduction = effective / area
    r_x, r_y, shift = v["radius_x"], v["radius_y"], v["shear_centre_distance"]
    slender_x = v["effective_length_x"] * 1.0e3 / r_x
    slender_y = v["effective_length_y"] * 1.0e3 / r_y
    polar = r_x**2 + r_y**2 + shift**2
    twist = v["torsion_length"] * 1.0e3
    slender_t = sqrt(polar * area / (v["torsion_constant"] / 25.7 + v["warping_constant"] / twist**2))
    total = slender_y**2 + slender_t**2
    under = total**2 - 4.0 * slender_y**2 * slender_t**2 * (1.0 - shift**2 / polar)
    slender_yt = sqrt((total + sqrt(max(0.0, under))) / 2.0)
    far, near = v["far_edge"], v["near_edge"]
    if near > far:
        raise bad("near_edge is above far_edge.", "Enter the larger distance as far_edge.")
    psi = (far - near) / (far + near)
    out, factors = {}, {}
    for axis, slenderness in (("x", slender_x), ("yt", slender_yt)):
        plain = slenderness / pi * sqrt(proof / YOUNG)
        relative = plain * sqrt(reduction)
        shape = 1.0 - SHAPE[hardening] * psi**2 * relative**2 / ((1.0 + relative**2) * (1.0 + relative) ** 2)
        factors[axis] = reduction * shape * perry(plain, *COLUMN[hardening])
        out |= {f"shape_factor_{axis}": shape, f"total_factor_{axis}": factors[axis]}
        if slenderness * sqrt(proof / 240.0) > 150.0 * (1.0 + EPS):
            ctx.warn(f"beyond_table_{axis}", "The slenderness is beyond the end of the tables of the code.")
    resistance = min(factors.values()) * area * v["design_strength"] / 1.0e3
    use = v["axial_force"] / resistance
    passes(ctx, use, "The column")
    return {
        "utilization": use,
        "resistance": resistance,
        **out,
        "slenderness_x": slender_x,
        "slenderness_y": slender_y,
        "slenderness_torsion": slender_t,
        "slenderness_yt": slender_yt,
        "polar_radius": sqrt(polar),
        "shape_ratio": psi,
        "local_factor": reduction,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium channel, tee or angle column (GB 50429)",
        version="1.0.0",
        summary=(
            "Buckling resistance of an unwelded aluminium column with one axis of symmetry by GB 50429-2007: "
            "flexural buckling, flexural-torsional buckling and the factor for the unsymmetric shape."
        ),
        keywords=(
            "aluminium channel column flexural torsional buckling",
            "aluminum angle strut",
            "tee section aluminium compression",
            "铝合金 单轴对称截面 受压稳定",
            "铝合金 弯扭屈曲 换算长细比",
            "槽铝 角铝 受压",
        ),
        inputs=(
            load("axial_force", "Design compression.", "kN", "N"),
            HARDENING,
            PROOF,
            STRENGTH,
            positive("area", "Gross area.", "mm**2", "A"),
            positive("radius_x", "Radius of gyration about the axis that is not one of symmetry.", "mm", "i_x"),
            positive("radius_y", "Radius of gyration about the axis of symmetry.", "mm", "i_y"),
            load("shear_centre_distance", "Distance from the centroid to the shear centre.", "mm", "y_0"),
            positive("torsion_constant", "Torsion constant.", "mm**4", "I_t"),
            load("warping_constant", "Warping constant; about 0 for tees and angles.", "mm**6", "I_ω"),
            positive(
                "far_edge", "Distance from the centroid to the farther edge, along the axis of symmetry.", "mm", "y_max"
            ),
            positive("near_edge", "Distance from the centroid to the nearer edge.", "mm", "y_min"),
            positive("effective_length_x", "Buckling length for bending about x.", "m", "l_0x"),
            positive("effective_length_y", "Buckling length for bending about y.", "m", "l_0y"),
            positive(
                "torsion_length",
                "Buckling length for twisting: the length held at both ends, twice the length with one end free.",
                "m",
                "l_ω",
            ),
            positive(
                "effective_area",
                "Effective area for local buckling (A-1601); the gross area if left out.",
                "mm**2",
                "A_e",
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Force over resistance.", "1", "U"),
            Output("resistance", "Buckling resistance.", "kN", "N_R"),
            Output("total_factor_x", "Factor for buckling about x, all reductions.", "1", "φ_tx"),
            Output("total_factor_yt", "Factor for flexural-torsional buckling, all reductions.", "1", "φ_tyω"),
            Output("slenderness_x", "Slenderness about x.", "1", "λ_x", intermediate=True),
            Output("slenderness_y", "Slenderness about y.", "1", "λ_y", intermediate=True),
            Output("slenderness_torsion", "Slenderness for twisting.", "1", "λ_ω", intermediate=True),
            Output("slenderness_yt", "Slenderness for bending about y with twisting.", "1", "λ_yω", intermediate=True),
            Output("shape_factor_x", "Factor for the unsymmetric shape, x.", "1", "η_ax", intermediate=True),
            Output(
                "shape_factor_yt", "Factor for the unsymmetric shape, y with twist.", "1", "η_ay", intermediate=True
            ),
            Output("polar_radius", "Polar radius of gyration about the shear centre.", "mm", "i_0", intermediate=True),
            Output("shape_ratio", "Lack of symmetry of the section.", "1", "ψ", intermediate=True),
            Output("local_factor", "Factor for local buckling.", "1", "η_e", intermediate=True),
        ),
        formulas=(
            "λ_x = l_0x/i_x, λ_y = l_0y/i_y, i_0² = i_x² + i_y² + y_0²",
            "λ_ω = √(i_0²·A/(I_t/25.7 + I_ω/l_ω²)), R = λ_y² + λ_ω²",
            "λ_yω = √((R + √(R² − 4·λ_y²·λ_ω²·(1 − y_0²/i_0²)))/2)",
            "ψ = (y_max − y_min)/(y_max + y_min), λ_e = (λ/π)·√(η_e·f_02/E)",
            "η_a = 1 − c·ψ²·λ_e²/((1 + λ_e²)·(1 + λ_e)²), c = 2.4 weak, 3.2 strong hardening",
            "φ_t = η_e·η_a·φ, η_e = A_e/A, φ from A-2101; N_R = min(φ_tx, φ_tyω)·A·f",
        ),
        assumptions=(
            "E = 70000 MPa. The number 25.7 stands in the code; π²·E/G with G = 27000 MPa gives 25.6.",
            "The shape factor counts for both directions of buckling.",
        ),
        limitations=(
            GB_NOTE,
            "Only members without welds: the code gives no rule for welded columns with one axis of symmetry.",
            "Sections without any axis of symmetry, such as unequal angles, are not covered.",
        ),
        sources=(gb50429("7.2.1, 7.2.3, table 7.2.2 and appendix B", "Shape factor and equivalent slenderness."),),
        related=("mechanical/A-2101", "mechanical/A-2102"),
        formula=_formula,
    )
)
