"""mechanical/V-8313 — tube wall needed before bending a U-tube (TEMA U-bend rule)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8313"

TEMA = Source(
    title="Standards of the Tubular Exchanger Manufacturers Association, section 5, U-bend requirements "
    "(RCB-2.31 in the editions that number it so)",
    license_status="method_cited",
    note="t_0 = t_1·(1 + d_o/(4·R)): t_0 the wall before bending, t_1 the minimum wall a straight tube needs by "
    "the pressure code, d_o the tube outside diameter and R the mean bend radius. The TEMA standard was not "
    "read. The formula and the definitions of its four symbols were read on a tube maker's public data page "
    "for U-bent exchanger tubes (Zhejiang Guanyu, tubingchina.com), and the same expression is quoted from "
    "vessel software output in an Eng-Tips thread. The same page states that thinning in the bend should not "
    "exceed a nominal 17 % of the original wall for materials that do not work-harden much, and flattening "
    "10 % of the outside diameter. On 2026-12-17 the formula was also checked against GB/T 151-2026 clause "
    "8.3.1.2, formula (8-11), which gives the minimum thickness before bending as the straight-tube thickness "
    "times (1 + d/(4R)); it agrees.",
)


def _formula(v, ctx):
    do, radius, t1 = v["tube_outside_diameter"], v["bend_mean_radius"], v["straight_required_thickness"]
    if radius <= do / 2.0:
        raise CalcError(
            "invalid_value",
            f"The bend mean radius ({radius:g} mm) is not more than half the tube outside diameter ({do:g} mm): "
            "the inside of the bend would have zero or negative radius. No result is returned.",
            hint="The mean radius is measured to the tube centreline; check that a diameter was not given.",
        )
    factor = 1.0 + do / (4.0 * radius)
    out = {
        "wall_before_bending": t1 * factor,
        "bend_factor": factor,
        "thinning_fraction": 1.0 - 1.0 / factor,
    }
    nominal = v["nominal_wall"]
    if nominal is not None:
        out["wall_after_bending"] = nominal / factor
        out["thickness_ratio"] = nominal / out["wall_before_bending"]
        if nominal < out["wall_before_bending"] * (1.0 - 1.0e-9):
            ctx.warn(
                "wall_too_thin_for_bend",
                f"The {nominal:g} mm wall is below the {out['wall_before_bending']:.3f} mm needed before bending "
                "at this radius: use a heavier gauge for the inner rows or a larger bend radius.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="U-bend tube wall thickness before bending (TEMA)",
        version="1.1.0",
        summary=(
            "Minimum tube wall before bending a U-tube so that the thinned outer side of the bend still has the "
            "wall a straight tube needs, by the TEMA rule t0 = t1·(1 + do/4R), with a check of a chosen gauge."
        ),
        keywords=(
            "U-bend thinning",
            "U-tube wall thickness",
            "TEMA RCB-2.31",
            "bend radius",
            "inner row U-tubes",
            "U形管弯管减薄",
            "U形管壁厚",
            "弯曲半径",
        ),
        inputs=(
            Param(
                "tube_outside_diameter",
                "Tube outside diameter.",
                unit="mm",
                symbol="d_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bend_mean_radius",
                "Mean radius of the bend, to the tube centreline.",
                unit="mm",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "straight_required_thickness",
                "Minimum wall a straight tube needs by the pressure code (V-8312).",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nominal_wall",
                "Minimum wall of the chosen tube before bending (optional).",
                unit="mm",
                symbol="t_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("wall_before_bending", "Minimum wall before bending.", "mm", "t_0"),
            Output("thickness_ratio", "Chosen wall over the minimum before bending.", "1", "t_n/t_0"),
            Output("wall_after_bending", "Chosen wall at the outside of the bend by the same rule.", "mm", "t_b"),
            Output("thinning_fraction", "Thinning at the outside of the bend implied by the rule.", "1", "τ"),
            Output("bend_factor", "Factor 1 + d_o/(4·R).", "1", "k_b", intermediate=True),
        ),
        formulas=("t_0 = t_1·(1 + d_o/(4·R))", "t_b = t_n/(1 + d_o/(4·R)), τ = 1 − 1/(1 + d_o/(4·R))"),
        assumptions=("The bend is a plain 180° bend made cold with a mandrel or a suitable die.",),
        limitations=(
            "The rule estimates thinning from geometry; actual thinning depends on the bending method and is "
            "confirmed by the tube maker.",
            "Flattening of the bend and heat treatment after bending are separate requirements.",
        ),
        sources=(TEMA,),
        related=("mechanical/V-8312", "mechanical/V-8314", "mechanical/V-8112"),
        formula=_formula,
    )
)
