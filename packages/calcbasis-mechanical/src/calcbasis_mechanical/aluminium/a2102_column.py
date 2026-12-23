"""mechanical/A-2102 — aluminium column with two axes of symmetry (GB 50429-2007)."""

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
    choice,
    gb50429,
    load,
    need,
    passes,
    perry,
    positive,
    weld_factor,
)

CALC_ID = "mechanical/A-2102"


def _formula(v, ctx):
    check_strength(v, CALC_ID)
    area, hardening, proof = v["area"], v["hardening"], v["proof_strength"]
    effective = v["effective_area"] or area
    if effective > area:
        raise bad("effective_area is above the gross area.", "Check the areas.")
    reduction = effective / area
    softening, share = 1.0, 0.0
    if v["welding"] != "none":
        softening = need(v, "haz_factor", "A welded column", "Take it from A-1201.")
        if v["welding"] == "longitudinal" and hardening == "weak":
            share = need(v, "haz_area", "A lengthwise weld") / area
            if share > 1.0:
                raise bad("haz_area is above the gross area.", "Check haz_area.")
    out, factors = {}, {}
    for axis in ("x", "y"):
        slenderness = v[f"effective_length_{axis}"] * 1.0e3 / v[f"radius_{axis}"]
        relative = slenderness / pi * sqrt(proof / YOUNG)
        weld = weld_factor(relative * sqrt(reduction), v["welding"], hardening, softening, share)
        plain = perry(relative, *COLUMN[hardening])
        factors[axis] = reduction * weld * plain
        out |= {
            f"slenderness_{axis}": slenderness,
            f"column_factor_{axis}": plain,
            f"weld_factor_{axis}": weld,
            f"total_factor_{axis}": factors[axis],
        }
        if slenderness * sqrt(proof / 240.0) > 150.0 * (1.0 + EPS):
            ctx.warn(
                f"beyond_table_{axis}", f"The slenderness about {axis} is beyond the end of the tables of the code."
            )
    least = min(factors.values())
    resistance = least * area * v["design_strength"] / 1.0e3
    use = v["axial_force"] / resistance
    passes(ctx, use, "The column")
    return {"utilization": use, "resistance": resistance, "local_factor": reduction, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium column in axial compression (GB 50429)",
        version="1.0.0",
        summary=(
            "Buckling resistance of an aluminium column with two axes of symmetry in axial compression by "
            "GB 50429-2007, with local buckling and with welds along or across the member."
        ),
        keywords=(
            "aluminium column design",
            "aluminum compression member buckling load",
            "welded aluminium column HAZ",
            "6061-T6 post capacity",
            "铝合金柱 轴心受压",
            "铝合金立柱 承载力",
            "铝合金焊接构件 稳定 η_haz",
        ),
        inputs=(
            load("axial_force", "Design compression.", "kN", "N"),
            HARDENING,
            PROOF,
            STRENGTH,
            positive("area", "Gross area.", "mm**2", "A"),
            positive("radius_x", "Radius of gyration about the strong axis.", "mm", "i_x"),
            positive("radius_y", "Radius of gyration about the weak axis.", "mm", "i_y"),
            positive("effective_length_x", "Buckling length about the strong axis.", "m", "l_0x"),
            positive("effective_length_y", "Buckling length about the weak axis.", "m", "l_0y"),
            choice("welding", "Welds: none, along the member, or across it.", "none", "longitudinal", "transverse"),
            positive(
                "effective_area",
                "Effective area for local buckling alone (A-1601); the gross area if left out.",
                "mm**2",
                "A_e",
                required=False,
            ),
            positive(
                "haz_factor",
                "Strength factor of the heat-affected zone (A-1201).",
                "1",
                "ρ_haz",
                hard_max=1.0,
                required=False,
            ),
            positive("haz_area", "Area of the heat-affected zones in the section.", "mm**2", "A_haz", required=False),
        ),
        outputs=(
            Output("utilization", "Force over resistance.", "1", "U"),
            Output("resistance", "Buckling resistance.", "kN", "N_R"),
            Output("total_factor_x", "Factor about the strong axis, all reductions.", "1", "φ_tx"),
            Output("total_factor_y", "Factor about the weak axis, all reductions.", "1", "φ_ty"),
            Output("slenderness_x", "Slenderness about the strong axis.", "1", "λ_x", intermediate=True),
            Output("slenderness_y", "Slenderness about the weak axis.", "1", "λ_y", intermediate=True),
            Output("column_factor_x", "Column factor about the strong axis.", "1", "φ_x", intermediate=True),
            Output("column_factor_y", "Column factor about the weak axis.", "1", "φ_y", intermediate=True),
            Output("weld_factor_x", "Weld factor about the strong axis.", "1", "η_hx", intermediate=True),
            Output("weld_factor_y", "Weld factor about the weak axis.", "1", "η_hy", intermediate=True),
            Output("local_factor", "Factor for local buckling.", "1", "η_e", intermediate=True),
        ),
        formulas=(
            "λ = l_0/i, λ_r = (λ/π)·√(f_02/E), φ from A-2101",
            "φ_t = η_e·η_h·φ, η_e = A_e/A, N_R = min(φ_tx, φ_ty)·A·f, U = N/N_R",
            "no weld: η_h = 1; weld across: η_h = ρ_haz",
            "weld along, with λ_e = λ_r·√(η_e) and a = 1 − (A_haz/A)·(1 − ρ_haz):",
            "weak: η_h = 1 − (1 − a)·10^(−λ_e) − (0.05 + 0.1·a)·λ_e^(1.3·(1 − λ_e))",
            "strong, λ_e > 0.2: η_h = 1 + 0.04·(4·λ_e)^(0.5 − λ_e) − 0.22·λ_e^(1.4·(1 − λ_e))",
        ),
        assumptions=(
            "E = 70000 MPa.",
            "The weld factor uses the slenderness with η_e, the column factor the one without, as the tables of "
            "appendix B are entered. η_h is not taken above 1.",
        ),
        limitations=(
            GB_NOTE,
            "A member welded at its ends counts as pinned there, except in tempers O, F and T4.",
            "Cross-shaped sections can also fail by twisting; this is not covered.",
            "The section at holes and transverse welds needs the strength check A-2105 as well.",
        ),
        sources=(
            gb50429("7.2.1, 7.2.2, table 7.2.2 and appendix B, with commentary", "Buckling check and weld factors."),
        ),
        related=("mechanical/A-2101", "mechanical/A-2103", "mechanical/G-7407"),
        formula=_formula,
    )
)
