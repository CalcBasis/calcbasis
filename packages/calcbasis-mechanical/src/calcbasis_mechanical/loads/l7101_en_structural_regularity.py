"""mechanical/L-7101 — regularity in plan and elevation, EN 1998-1 4.2.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_seismic import en1998_1

CALC_ID = "mechanical/L-7101"

SETBACKS = {"none": 0.0, "gradual_symmetric": 0.20, "single_in_lower_15_percent": 0.50, "unsymmetric": 0.10}


def _formula(v, ctx):
    slenderness = max(v["plan_length"], v["plan_width"]) / min(v["plan_length"], v["plan_width"])
    plan = [slenderness / 4.0, v["recess_area_ratio"] / 0.05]
    out = {"plan_slenderness": slenderness}
    for axis in ("x", "y"):
        e, r = v[f"eccentricity_{axis}"], v[f"torsional_radius_{axis}"]
        if (e is None) != (r is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: eccentricity_{axis} and torsional_radius_{axis} belong together.",
                hint="Give both or neither.",
            )
        if e is not None:
            plan += [e / (0.30 * r), v["mass_radius"] / r] if v["mass_radius"] is not None else [e / (0.30 * r)]
    if v["eccentricity_x"] is None or v["eccentricity_y"] is None or v["mass_radius"] is None:
        ctx.warn(
            "torsion_not_checked",
            "The torsional conditions (4.1a) and (4.1b) need the eccentricity and torsional radius of both "
            "directions and the radius of gyration of the floor mass; regularity in plan is not complete without them.",
        )
    in_plan = max(plan) <= 1.0 + 1e-9 and v["symmetric_and_rigid_floors"] == "yes"
    setback, elevation = v["setback_type"], [0.0]
    if setback != "none":
        if v["setback_ratio"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: setbacks need setback_ratio.", hint="Largest setback over plan dimension."
            )
        elevation.append(v["setback_ratio"] / SETBACKS[setback])
        if setback == "unsymmetric":
            if v["total_setback_ratio"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: unsymmetric setbacks need total_setback_ratio.",
                    hint="Sum of the setbacks of one face over the dimension at the ground floor.",
                )
            elevation.append(v["total_setback_ratio"] / 0.30)
    in_height = max(elevation) <= 1.0 + 1e-9 and v["continuous_and_uniform_storeys"] == "yes"
    out |= {
        "regular_in_plan": int(in_plan),
        "regular_in_elevation": int(in_height),
        "behaviour_factor_multiplier": 1.0 if in_height else 0.8,
        "largest_plan_ratio": max(plan),
        "largest_elevation_ratio": max(elevation),
    }
    ctx.warn(
        "analysis",
        f"Model: {'planar' if in_plan else 'spatial'}; "
        f"analysis: {'lateral force method if its period limits are met' if in_height else 'modal'}.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Regularity of a building in plan and elevation (EN 1998-1)",
        version="1.0.0",
        summary="Whether a building counts as regular in plan and in elevation under Eurocode 8, and what follows for the model, the analysis method and the behaviour factor, by EN 1998-1 4.2.3.",
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "regularity in plan",
            "regularity in elevation",
            "setback",
            "torsional radius",
            "structural eccentricity",
            "欧标规则性",
            "平面规则性",
            "竖向规则性",
            "立面收进",
            "扭转半径",
        ),
        inputs=(
            Param(
                "plan_length",
                "Plan dimension of the building.",
                unit="m",
                symbol="L_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plan_width",
                "Plan dimension at right angles to it.",
                unit="m",
                symbol="L_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "symmetric_and_rigid_floors",
                "Stiffness and mass are nearly symmetrical about two axes, the plan is compact and the floors are stiff in their plane (4.2.3.2(2) to (4)).",
                kind="choice",
                choices=("yes", "no"),
            ),
            Param(
                "continuous_and_uniform_storeys",
                "All walls, cores and frames run from the foundation to the top, and stiffness, mass and storey resistance change only gradually (4.2.3.3(2) to (4)).",
                kind="choice",
                choices=("yes", "no"),
            ),
            Param(
                "recess_area_ratio",
                "Largest area between the outline and its convex envelope at one recess, over the floor area.",
                symbol="A_r/A",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="Convex plan.",
            ),
            Param(
                "eccentricity_x",
                "Distance of the centre of stiffness from the centre of mass along x.",
                unit="m",
                symbol="e_ox",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "torsional_radius_x",
                "Root of torsional stiffness over lateral stiffness in y.",
                unit="m",
                symbol="r_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity_y",
                "Distance of the centre of stiffness from the centre of mass along y.",
                unit="m",
                symbol="e_oy",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "torsional_radius_y",
                "Root of torsional stiffness over lateral stiffness in x.",
                unit="m",
                symbol="r_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mass_radius",
                "Radius of gyration of the floor mass in plan.",
                unit="m",
                symbol="l_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "setback_type",
                "none; gradual_symmetric; single_in_lower_15_percent: one setback in the lowest 15 % of the height; unsymmetric.",
                kind="choice",
                choices=tuple(SETBACKS),
                default="none",
                default_reason="Constant plan.",
            ),
            Param(
                "setback_ratio",
                "Largest single setback over the plan dimension below it. Both sides together for symmetric setbacks.",
                symbol="ΔL/L",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "total_setback_ratio",
                "Unsymmetric: all setbacks of one face over the dimension at the ground floor.",
                symbol="ΣΔL/L",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("regular_in_plan", "1 = regular in plan, 0 = not.", "1", "plan"),
            Output("regular_in_elevation", "1 = regular in elevation, 0 = not.", "1", "elev"),
            Output("behaviour_factor_multiplier", "Factor on the reference behaviour factor.", "1", "k_q"),
            Output("plan_slenderness", "Slenderness of the plan.", "1", "λ"),
            Output("largest_plan_ratio", "Largest value over limit in plan.", "1", "u_plan"),
            Output("largest_elevation_ratio", "Largest value over limit in elevation.", "1", "u_elev"),
        ),
        formulas=(
            "λ = L_max/L_min ≤ 4, A_r/A ≤ 0.05",
            "e_ox ≤ 0.30 r_x, r_x ≥ l_s, and the same for y",
            "setback ≤ 0.20 (gradual), ≤ 0.50 (single, lowest 15 %), ≤ 0.10 each and 0.30 in total (unsymmetric)",
            "k_q = 1.0 regular in elevation, 0.8 not regular",
        ),
        assumptions=(
            "The criteria are necessary conditions; the designer confirms that nothing else spoils the regularity.",
        ),
        limitations=(
            "A symmetric single setback above the lowest 15 % of the height is checked as gradual_symmetric (Figure 4.1).",
            "Not regular in plan: a spatial model, apart from the cases of 4.3.3.1(8).",
            "The structure of the base zone below a single setback has an extra strength rule, 75 % of the shear without the enlargement.",
        ),
        sources=(
            en1998_1(
                "4.2.3.1 to 4.2.3.3, Table 4.1, expressions (4.1a) and (4.1b), Figure 4.1",
                "Limits 4, 5 %, 0.30, 20 %, 50 %, 10 %, 30 %; factor 0.8.",
            ),
        ),
        related=(
            "mechanical/L-7107",
            "mechanical/L-7104",
            "mechanical/L-7106",
        ),
        formula=_formula,
    )
)
