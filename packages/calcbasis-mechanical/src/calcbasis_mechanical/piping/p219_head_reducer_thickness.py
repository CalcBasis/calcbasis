"""mechanical/P-219 — thickness of formed heads and conical reducers under internal pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import ALLOWABLE, ALLOWANCES, PRESSURE, QUALITY

CALC_ID = "mechanical/P-219"

SHAPES = ("ellipsoidal_2to1", "torispherical", "hemispherical", "conical")

UG32 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-32 and Appendix 1-4, formed heads "
    "and conical sections under internal pressure",
    license_status="method_cited",
    note="2:1 ellipsoidal t = P·D/(2·S·E − 0.2·P); hemispherical t = P·L/(2·S·E − 0.2·P) with L = D/2; "
    "torispherical t = P·L·M/(2·S·E − 0.2·P) with M = (3 + √(L/r))/4, which for the standard knuckle r = 0.06·L "
    "is 1.77 (t = 0.885·P·L/(S·E − 0.1·P)); cone or conical reducer t = P·D/(2·cos α·(S·E − 0.6·P)) for a "
    "half apex angle up to 30°. D and L are inside dimensions. On 2026-12-15 the ellipsoidal, hemispherical, "
    "flanged-and-dished (1.77) and cylinder formulas were checked against a university summary of the code "
    "rules (University of Washington ME 356, Table 9.3); the M factor, the conical formula and the limits "
    "are restated from general knowledge of the code and were not read against the current edition.",
    url="https://faculty.washington.edu/vkumar/me356/pv_rules.pdf",
)
B313_REDUCER = Source(
    title="ASME B31.3, Process Piping, para. 304.4 (closures) and 304.6 (reducers)",
    license_status="method_cited",
    note="The piping code allows closures and concentric reducers that are not listed components to be designed "
    "by the pressure vessel code rules for heads and conical sections. Restated from general knowledge of the "
    "code, not read against the current edition. EN 13480-3 has its own formulas, not implemented here.",
)


def _formula(v, ctx):
    p, d, shape = v["design_pressure"], v["inside_diameter"], v["shape"]
    se = v["allowable_stress"] * v["quality_factor"]
    crown, knuckle, angle = v["crown_radius"], v["knuckle_radius"], v["half_apex_angle"]
    if p >= se / 0.6:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the pressure is not below S·E/0.6, so the thin-shell "
            "formulas have no solution. No result is returned.",
            hint="Check the units of the pressure and the allowable stress.",
        )
    out = {"cylinder_thickness": p * d / 2.0 / (se - 0.6 * p)}
    if shape == "ellipsoidal_2to1":
        t = p * d / (2.0 * se - 0.2 * p)
    elif shape == "hemispherical":
        t = p * (d / 2.0) / (2.0 * se - 0.2 * p)
        if p > 0.665 * se:
            ctx.warn(
                "thick_sphere",
                "P is above 0.665·S·E, outside the range of the thin-sphere formula; the code gives a thick-shell "
                "formula for this range.",
            )
    elif shape == "torispherical":
        if crown is None or knuckle is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a torispherical head needs crown_radius and knuckle_radius.",
                hint="The standard flanged and dished head has a crown radius equal to the outside diameter and "
                "a knuckle radius of 6 % of it.",
            )
        if knuckle > crown:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the knuckle radius cannot be larger than the crown radius.",
                hint="Check which radius is which.",
            )
        m = (3.0 + math.sqrt(crown / knuckle)) / 4.0
        out["stress_factor"] = m
        t = p * crown * m / (2.0 * se - 0.2 * p)
        if knuckle < 0.06 * crown * (1.0 - 1e-9):
            ctx.warn(
                "small_knuckle",
                "The knuckle radius is below 6 % of the crown radius, the smallest the code allows.",
            )
        if crown > 1.1 * d:
            ctx.warn(
                "flat_crown",
                "The crown radius is larger than the head diameter; the code limits it to the outside diameter "
                "of the skirt.",
            )
    else:
        if angle is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a cone or conical reducer needs half_apex_angle.",
                hint="For a concentric reducer tan α = (D_large − D_small)/(2 x length).",
            )
        t = p * d / (2.0 * math.cos(math.radians(angle)) * (se - 0.6 * p))
        if angle > 30.0:
            ctx.warn(
                "steep_cone",
                f"A half apex angle of {angle:g}° is above 30°; the formula alone is not accepted and the "
                "cone-to-cylinder junctions need a special analysis.",
            )
        ctx.warn(
            "junction_not_checked",
            "The junctions of the cone with the cylinders at both ends may need reinforcement or a knuckle; "
            "that check is not part of this calculation.",
        )
    out["pressure_design_thickness"] = t
    out["minimum_required_thickness"] = t + v["allowances"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Formed head and conical reducer thickness",
        version="1.0.0",
        summary=(
            "Minimum thickness under internal pressure of a 2:1 ellipsoidal, torispherical or hemispherical "
            "end cap and of a cone or concentric conical reducer by the ASME VIII-1 UG-32 formulas, which the "
            "piping codes use for closures and reducers that are not listed components."
        ),
        keywords=(
            "ellipsoidal head thickness",
            "torispherical head",
            "hemispherical head",
            "conical reducer thickness",
            "pipe cap thickness",
            "UG-32",
            "封头厚度",
            "椭圆封头",
            "异径管壁厚",
            "锥形大小头",
        ),
        inputs=(
            PRESSURE,
            Param("shape", "Shape of the head or reducer.", kind="choice", choices=SHAPES),
            Param(
                "inside_diameter",
                "Inside diameter of the head skirt; for a cone or reducer, the inside diameter at the large end "
                "(or at the section being checked).",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ALLOWABLE,
            QUALITY,
            ALLOWANCES,
            Param(
                "crown_radius",
                "Inside crown (dish) radius of a torispherical head.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "knuckle_radius",
                "Inside knuckle radius of a torispherical head.",
                unit="mm",
                symbol="r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "half_apex_angle",
                "Half of the included angle of the cone, measured from the axis.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=60.0,
            ),
        ),
        outputs=(
            Output("minimum_required_thickness", "Minimum required thickness including allowances.", "mm", "t_m"),
            Output("pressure_design_thickness", "Thickness before allowances.", "mm", "t", intermediate=True),
            Output("stress_factor", "Factor M of the torispherical head.", "1", "M", intermediate=True),
            Output(
                "cylinder_thickness",
                "Thickness of a cylinder of the same inside diameter, for comparison.",
                "mm",
                "t_c",
                intermediate=True,
            ),
        ),
        formulas=(
            "t = P·D/(2·S·E − 0.2·P)   (2:1 ellipsoidal)",
            "t = P·L·M/(2·S·E − 0.2·P), M = (3 + √(L/r))/4   (torispherical)",
            "t = P·(D/2)/(2·S·E − 0.2·P)   (hemispherical)",
            "t = P·D/(2·cos α·(S·E − 0.6·P))   (cone, α ≤ 30°)",
            "t_m = t + c",
        ),
        assumptions=(
            "Internal pressure only; seamless or fully welded head of uniform thickness after forming.",
            "D, L and r are inside dimensions in the corroded condition.",
        ),
        limitations=(
            "No external pressure, no thinning allowance for forming, and no check of the cone-to-cylinder "
            "junctions or of a toriconical knuckle.",
            "Standard butt-welding caps and reducers (ASME B16.9) are rated with the matching pipe and do not "
            "need this calculation.",
            "Formulas of the pressure vessel code used with the piping allowable stress; EN 13480-3 and "
            "GB/T 20801 give their own formulas.",
        ),
        sources=(UG32, B313_REDUCER),
        related=("mechanical/P-201", "mechanical/P-218", "mechanical/P-217", "mechanical/P-211"),
        formula=_formula,
    )
)
