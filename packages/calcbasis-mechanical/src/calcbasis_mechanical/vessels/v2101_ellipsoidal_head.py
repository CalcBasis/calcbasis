"""mechanical/V-2101 — ellipsoidal head under internal pressure, ASME VIII-1 UG-32 and Appendix 1-4(c)."""

from __future__ import annotations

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

CALC_ID = "mechanical/V-2101"

UG32C = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-32 (ellipsoidal heads) and "
    "Mandatory Appendix 1-4(c)",
    license_status="method_cited",
    note="t = P·D·K/(2·S·E − 0.2·P) with K = (2 + (D/2h)²)/6, which is 1 for the 2:1 head (D/2h = 2) and "
    "gives the UG-32 formula t = P·D/(2·S·E − 0.2·P); the code tabulates K for D/2h from 1.0 to 3.0. On "
    "2026-12-16 the 2:1 formula was checked against a university summary of the code rules (University of "
    "Washington ME 356, Table 9.3); K, the general formula and its pressure form were read on a secondary "
    "web page (Industrial Monitor Direct knowledge base), which is not an authoritative source. The "
    "outside-diameter form follows from D = D_o − 2·t by algebra. The rule that heads with t/L below 0.002 "
    "need the additional check of Appendix 1-4(f) is restated from general knowledge of the code. The code "
    "text itself was not read against the current edition.",
    url="https://faculty.washington.edu/vkumar/me356/pv_rules.pdf",
)


def stress_factor(ratio: float) -> float:
    """K of Appendix 1-4(c) from the ratio D/2h of the major axis to twice the head depth."""
    return (2.0 + ratio**2) / 6.0


def _formula(v, ctx):
    p, c = v["design_pressure"], v["corrosion_allowance"]
    se = v["allowable_stress"] * v["joint_efficiency"]
    inside, d = which_diameter(v, CALC_ID)
    depth = v["head_depth"]
    if inside:
        d += 2.0 * c
        depth = d / 4.0 if depth is None else depth + c
    elif depth is None:
        depth = d / 4.0
    ratio = d / (2.0 * depth)
    if not 1.0 - 1e-9 <= ratio <= 3.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: D/2h = {ratio:.3g} is outside 1.0 to 3.0, the range "
            "for which the code gives the factor K. No result is returned.",
            hint="head_depth is the depth of the dished part only, without the straight flange; D/2h = 2 is the "
            "standard head and 1 is a hemisphere.",
        )
    if p >= se:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: P is not below S·E, far outside the range of a formed "
            "head formula. No result is returned.",
            hint="Check the units of P and S.",
        )
    k = stress_factor(ratio)
    out = {"stress_factor": k, "depth_ratio": ratio}
    if inside:
        required = p * d * k / (2.0 * se - 0.2 * p)
    else:
        required = p * d * k / (2.0 * se + 2.0 * p * (k - 0.1))
    note_thickness(out, ctx, v, required)
    # Crown radius of the true ellipse, D²/(4h); the code's equivalent spherical radius K1·D is smaller.
    crown = d * d / (4.0 * depth)
    if required / crown < 0.002:
        ctx.warn(
            "thin_head",
            "The required thickness is below 0.002 times the crown radius of the ellipse, so t/L may be below "
            "0.002; the code then asks for the additional check of Appendix 1-4(f) against buckling of the "
            "knuckle region, which is not part of this calculation.",
        )
    t = available_thickness(v, CALC_ID)
    if t is not None:
        if inside:
            out["maximum_allowable_pressure"] = 2.0 * se * t / (k * d + 0.2 * t)
        else:
            out["maximum_allowable_pressure"] = 2.0 * se * t / (k * d - 2.0 * t * (k - 0.1))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ellipsoidal head thickness under internal pressure (ASME VIII-1)",
        version="1.0.0",
        summary=(
            "Minimum thickness of an ellipsoidal head with pressure on the concave side by ASME VIII-1 UG-32 "
            "and Appendix 1-4(c): the standard 2:1 head, or any ratio of diameter to twice the depth from 1 "
            "to 3 through the factor K; with a nominal thickness it also returns the pressure that thickness "
            "allows."
        ),
        keywords=(
            "ellipsoidal head thickness",
            "2:1 elliptical head",
            "semi-elliptical head",
            "UG-32",
            "ASME VIII-1",
            "K factor",
            "formed head",
            "椭圆封头",
            "椭圆形封头厚度",
            "标准椭圆封头",
        ),
        inputs=(
            PRESSURE,
            INSIDE_DIAMETER,
            OUTSIDE_DIAMETER,
            Param(
                "head_depth",
                "Depth h of the dished part of the head, without the straight flange, measured on the same "
                "surface as the diameter given (inside depth with the inside diameter). Optional: left out, the "
                "head is the standard 2:1 shape, h = D/4.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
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
            Output("stress_factor", "Factor K of the head shape.", "1", "K", intermediate=True),
            Output(
                "depth_ratio",
                "Ratio D/2h of the diameter to twice the depth, in the corroded condition.",
                "1",
                "k_h",
                intermediate=True,
            ),
        ),
        formulas=(
            "K = (2 + (D/2h)²)/6",
            "t = P·D·K/(2·S·E − 0.2·P), or with the outside diameter t = P·D_o·K/(2·S·E + 2·P·(K − 0.1))",
            "t_m = t + c",
            "P_max = 2·S·E·t/(K·D + 0.2·t), with t = t_n − c",
        ),
        assumptions=(
            "Pressure on the concave side only; the head is a true semi-ellipsoid of revolution.",
            "With the inside diameter, D and h are taken in the corroded condition, D + 2·c and h + c.",
            "E is the efficiency of the joints in the head; a seamless head attached by a fully radiographed "
            "joint has E = 1.",
        ),
        limitations=(
            "D/2h from 1.0 to 3.0 only.",
            "Thinning during forming, the straight flange and the minimum thicknesses of UG-16 are not applied.",
            "Heads with t/L below 0.002 need the additional check of Appendix 1-4(f), which is not done here; "
            "a warning is given when that may be the case.",
            "The code limits the allowable stress used for heads of high-strength steel; that limit is not "
            "applied here.",
        ),
        sources=(UG32C,),
        related=("mechanical/V-2102", "mechanical/V-2103", "mechanical/V-2002", "mechanical/P-219"),
        formula=_formula,
    )
)
