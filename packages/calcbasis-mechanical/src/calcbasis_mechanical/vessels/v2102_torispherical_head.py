"""mechanical/V-2102 — torispherical head under internal pressure, ASME VIII-1 UG-32 and Appendix 1-4(d)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v2002_cylinder_thickness import (
    ALLOWABLE,
    ALLOWED_PRESSURE,
    CORROSION,
    JOINT_EFFICIENCY,
    NOMINAL_THICKNESS,
    PRESSURE,
    REQUIRED,
    WITH_ALLOWANCE,
    available_thickness,
    note_thickness,
)

CALC_ID = "mechanical/V-2102"

UG32D = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-32 (torispherical heads) and "
    "Mandatory Appendix 1-4(d)",
    license_status="method_cited",
    note="t = P·L·M/(2·S·E − 0.2·P) with M = (3 + √(L/r))/4; for the standard head with r = 0.06·L, M = 1.77 "
    "and t = 0.885·P·L/(S·E − 0.1·P). On 2026-12-16 the formula, M and the condition t/L ≥ 0.002 were "
    "checked against a worked calculation published by Lawrence Berkeley National Laboratory (D. Shuman, "
    "torispherical head thickness, Division 1 against Division 2), and the factor 1.77 against a university "
    "summary of the code rules (University of Washington ME 356, Table 9.3). The limits on the head shape "
    "(inside knuckle radius at least 6 % of the outside diameter of the skirt and at least three times the "
    "thickness, inside crown radius not above the outside diameter of the skirt) are restated from general knowledge of the code. "
    "The code text itself was not read against the current edition.",
    url="https://www-eng.lbl.gov/~shuman/NEXT/CURRENT_DESIGN/PV/obsolete/calc_torispheric_head_thk_div1_v_div2.pdf",
)


def stress_factor(crown: float, knuckle: float) -> float:
    """M of Appendix 1-4(d)."""
    return (3.0 + math.sqrt(crown / knuckle)) / 4.0


def _formula(v, ctx):
    p, c = v["design_pressure"], v["corrosion_allowance"]
    se = v["allowable_stress"] * v["joint_efficiency"]
    crown, knuckle = v["crown_radius"] + c, v["knuckle_radius"] + c
    if knuckle > crown:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the knuckle radius cannot be larger than the crown radius.",
            hint="Check which radius is which; equal radii describe a hemisphere.",
        )
    if p >= se:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: P is not below S·E, far outside the range of a formed "
            "head formula. No result is returned.",
            hint="Check the units of P and S.",
        )
    m = stress_factor(crown, knuckle)
    out = {"stress_factor": m}
    required = p * crown * m / (2.0 * se - 0.2 * p)
    note_thickness(out, ctx, v, required)
    wall = v["nominal_thickness"] if v["nominal_thickness"] is not None else out["thickness_with_allowance"]
    # Shape limits of the code refer to the head as built (new dimensions).
    skirt = v["skirt_outside_diameter"]
    reference = skirt if skirt is not None else v["crown_radius"]
    if v["knuckle_radius"] < 0.06 * reference * (1.0 - 1e-9):
        ctx.warn(
            "small_knuckle",
            "The knuckle radius is below 6 % of the "
            + ("outside diameter of the skirt" if skirt is not None else "crown radius")
            + ", less than the code allows.",
        )
    if v["knuckle_radius"] < 3.0 * wall * (1.0 - 1e-9):
        ctx.warn("small_knuckle_for_thickness", "The knuckle radius is below three times the head thickness.")
    if skirt is not None and v["crown_radius"] > skirt * (1.0 + 1e-9):
        ctx.warn(
            "flat_crown",
            "The inside crown radius is larger than the outside diameter of the skirt, which the code does not allow.",
        )
    if required / crown < 0.002:
        ctx.warn(
            "thin_head",
            "t/L is below 0.002; the code then asks for the additional check of Appendix 1-4(f) against "
            "buckling of the knuckle, which is not part of this calculation.",
        )
    t = available_thickness(v, CALC_ID)
    if t is not None:
        out["maximum_allowable_pressure"] = 2.0 * se * t / (crown * m + 0.2 * t)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torispherical head thickness under internal pressure (ASME VIII-1)",
        version="1.0.0",
        summary=(
            "Minimum thickness of a torispherical (flanged and dished) head with pressure on the concave side "
            "by ASME VIII-1 UG-32 and Appendix 1-4(d), for any crown and knuckle radius through the factor M; "
            "with a nominal thickness it also returns the pressure that thickness allows."
        ),
        keywords=(
            "torispherical head thickness",
            "flanged and dished head",
            "F&D head",
            "dished end",
            "UG-32",
            "ASME VIII-1",
            "M factor",
            "碟形封头",
            "碟形封头厚度",
            "带折边球形封头",
        ),
        inputs=(
            PRESSURE,
            Param(
                "crown_radius",
                "Inside crown (dish) radius L in the new condition. The standard flanged and dished head has a "
                "crown radius equal to the outside diameter of the skirt.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "knuckle_radius",
                "Inside knuckle radius r in the new condition. The standard flanged and dished head has 6 % of "
                "the crown radius.",
                unit="mm",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ALLOWABLE,
            JOINT_EFFICIENCY,
            CORROSION,
            NOMINAL_THICKNESS,
            Param(
                "skirt_outside_diameter",
                "Outside diameter of the head skirt. Optional: used only to check the crown and knuckle radii "
                "against the shape limits of the code.",
                unit="mm",
                symbol="D_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            REQUIRED,
            WITH_ALLOWANCE,
            ALLOWED_PRESSURE,
            Output("stress_factor", "Factor M of the head shape.", "1", "M", intermediate=True),
        ),
        formulas=(
            "M = (3 + √(L/r))/4",
            "t = P·L·M/(2·S·E − 0.2·P)",
            "t_m = t + c",
            "P_max = 2·S·E·t/(L·M + 0.2·t), with t = t_n − c",
        ),
        assumptions=(
            "Pressure on the concave side only.",
            "L and r are inside radii; in the formula both are taken in the corroded condition, L + c and r + c.",
            "E is the efficiency of the joints in the head; a seamless head attached by a fully radiographed "
            "joint has E = 1.",
        ),
        limitations=(
            "Thinning during forming, the straight flange and the minimum thicknesses of UG-16 are not applied.",
            "Heads with t/L below 0.002 need the additional check of Appendix 1-4(f), which is not done here; "
            "a warning is given.",
            "The code limits the allowable stress used for heads of high-strength steel; that limit is not "
            "applied here.",
        ),
        sources=(UG32D,),
        related=("mechanical/V-2101", "mechanical/V-2103", "mechanical/V-2002", "mechanical/P-219"),
        formula=_formula,
    )
)
