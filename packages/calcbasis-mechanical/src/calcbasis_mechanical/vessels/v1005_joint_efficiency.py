"""mechanical/V-1005 — weld joint efficiency by joint type and examination (ASME VIII-1, GB/T 150.1, PED)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1005"

UW12 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, Table UW-12 (joint efficiencies)",
    license_status="method_cited",
    note="Type 1 (double-welded butt or equivalent) 1.00 / 0.85 / 0.70 for full, spot and no radiography; type 2 "
    "(single-welded butt with backing strip) 0.90 / 0.80 / 0.65; types 3 to 6 without radiography only: 0.60, "
    "0.55, 0.50 and 0.45. The code table was not read; the values were checked against two public summaries "
    "(Engineers Edge and an API 510 study guide), which agree. The thickness and category limits of types 3 to "
    "6 quoted in the notes come from the study guide only.",
)
GB150 = Source(
    title="GB/T 150.1-2024 Pressure vessels, Part 1: General requirements, 5.5.2.2 (4.5.2.2 in the 2011 edition)",
    license_status="method_cited",
    note="Double-sided butt joints and equivalent full-penetration butt joints: φ = 1.0 with full and 0.85 with "
    "partial non-destructive examination; single-sided butt joints with a backing strip along the whole root: "
    "0.9 and 0.8. Read in the public copy at law.resource.org (2011 edition) and checked on 2026-12-17 against "
    "clause 5.5.2.2 of the 2024 edition, which gives the same four values.",
)
PED = Source(
    title="Directive 2014/68/EU (Pressure Equipment Directive), Annex I, 7.2 (joint coefficients)",
    license_status="public_domain",
    note="1 for equipment whose destructive and non-destructive tests confirm that the whole series of joints "
    "shows no significant defects, 0.85 with random non-destructive testing and 0.7 with visual inspection "
    "only. Read at legislation.gov.uk.",
)

# code -> joint -> examination -> efficiency
TABLE = {
    "asme_viii_1": {
        "type_1_double_butt": {"full": 1.00, "spot": 0.85, "none": 0.70},
        "type_2_single_butt_backing": {"full": 0.90, "spot": 0.80, "none": 0.65},
        "type_3_single_butt_no_backing": {"none": 0.60},
        "type_4_double_fillet_lap": {"none": 0.55},
        "type_5_single_fillet_lap_plug": {"none": 0.50},
        "type_6_single_fillet_lap": {"none": 0.45},
    },
    "gb_150": {
        "type_1_double_butt": {"full": 1.0, "spot": 0.85},
        "type_2_single_butt_backing": {"full": 0.9, "spot": 0.8},
    },
    "ped": {
        "any": {"full": 1.0, "spot": 0.85, "none": 0.7},
    },
}
LIMITS = {
    "type_3_single_butt_no_backing": "circumferential joints only, up to 16 mm (5/8 in) thick",
    "type_4_double_fillet_lap": "longitudinal joints up to 10 mm (3/8 in), circumferential up to 16 mm (5/8 in)",
    "type_5_single_fillet_lap_plug": "circumferential joints only, up to 13 mm (1/2 in)",
    "type_6_single_fillet_lap": "heads convex to pressure, up to 6 mm (1/4 in)",
}
JOINTS = (*TABLE["asme_viii_1"], "any")


def efficiency(code: str, joint: str, examination: str) -> float:
    joints = TABLE[code]
    if joint not in joints:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: joint {joint} has no entry for {code}.",
            hint="Joints listed for this code: " + ", ".join(joints) + ".",
        )
    if examination not in joints[joint]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {code} gives no joint efficiency for {joint} with examination '{examination}'.",
            hint="Examinations listed for this joint: " + ", ".join(joints[joint]) + ".",
        )
    return joints[joint][examination]


def _formula(v, ctx):
    value = efficiency(v["code"], v["joint"], v["examination"])
    if v["code"] == "asme_viii_1" and v["joint"] in LIMITS:
        ctx.warn("joint_type_limits", f"Table UW-12 limits this joint type: {LIMITS[v['joint']]}.")
    return {"joint_efficiency": value}


register(
    Calculation(
        id=CALC_ID,
        name="Weld joint efficiency by joint type and examination (ASME VIII-1, GB/T 150.1, PED)",
        version="1.0.1",
        summary=(
            "Joint efficiency E (joint coefficient φ or z) for a welded joint from the joint type and the extent "
            "of examination, by ASME VIII-1 Table UW-12, GB/T 150.1 5.5.2 or Annex I of the Pressure Equipment "
            "Directive."
        ),
        keywords=(
            "joint efficiency",
            "UW-12",
            "radiography",
            "weld joint coefficient",
            "spot RT",
            "焊接接头系数",
            "焊缝系数",
            "无损检测比例",
            "射线检测",
        ),
        inputs=(
            Param("code", "Design code.", kind="choice", choices=tuple(TABLE)),
            Param(
                "joint",
                "Joint type (UW-12 numbering; GB/T 150.1 has the two butt types; use 'any' for the directive).",
                kind="choice",
                choices=JOINTS,
            ),
            Param(
                "examination",
                "Extent of examination: full, spot (partial or random), or none (visual only).",
                kind="choice",
                choices=("full", "spot", "none"),
            ),
        ),
        outputs=(Output("joint_efficiency", "Joint efficiency or joint coefficient.", "1", "E"),),
        formulas=("E from the table of the chosen code",),
        assumptions=("The joint is made and examined as the code requires for the efficiency taken.",),
        limitations=(
            "The UW-12(d) rule for seamless sections (1.00 or 0.85 by the examination of the adjoining joints) "
            "and the UW-11 rules on when full radiography is mandatory are not applied.",
            "EN 13445 testing groups are not covered; the directive values are the legal maxima.",
        ),
        sources=(UW12, GB150, PED),
        related=("mechanical/V-2002", "mechanical/V-2007", "mechanical/V-2006", "mechanical/V-1004"),
        formula=_formula,
    )
)
