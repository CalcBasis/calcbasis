"""mechanical/P-236 — remaining strength of a corroded pipe, original and modified ASME B31G."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p603_pressure_stresses import OUTSIDE_DIAMETER

CALC_ID = "mechanical/P-236"

METHODS = ("original", "modified")

B31G = Source(
    title="ASME B31G, Manual for Determining the Remaining Strength of Corroded Pipelines, Level 1 evaluation",
    license_status="method_cited",
    note="z = L²/(D·t). Original B31G: flow stress 1.1·SMYS, M = √(1 + 0.8·z); for z ≤ 20, S_F = S_flow·(1 − "
    "(2/3)·d/t)/(1 − (2/3)·(d/t)/M), and for z > 20, S_F = S_flow·(1 − d/t). Modified B31G (0.85 dL): flow "
    "stress SMYS + 69 MPa (10 ksi), M = √(1 + 0.6275·z − 0.003375·z²) for z ≤ 50 and 0.032·z + 3.3 above, "
    "S_F = S_flow·(1 − 0.85·d/t)/(1 − 0.85·(d/t)/M). Failure pressure 2·S_F·t/D. The method applies to "
    "depths from 10 % to 80 % of the wall. Restated from general knowledge of the standard, not read "
    "against the current edition.",
)


def _formula(v, ctx):
    od, t, d, length = v["outside_diameter"], v["wall_thickness"], v["defect_depth"], v["defect_length"]
    if 2.0 * t >= od:
        raise CalcError(
            "out_of_scope",
            "Twice the wall is not smaller than the outside diameter.",
            hint="Check the wall thickness and its unit.",
        )
    ratio = d / t
    if ratio > 0.8:
        raise CalcError(
            "out_of_scope",
            f"The defect depth is {ratio:.0%} of the wall; B31G does not apply above 80 %.",
            hint="Metal loss deeper than 80 % of the wall must be repaired or replaced.",
        )
    smys = v["specified_minimum_yield"]
    z = length**2 / (od * t)
    if v["method"] == "original":
        flow = 1.1 * smys
        folias = math.sqrt(1.0 + 0.8 * z)
        if z <= 20.0:
            s_f = flow * (1.0 - 2.0 / 3.0 * ratio) / (1.0 - 2.0 / 3.0 * ratio / folias)
        else:
            s_f = flow * (1.0 - ratio)
    else:
        flow = smys + 69.0
        folias = math.sqrt(1.0 + 0.6275 * z - 0.003375 * z**2) if z <= 50.0 else 0.032 * z + 3.3
        s_f = flow * (1.0 - 0.85 * ratio) / (1.0 - 0.85 * ratio / folias)
    p_f = 2.0 * s_f * t / od
    safe = p_f / v["safety_factor"]
    out = {
        "failure_pressure": p_f,
        "safe_pressure": safe,
        "failure_stress": s_f,
        "flow_stress": flow,
        "folias_factor": folias,
        "length_parameter": z,
        "depth_ratio": ratio,
    }
    if ratio < 0.1:
        ctx.warn(
            "shallow_defect",
            "Metal loss shallower than 10 % of the wall is generally acceptable without this evaluation.",
        )
    maop = v["operating_pressure"]
    if maop is not None:
        out["pressure_ratio"] = maop / safe
        if maop > safe:
            ctx.warn(
                "operating_pressure_above_safe_pressure",
                f"The operating pressure ({maop:.2f} MPa) is above the safe pressure ({safe:.2f} MPa): reduce "
                "pressure, repair, or do a more detailed (Level 2 or effective area) assessment.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Remaining strength of corroded pipe (B31G)",
        version="1.0.0",
        summary=(
            "Level 1 assessment of a corrosion metal-loss defect in a pipeline by original ASME B31G or "
            "modified B31G (0.85 dL): Folias bulging factor, failure stress and failure pressure from the "
            "defect depth and axial length, and the safe operating pressure with a safety factor."
        ),
        keywords=(
            "B31G",
            "modified B31G 0.85dL",
            "corroded pipe remaining strength",
            "metal loss defect assessment",
            "Folias factor",
            "腐蚀缺陷剩余强度",
            "腐蚀管道评价",
            "失效压力",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            Param(
                "wall_thickness",
                "Nominal wall thickness of the pipe, uncorroded.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "defect_depth",
                "Maximum depth of the metal loss.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "defect_length",
                "Length of the metal loss along the pipe axis.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specified_minimum_yield",
                "Specified minimum yield strength of the pipe. No default.",
                unit="MPa",
                symbol="SMYS",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "method",
                "original: B31G as first published, parabolic defect shape, flow stress 1.1·SMYS. modified: "
                "the 0.85 dL method, less conservative for long defects. No default.",
                kind="choice",
                choices=METHODS,
            ),
            Param(
                "safety_factor",
                "Safety factor between failure pressure and safe operating pressure.",
                symbol="SF",
                default=1.25,
                default_reason="1.25 is the minimum B31G recommends; many operators use the ratio of the "
                "hydrostatic test pressure to MAOP, 1.39 for a 0.72 design factor",
                hard_min=1.0,
            ),
            Param(
                "operating_pressure",
                "Maximum allowable operating pressure of the line. Optional: when given, it is compared with "
                "the safe pressure.",
                unit="MPa",
                symbol="P_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("safe_pressure", "Failure pressure divided by the safety factor.", "MPa", "P_S"),
            Output("failure_pressure", "Estimated failure pressure of the corroded pipe.", "MPa", "P_F"),
            Output("pressure_ratio", "Operating pressure divided by the safe pressure.", "", "U"),
            Output("failure_stress", "Hoop stress at failure.", "MPa", "S_F"),
            Output("flow_stress", "Flow stress used.", "MPa", "S_flow", intermediate=True),
            Output("folias_factor", "Bulging (Folias) factor.", "", "M", intermediate=True),
            Output("length_parameter", "z = L²/(D·t).", "", "z", intermediate=True),
            Output("depth_ratio", "Defect depth over wall thickness.", "", "d/t", intermediate=True),
        ),
        formulas=(
            "z = L²/(D·t)",
            "M = √(1 + 0.8·z)",
            "S_F = 1.1·SMYS·(1 − (2/3)·d/t)/(1 − (2/3)·(d/t)/M)",
            "M = √(1 + 0.6275·z − 0.003375·z²)",
            "S_F = (SMYS + 69 MPa)·(1 − 0.85·d/t)/(1 − 0.85·(d/t)/M)",
            "P_F = 2·S_F·t/D",
            "P_S = P_F/SF",
        ),
        assumptions=(
            "The second and third formulas are original B31G for z ≤ 20; above that S_F = 1.1·SMYS·(1 − d/t). "
            "The fourth and fifth are modified B31G; above z = 50, M = 0.032·z + 3.3.",
            "The defect is blunt corrosion metal loss in ductile pipe body, loaded by internal pressure only.",
            "Defect length is the full axial extent, with interacting pits treated as one defect.",
        ),
        limitations=(
            "Not for cracks, dents, gouges, selective seam corrosion, or defects in welds of low toughness.",
            "Not for depths above 80 % of the wall; circumferential extent and axial or bending loads are "
            "not considered.",
            "A detailed river-bottom profile assessment (effective area, RSTRENG) usually gives a higher "
            "safe pressure; it is not implemented.",
            "The safe pressure may not exceed the pressure the uncorroded pipe is rated for.",
        ),
        sources=(B31G,),
        related=("mechanical/P-239", "mechanical/P-204", "mechanical/P-205", "mechanical/P-610"),
        formula=_formula,
    )
)
