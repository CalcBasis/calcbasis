"""mechanical/V-2201 — conical shell or head under internal pressure, ASME VIII-1 UG-32 and Appendix 1-4(e)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v2002_cylinder_thickness import (
    ALLOWABLE,
    ALLOWED_PRESSURE,
    CORROSION,
    INSIDE_DIAMETER,
    JOINT_EFFICIENCY,
    NOMINAL_THICKNESS,
    OUTSIDE_DIAMETER,
    PRESSURE,
    REQUIRED,
    WITH_ALLOWANCE,
    available_thickness,
    note_thickness,
    which_diameter,
)

CALC_ID = "mechanical/V-2201"

UG32G = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-32 (conical heads and sections "
    "without transition knuckle) and Mandatory Appendix 1-4(e)",
    license_status="method_cited",
    note="t = P·D/(2·cos α·(S·E − 0.6·P)) with D the inside diameter at the large end and α half the apex "
    "angle, for α up to 30°. Restated from general knowledge of the code and not read against the current "
    "edition; no public copy of this formula was found on 2026-12-16. It is the cylinder formula of UG-27 "
    "with the radius of circumferential curvature of the cone, D/(2·cos α), in place of R, which membrane "
    "theory gives (see mechanical/V-2001). The outside-diameter form follows from D = D_o − 2·t·cos α by "
    "algebra.",
)


def _formula(v, ctx):
    p, c = v["design_pressure"], v["corrosion_allowance"]
    se = v["allowable_stress"] * v["joint_efficiency"]
    cos_a = math.cos(math.radians(v["half_apex_angle"]))
    inside, d = which_diameter(v, CALC_ID)
    if inside:
        d += 2.0 * c / cos_a
    if p > 0.385 * se:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: P is above 0.385·S·E, outside the range of the "
            "thin-shell formula. No result is returned.",
            hint="Check the units of P and S.",
        )
    if inside:
        required = p * d / (2.0 * cos_a * (se - 0.6 * p))
    else:
        required = p * d / (2.0 * cos_a * (se + 0.4 * p))
    out = {"design_diameter": d}
    note_thickness(out, ctx, v, required)
    t = available_thickness(v, CALC_ID)
    if t is not None:
        if inside:
            out["maximum_allowable_pressure"] = 2.0 * se * t * cos_a / (d + 1.2 * t * cos_a)
        else:
            out["maximum_allowable_pressure"] = 2.0 * se * t * cos_a / (d - 0.8 * t * cos_a)
    ctx.warn(
        "junction_not_checked",
        "The junctions of the cone with the cylinders at its large and small ends may need reinforcement "
        "(Appendix 1-5); that check is not part of this calculation.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conical shell thickness under internal pressure (ASME VIII-1)",
        version="1.0.0",
        summary=(
            "Minimum thickness of a conical head or conical shell section without a knuckle under internal "
            "pressure by ASME VIII-1 UG-32 and Appendix 1-4(e), for a half apex angle up to 30°, on the "
            "inside or the outside diameter at the large end; with a nominal thickness it also returns the "
            "pressure that thickness allows."
        ),
        keywords=(
            "conical shell thickness",
            "conical head",
            "cone",
            "conical transition",
            "half apex angle",
            "UG-32",
            "ASME VIII-1",
            "锥壳厚度",
            "锥形封头",
            "锥体壁厚",
            "变径段",
        ),
        inputs=(
            PRESSURE,
            INSIDE_DIAMETER,
            OUTSIDE_DIAMETER,
            Param(
                "half_apex_angle",
                "Half of the included (apex) angle of the cone, measured from the axis.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=30.0,
                range_reason="the code formula for a cone without a knuckle holds up to 30°; a steeper cone "
                "needs a knuckle (toriconical head) or a special analysis of the junction",
            ),
            ALLOWABLE,
            JOINT_EFFICIENCY,
            CORROSION,
            NOMINAL_THICKNESS,
        ),
        outputs=(
            REQUIRED,
            WITH_ALLOWANCE,
            ALLOWED_PRESSURE,
            Output(
                "design_diameter",
                "Diameter used: the inside diameter at the large end in the corroded condition, or the outside "
                "diameter.",
                "mm",
                "D_c",
                intermediate=True,
            ),
        ),
        formulas=(
            "t = P·D/(2·cos α·(S·E − 0.6·P)), or with the outside diameter t = P·D_o/(2·cos α·(S·E + 0.4·P))",
            "t_m = t + c",
            "P_max = 2·S·E·t·cos α/(D + 1.2·t·cos α), with t = t_n − c",
        ),
        assumptions=(
            "Internal pressure only; the diameter is that at the large end of the cone, where the membrane "
            "stress is highest. For a thinner course further down the cone, give the diameter at the large end "
            "of that course.",
            "With the inside diameter, corrosion widens the bore by 2·c/cos α, since the allowance is measured "
            "perpendicular to the wall.",
        ),
        limitations=(
            "Half apex angle up to 30°, cone without transition knuckles.",
            "The cone-to-cylinder junctions (Appendix 1-5) and external pressure are not checked.",
            "The minimum thicknesses of UG-16 and plate under-tolerance are not applied.",
        ),
        sources=(UG32G,),
        related=("mechanical/V-2002", "mechanical/V-2001", "mechanical/V-2101", "mechanical/P-219"),
        formula=_formula,
    )
)
