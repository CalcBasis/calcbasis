"""mechanical/A-2105 — strength of an aluminium section in compression (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import BOLTED, GB_NOTE, STRENGTH, bad, gb50429, load, need, passes, positive

CALC_ID = "mechanical/A-2105"


def _formula(v, ctx):
    gross, effective = v["gross_area"], v["effective_area"]
    if effective > gross:
        raise bad("effective_area is above the gross area.", "Check the areas.")
    net = effective - v["hole_area"]
    if net <= 0.0:
        raise bad("The holes are larger than the effective section.", "Check the areas.")
    share = 1.0
    if v["connection"] == "friction":
        total, row = (need(v, n, "A friction-type connection") for n in ("bolt_count", "row_bolts"))
        if row > total:
            raise bad("row_bolts is above bolt_count.", "row_bolts counts the bolts in the first row only.")
        share = 1.0 - 0.5 * row / total
    force, strength = v["axial_force"] * 1.0e3, v["design_strength"]
    net_stress, gross_stress = share * force / net, force / gross
    use = max(net_stress, gross_stress) / strength
    passes(ctx, use, "The section")
    return {
        "utilization": use,
        "resistance": min(net / share, gross) * strength / 1.0e3,
        "net_stress": net_stress,
        "gross_stress": gross_stress,
        "effective_net_area": net,
        "force_share": share,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Strength of an aluminium section in compression (GB 50429)",
        version="1.0.0",
        summary=(
            "Strength of the section of an aluminium compression member by GB 50429-2007 with the effective net area "
            "for local buckling, heat-affected zones and holes. Buckling of the member is a separate check."
        ),
        keywords=(
            "aluminium compression section strength",
            "aluminum effective net area compression",
            "stub column aluminium",
            "铝合金受压构件 截面强度",
            "铝合金 有效净截面",
        ),
        inputs=(
            load("axial_force", "Design compression.", "kN", "N"),
            STRENGTH,
            positive("gross_area", "Gross area of the section.", "mm**2", "A"),
            positive(
                "effective_area",
                "Sum of width times effective thickness of all plates, for local buckling (A-1601) and "
                "heat-affected zones (A-1604).",
                "mm**2",
                "A_e",
            ),
            load("hole_area", "Area of the holes in the section.", "mm**2", "A_h"),
            *BOLTED,
        ),
        outputs=(
            Output("utilization", "Largest stress over the design strength.", "1", "U"),
            Output("resistance", "Largest compression of the section.", "kN", "N_R"),
            Output("net_stress", "Stress in the effective net section.", "MPa", "σ_n"),
            Output("gross_stress", "Stress in the gross section.", "MPa", "σ_g"),
            Output("effective_net_area", "Effective net area.", "mm**2", "A_en"),
            Output("force_share", "Part of the force in the first net section.", "1", "κ_N", intermediate=True),
        ),
        formulas=(
            "A_en = A_e − A_h",
            "σ_n = κ_N·N/A_en ≤ f, σ_g = N/A ≤ f",
            "κ_N = 1, or 1 − 0.5·n_1/n with friction-type bolts",
            "N_R = f·min(A_en/κ_N, A), U = max(σ_n, σ_g)/f",
        ),
        assumptions=("The force acts in the centroid of the effective section.",),
        limitations=(GB_NOTE, "Longer members buckle first: check A-2102 or A-2103 as well."),
        sources=(gb50429("7.1.2 and 7.1.3, with commentary", "Effective net section in compression."),),
        related=("mechanical/A-1601", "mechanical/A-1604", "mechanical/A-2102"),
        formula=_formula,
    )
)
