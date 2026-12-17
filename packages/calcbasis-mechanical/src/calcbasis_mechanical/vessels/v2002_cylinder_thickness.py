"""mechanical/V-2002 — cylindrical shell under internal pressure, ASME VIII-1 UG-27(c) and Appendix 1-1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2002"

PRESSURE = Param(
    "design_pressure",
    "Internal design gauge pressure at the component, including static head where it applies.",
    unit="MPa",
    symbol="P",
    hard_min=0.0,
    hard_min_exclusive=True,
)
ALLOWABLE = Param(
    "allowable_stress",
    "Maximum allowable stress S of the material at the design temperature, from the code's stress tables. No default.",
    unit="MPa",
    symbol="S",
    hard_min=0.0,
    hard_min_exclusive=True,
)
JOINT_EFFICIENCY = Param(
    "joint_efficiency",
    "Joint efficiency E of the governing welded joint (1.0 seamless or fully radiographed, lower for spot or no "
    "radiography, by the code's joint efficiency table). No default.",
    symbol="E",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)
CORROSION = Param(
    "corrosion_allowance",
    "Corrosion allowance c on the inside surface. Give 0 if there is none; there is no default.",
    unit="mm",
    symbol="c",
    hard_min=0.0,
)
INSIDE_DIAMETER = Param(
    "inside_diameter",
    "Inside diameter in the new condition. Give this or outside_diameter, not both.",
    unit="mm",
    symbol="D",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
OUTSIDE_DIAMETER = Param(
    "outside_diameter",
    "Outside diameter. Give this or inside_diameter, not both.",
    unit="mm",
    symbol="D_o",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
NOMINAL_THICKNESS = Param(
    "nominal_thickness",
    "Thickness of the component as built, after forming and less any mill under-tolerance. Optional: when "
    "given, the pressure this thickness allows in the corroded condition is returned.",
    unit="mm",
    symbol="t_n",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
REQUIRED = Output(
    "required_thickness", "Minimum required thickness for pressure, before corrosion allowance.", "mm", "t"
)
WITH_ALLOWANCE = Output("thickness_with_allowance", "Required thickness plus corrosion allowance.", "mm", "t_m")
ALLOWED_PRESSURE = Output(
    "maximum_allowable_pressure",
    "Pressure the nominal thickness allows for this component in the corroded condition (only when "
    "nominal_thickness is given).",
    "MPa",
    "P_max",
)

UG27 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-27 (thickness of shells under "
    "internal pressure) and Mandatory Appendix 1-1 (formulas in terms of the outside radius)",
    license_status="method_cited",
    note="Circumferential stress (longitudinal joints): t = P·R/(S·E − 0.6·P), valid for t ≤ R/2 or "
    "P ≤ 0.385·S·E. Longitudinal stress (circumferential joints): t = P·R/(2·S·E + 0.4·P), valid for "
    "P ≤ 1.25·S·E. On 2026-12-16 the circumferential formula was checked against a university summary of "
    "the code rules (University of Washington ME 356, Table 9.3) and the two limits against an Engineers Edge "
    "page on thick cylindrical shells. The outside-radius forms follow from R = R_o − t by algebra. The code "
    "text itself was not read against the current edition.",
    url="https://faculty.washington.edu/vkumar/me356/pv_rules.pdf",
)


def which_diameter(v, calc_id: str) -> tuple[bool, float]:
    """(True, inside diameter) or (False, outside diameter); exactly one of the two must be given."""
    inside, outside = v["inside_diameter"], v["outside_diameter"]
    if (inside is None) == (outside is None):
        raise CalcError(
            "missing_input" if inside is None else "invalid_value",
            f"{calc_id}: give exactly one of inside_diameter and outside_diameter.",
            hint="Use the inside diameter for a vessel sized by its bore, the outside diameter for a shell made "
            "from pipe.",
        )
    return (True, inside) if inside is not None else (False, outside)


def available_thickness(v, calc_id: str) -> float | None:
    """Nominal thickness less corrosion allowance, or None when no nominal thickness was given."""
    if v["nominal_thickness"] is None:
        return None
    left = v["nominal_thickness"] - v["corrosion_allowance"]
    if left <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the corrosion allowance uses up the whole nominal thickness.",
            hint="Check the nominal thickness and the corrosion allowance.",
        )
    return left


def note_thickness(out: dict, ctx, v, required: float) -> None:
    """Common outputs and the comparison of the nominal thickness with the required one."""
    out["required_thickness"] = required
    out["thickness_with_allowance"] = required + v["corrosion_allowance"]
    if v["nominal_thickness"] is not None and v["nominal_thickness"] < out["thickness_with_allowance"] * (1 - 1e-12):
        ctx.warn(
            "thickness_insufficient",
            f"The nominal thickness of {v['nominal_thickness']:g} mm is below the required "
            f"{out['thickness_with_allowance']:.4g} mm including corrosion allowance.",
        )


def cylinder_circumferential(p: float, se: float, radius: float, inside: bool) -> float:
    return p * radius / (se - 0.6 * p) if inside else p * radius / (se + 0.4 * p)


def cylinder_longitudinal(p: float, se_c: float, radius: float, inside: bool) -> float:
    return p * radius / (2.0 * se_c + 0.4 * p) if inside else p * radius / (2.0 * se_c + 1.4 * p)


def _formula(v, ctx):
    p, c = v["design_pressure"], v["corrosion_allowance"]
    se = v["allowable_stress"] * v["joint_efficiency"]
    inside, d = which_diameter(v, CALC_ID)
    radius = d / 2.0 + c if inside else d / 2.0
    if p > 0.385 * se:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: P is above 0.385·S·E, where the wall is thicker than "
            "half the inside radius and the thin-shell formula no longer holds. No result is returned.",
            hint="Use mechanical/V-2004 (thick shells, Appendix 1-2), and check the units of P and S.",
        )
    out = {"design_radius": radius}
    t_c = cylinder_circumferential(p, se, radius, inside)
    out["circumferential_stress_thickness"] = t_c
    required = t_c
    e_c = v["circumferential_joint_efficiency"]
    if e_c is not None:
        se_c = v["allowable_stress"] * e_c
        if p > 1.25 * se_c:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: P is above 1.25·S·E of the circumferential joints, "
                "outside the range of the longitudinal-stress formula. No result is returned.",
                hint="Use mechanical/V-2004 (thick shells, Appendix 1-2).",
            )
        t_l = cylinder_longitudinal(p, se_c, radius, inside)
        out["longitudinal_stress_thickness"] = t_l
        if t_l > t_c:
            required = t_l
            ctx.warn(
                "longitudinal_stress_governs",
                "The circumferential joints govern: their efficiency is less than half that of the "
                "longitudinal joints.",
            )
    note_thickness(out, ctx, v, required)
    t = available_thickness(v, CALC_ID)
    if t is not None:
        if t > (radius / 2.0 if inside else radius / 3.0):
            ctx.warn(
                "thick_wall",
                "The available thickness is more than half the inside radius; the allowable pressure is not "
                "returned. Use mechanical/V-2004.",
            )
        else:
            p_max = se * t / (radius + 0.6 * t) if inside else se * t / (radius - 0.4 * t)
            if e_c is not None:
                se_c = v["allowable_stress"] * e_c
                p_l = 2.0 * se_c * t / (radius - 0.4 * t) if inside else 2.0 * se_c * t / (radius - 1.4 * t)
                p_max = min(p_max, p_l)
            out["maximum_allowable_pressure"] = p_max
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cylindrical shell thickness under internal pressure (ASME VIII-1)",
        version="1.0.0",
        summary=(
            "Minimum thickness of a cylindrical pressure vessel shell under internal pressure by ASME VIII-1 "
            "UG-27(c), on the inside or the outside diameter, for circumferential stress and, when the "
            "efficiency of the circumferential joints is given, for longitudinal stress; with a nominal "
            "thickness it also returns the pressure that thickness allows."
        ),
        keywords=(
            "pressure vessel shell thickness",
            "cylindrical shell",
            "UG-27",
            "ASME VIII-1",
            "MAWP",
            "joint efficiency",
            "圆筒厚度",
            "筒体壁厚",
            "内压圆筒",
            "压力容器壁厚",
            "最大允许工作压力",
        ),
        inputs=(
            PRESSURE,
            INSIDE_DIAMETER,
            OUTSIDE_DIAMETER,
            ALLOWABLE,
            JOINT_EFFICIENCY,
            CORROSION,
            Param(
                "circumferential_joint_efficiency",
                "Joint efficiency of the circumferential (girth) joints, for the longitudinal-stress check. "
                "Optional: that check governs only when this is less than half of joint_efficiency.",
                symbol="E_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            NOMINAL_THICKNESS,
        ),
        outputs=(
            REQUIRED,
            WITH_ALLOWANCE,
            ALLOWED_PRESSURE,
            Output(
                "circumferential_stress_thickness",
                "Thickness for circumferential (hoop) stress, governed by the longitudinal joints.",
                "mm",
                "t_c",
                intermediate=True,
            ),
            Output(
                "longitudinal_stress_thickness",
                "Thickness for longitudinal stress, governed by the circumferential joints.",
                "mm",
                "t_l",
                intermediate=True,
            ),
            Output(
                "design_radius",
                "Radius used: the corroded inside radius D/2 + c, or the outside radius.",
                "mm",
                "R",
                intermediate=True,
            ),
        ),
        formulas=(
            "t_c = P·R/(S·E − 0.6·P), or with the outside radius t_c = P·R_o/(S·E + 0.4·P)",
            "t_l = P·R/(2·S·E_c + 0.4·P), or with the outside radius t_l = P·R_o/(2·S·E_c + 1.4·P)",
            "t = max(t_c, t_l), t_m = t + c",
            "P_max = S·E·t/(R + 0.6·t), with t = t_n − c",
        ),
        assumptions=(
            "Internal pressure only; no wind, weight, support or thermal loads.",
            "With the inside diameter, R is the inside radius in the corroded condition, D/2 + c; with the "
            "outside diameter the outside radius does not change with corrosion.",
        ),
        limitations=(
            "Thin shells only: P up to 0.385·S·E (wall up to half the inside radius). Above that use "
            "mechanical/V-2004.",
            "The minimum thicknesses of UG-16, forming allowances and plate under-tolerance are not applied.",
            "The allowable pressure is that of this shell course alone; the vessel's MAWP is the lowest of all "
            "its components, each corrected for static head.",
        ),
        sources=(UG27,),
        related=("mechanical/V-2004", "mechanical/V-2003", "mechanical/V-2001", "mechanical/P-201"),
        formula=_formula,
    )
)
