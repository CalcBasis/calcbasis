"""mechanical/A-2001 — aluminium member in tension (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import BOLTED, EPS, GAMMA, GAMMA_LOCAL, GB_NOTE, STRENGTH, bad, gb50429, load, need, passes, positive

CALC_ID = "mechanical/A-2001"


def _formula(v, ctx):
    area = v["gross_area"]
    zone, factor = v["haz_area"], 1.0
    if zone > 0.0:
        factor = need(v, "haz_factor", "A welded member", "Take it from A-1201.")
    if v["hole_area"] >= area or zone > area:
        raise bad("The holes or the heat-affected zones are larger than the section.", "Check the areas.")
    net = area - v["hole_area"] - zone * (1.0 - factor)
    if net <= 0.0:
        raise bad("Nothing of the section is left after holes and zones.", "Check the areas.")
    share = 1.0
    if v["connection"] == "friction":
        total, row = (need(v, n, "A friction-type connection") for n in ("bolt_count", "row_bolts"))
        if row > total:
            raise bad("row_bolts is above bolt_count.", "row_bolts counts the bolts in the first row only.")
        share = 1.0 - 0.5 * row / total
    force, strength = v["axial_force"] * 1.0e3, v["design_strength"]
    net_stress, gross_stress = share * force / net, force / area
    use = max(net_stress, gross_stress) / strength
    out = {
        "utilization": use,
        "resistance": min(net / share, area) * strength / 1.0e3,
        "net_stress": net_stress,
        "gross_stress": gross_stress,
        "effective_net_area": net,
        "force_share": share,
    }
    proof, tensile = v["proof_strength"], v["tensile_strength"]
    if proof is not None and tensile is not None:
        if proof > tensile:
            raise bad("The tensile strength is below the proof strength.", "Swap or check the two strengths.")
        if proof / tensile > GAMMA / GAMMA_LOCAL * (1.0 + EPS):
            ctx.warn(
                "high_yield_ratio",
                "f_02/f_u is above 0.923. Also check the net section with f_u/1.3 and the gross section with f_02/1.2.",
            )
    passes(ctx, use, "The member")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium member in tension (GB 50429)",
        version="1.0.0",
        summary=(
            "Strength of an aluminium tension member at its net section by GB 50429-2007, with holes, heat-affected "
            "zones of welds and the force that friction-type bolts take over in front of the holes."
        ),
        keywords=(
            "aluminium tension member",
            "aluminum net section tension",
            "tie aluminium holes weld",
            "铝合金轴心受拉构件",
            "铝合金 净截面强度",
            "铝合金拉杆 强度",
        ),
        inputs=(
            load("axial_force", "Design tension.", "kN", "N"),
            STRENGTH,
            positive("gross_area", "Gross area of the section.", "mm**2", "A"),
            load("hole_area", "Area of the holes in the net section.", "mm**2", "A_h"),
            load("haz_area", "Area of the heat-affected zones in the section; 0 without welds.", "mm**2", "A_haz"),
            positive(
                "haz_factor",
                "Strength factor of the heat-affected zone (A-1201).",
                "1",
                "ρ_haz",
                hard_max=1.0,
                required=False,
            ),
            *BOLTED,
            positive(
                "proof_strength", "0.2 % proof strength, to check the yield ratio.", "MPa", "f_02", required=False
            ),
            positive("tensile_strength", "Tensile strength, to check the yield ratio.", "MPa", "f_u", required=False),
        ),
        outputs=(
            Output("utilization", "Largest stress over the design strength.", "1", "U"),
            Output("resistance", "Largest tension of the member.", "kN", "N_R"),
            Output("net_stress", "Stress in the net section.", "MPa", "σ_n"),
            Output("gross_stress", "Stress in the gross section.", "MPa", "σ_g"),
            Output("effective_net_area", "Effective net area.", "mm**2", "A_en"),
            Output("force_share", "Part of the force in the first net section.", "1", "κ_N", intermediate=True),
        ),
        formulas=(
            "A_en = A − A_h − A_haz·(1 − ρ_haz)",
            "σ_n = κ_N·N/A_en ≤ f, σ_g = N/A ≤ f",
            "κ_N = 1, or 1 − 0.5·n_1/n with friction-type bolts",
            "N_R = f·min(A_en/κ_N, A), U = max(σ_n, σ_g)/f",
        ),
        assumptions=(
            "The force acts in the centroid.",
            "Holes inside a heat-affected zone are taken off in full, on the safe side.",
        ),
        limitations=(GB_NOTE, "Block tearing at the connection and the bolts are checked separately."),
        sources=(
            gb50429(
                "7.1.1 and 7.1.3, with commentary", "Net section, force transfer by friction, limit of the yield ratio."
            ),
        ),
        related=("mechanical/A-1201", "mechanical/A-2105", "mechanical/A-6001"),
        formula=_formula,
    )
)
