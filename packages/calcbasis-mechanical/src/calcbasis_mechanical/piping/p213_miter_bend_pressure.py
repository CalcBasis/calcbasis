"""mechanical/P-213 — ASME B31.3 maximum allowable internal pressure of miter bends."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import ALLOWABLE, ALLOWANCES, OUTSIDE_DIAMETER, QUALITY, WELD_REDUCTION

CALC_ID = "mechanical/P-213"

TYPES = ("single", "multiple")

B313_MITER = Source(
    title="ASME B31.3, Process Piping, para. 304.2.3, miter bends",
    license_status="method_cited",
    note="Equations (4a), (4b) and (4c) for the maximum allowable internal pressure, and the minimum effective "
    "radius R_1 = A/tan θ + D/2 with A = 25 mm for (T − c) up to 13 mm, 2·(T − c) between 13 mm and 22 mm, and "
    "2·(T − c)/3 + 30 mm above 22 mm. Restated from general knowledge of the code, not read against the "
    "current edition; check the equations and the A values against your edition before relying on the result.",
)


def empirical_a(t_c: float) -> float:
    """Empirical length A in mm for the minimum effective radius, from the corroded wall in mm."""
    if t_c <= 13.0:
        return 25.0
    if t_c < 22.0:
        return 2.0 * t_c
    return 2.0 * t_c / 3.0 + 30.0


def _formula(v, ctx):
    od, wall, c = v["outside_diameter"], v["wall_thickness"], v["allowances"]
    t_c = wall - c
    if t_c <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The allowances use up the whole wall thickness.",
            hint="Check wall_thickness and allowances.",
        )
    if wall >= od / 2.0:
        raise CalcError("invalid_value", "The wall thickness must be less than half the outside diameter.")
    kind, theta_deg = v["miter_type"], v["miter_angle"]
    if kind == "multiple" and theta_deg > 22.5:
        raise CalcError(
            "out_of_scope",
            "Closely spaced (multiple) miter bends are covered only up to a cut angle θ of 22.5°.",
            hint="Treat widely spaced cuts above 22.5° as single miters, or use a forged elbow.",
        )
    radius = v["effective_radius"]
    if kind == "multiple" and radius is None:
        raise CalcError(
            "missing_input",
            "effective_radius is needed for a multiple miter bend.",
            hint="R_1 is the bend radius measured to the pipe centreline.",
        )
    tan_t = math.tan(math.radians(theta_deg))
    r2 = (od - wall) / 2.0
    base = v["allowable_stress"] * v["quality_factor"] * v["weld_strength_reduction"] * t_c / r2
    root = math.sqrt(r2 * t_c)
    out = {"mean_radius": r2, "minimum_effective_radius": empirical_a(t_c) / tan_t + od / 2.0}
    if theta_deg > 22.5:
        p = base * t_c / (t_c + 1.25 * tan_t * root)
        out["pressure_wide_angle"] = p
    else:
        p = base * t_c / (t_c + 0.643 * tan_t * root)
        out["pressure_junction"] = p
        if kind == "multiple":
            if radius <= r2:
                raise CalcError(
                    "out_of_scope",
                    "The effective radius must be larger than the mean radius of the pipe.",
                    hint="R_1 is measured to the pipe centreline.",
                )
            p_b = base * (radius - r2) / (radius - 0.5 * r2)
            out["pressure_torus"] = p_b
            p = min(p, p_b)
    if kind == "multiple" and radius < out["minimum_effective_radius"]:
        ctx.warn(
            "effective_radius_below_minimum",
            f"The effective radius is below the minimum R_1 = A/tan θ + D/2 = {out['minimum_effective_radius']:.0f} mm.",
        )
    if theta_deg <= 3.0:
        ctx.warn(
            "angle_needs_no_miter_check",
            "A cut angle of 3° or less does not need to be treated as a miter bend.",
        )
    out["maximum_allowable_pressure"] = p
    design = v["design_pressure"]
    if design is not None:
        out["utilization"] = design / p
        if design > p:
            ctx.warn("design_pressure_exceeds_allowable", "The design pressure is above the allowable pressure.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.3 allowable pressure of miter bends",
        version="1.0.0",
        summary=(
            "Maximum allowable internal pressure of a single or multiple (closely spaced) miter bend by ASME "
            "B31.3 para. 304.2.3, equations (4a), (4b) and (4c), from the pipe size, corroded wall, cut angle θ "
            "and effective bend radius R_1, with the minimum R_1 the code asks for."
        ),
        keywords=(
            "miter bend",
            "mitre bend pressure",
            "B31.3 304.2.3",
            "lobster back bend",
            "segmented elbow",
            "斜接弯头",
            "虾米腰弯头",
            "斜接弯头许用压力",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            Param(
                "wall_thickness",
                "Wall thickness T of the miter pipe: the measured thickness, or the minimum the purchase "
                "specification allows (nominal less mill tolerance).",
                unit="mm",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ALLOWANCES,
            ALLOWABLE,
            QUALITY,
            WELD_REDUCTION,
            Param(
                "miter_type",
                "single: one cut, or cuts spaced so far apart that they act alone. multiple: closely spaced "
                "cuts forming a bend. No default.",
                kind="choice",
                choices=TYPES,
            ),
            Param(
                "miter_angle",
                "Angle of the miter cut θ, which is half the change of direction at one joint.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=45.0,
            ),
            Param(
                "effective_radius",
                "Effective radius R_1 of the miter bend, to the pipe centreline. Needed for a multiple miter.",
                unit="mm",
                symbol="R_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_pressure",
                "Internal design gauge pressure. Optional: when given, the ratio to the allowable is returned.",
                unit="MPa",
                symbol="P",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("maximum_allowable_pressure", "Maximum allowable internal pressure of the bend.", "MPa", "P_m"),
            Output("utilization", "Design pressure divided by the allowable pressure.", "", "P/P_m"),
            Output("minimum_effective_radius", "Smallest effective radius the code accepts.", "mm", "R_1min"),
            Output("pressure_junction", "Equation (4a), θ up to 22.5°.", "MPa", "P_4a", intermediate=True),
            Output("pressure_torus", "Equation (4b), multiple miters.", "MPa", "P_4b", intermediate=True),
            Output("pressure_wide_angle", "Equation (4c), single miter above 22.5°.", "MPa", "P_4c", intermediate=True),
            Output("mean_radius", "Mean radius of the pipe.", "mm", "r_2", intermediate=True),
        ),
        formulas=(
            "r_2 = (D − T)/2",
            "P_4a = S·E·W·(T − c)/r_2 · (T − c)/((T − c) + 0.643·tan θ·√(r_2·(T − c)))",
            "P_4b = S·E·W·(T − c)/r_2 · (R_1 − r_2)/(R_1 − 0.5·r_2)",
            "P_4c = S·E·W·(T − c)/r_2 · (T − c)/((T − c) + 1.25·tan θ·√(r_2·(T − c)))",
            "R_1min = A/tan θ + D/2",
        ),
        assumptions=(
            "Multiple miter with θ up to 22.5°: the lesser of (4a) and (4b). Single miter with θ up to 22.5°: "
            "(4a). Single miter with θ above 22.5°: (4c).",
            "r_2 is taken on the wall thickness given, without deducting the allowances.",
            "The miter pipe is straight, round pipe welded with full penetration at each cut.",
        ),
        limitations=(
            "Internal pressure only. Bending and thermal loads on a miter need the flexibility and stress "
            "intensification factors of mechanical/P-607.",
            "The code also asks for the full wall T to extend a distance M from the inside crotch of the end "
            "miters; that length is not checked here.",
            "Severe cyclic service, Category M and high pressure piping put extra limits on miters that are "
            "not covered.",
            "External pressure is not covered.",
        ),
        sources=(B313_MITER,),
        related=("mechanical/P-201", "mechanical/P-211", "mechanical/P-607", "mechanical/P-126"),
        formula=_formula,
    )
)
