"""mechanical/G-2301 — cross-section strength of an axially compressed member, GB 50017 clause 7.1.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2301"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.1.2 (with 7.1.1)",
    note="Section strength of an axially compressed member: gross-section check N/A ≤ f, and for members with "
    "unfilled holes a net-section check N/A_n ≤ 0.7·f_u at the holes. Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-18.",
)


def _formula(v, ctx):
    force, area, f = v["axial_force"], v["area"], v["design_strength"]
    a_net, fu = v["net_area"], v["ultimate_strength"]
    if (a_net is None) != (fu is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: net_area and ultimate_strength go together for the net-section check at unfilled "
            "holes; one was given without the other.",
            hint="Give both for a member with unfilled holes, or neither.",
        )
    if a_net is not None and a_net > area:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the net area ({a_net:g} mm²) is larger than the gross "
            f"area ({area:g} mm²). No result is returned.",
            hint="net_area is the gross area less the unfilled holes.",
        )
    stress = force * 1000.0 / area
    out = {"gross_stress": stress, "gross_utilization": stress / f, "utilization": stress / f}
    if a_net is not None:
        net_stress = force * 1000.0 / a_net
        out["net_stress"] = net_stress
        out["net_utilization"] = net_stress / (0.7 * fu)
        out["utilization"] = max(out["gross_utilization"], out["net_utilization"])
    if out["utilization"] > 1.0:
        ctx.warn(
            "strength_exceeded",
            f"The section strength is exceeded: utilization {out['utilization']:.2f}.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Axial compression strength of the cross-section (GB 50017)",
        version="1.0.0",
        summary=(
            "Cross-section strength check of an axially compressed steel member by GB 50017 clause 7.1.2: the "
            "stress on the gross section N/A against the design strength f, and, where the member has holes "
            "that are not filled by bolts, the stress on the net section N/A_n against 0.7·f_u. Holes filled by "
            "bolts or rivets transmit compression and need no net-section check. Overall stability (clause "
            "7.2.1) is a separate check and usually governs."
        ),
        keywords=(
            "GB 50017",
            "axial compression strength",
            "section strength",
            "gross section",
            "net section",
            "unfilled holes",
            "国标",
            "轴心受压",
            "轴心受压强度",
            "截面强度",
            "毛截面",
            "净截面",
            "虚孔",
        ),
        inputs=(
            Param(
                "axial_force",
                "Design axial compression N (load combination with partial factors).",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area", "Gross cross-sectional area.", unit="mm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "design_strength",
                "Design strength f of the steel in compression for the grade and thickness, for example 215 MPa "
                "for Q235 and 305 MPa for Q355 up to 16 mm. No default: it depends on the steel.",
                unit="MPa",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=150.0,
                soft_max=500.0,
                range_reason="Design strengths of the grades in GB 50017 (Q235 to Q460) lie in this range.",
            ),
            Param(
                "net_area",
                "Net area A_n at a section with unfilled holes. Optional: leave it out when there are no holes "
                "or every hole is filled by a bolt or rivet.",
                unit="mm**2",
                symbol="A_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ultimate_strength",
                "Minimum tensile strength f_u of the steel, for example 370 MPa for Q235 and 470 MPa for Q355. "
                "Needed with net_area.",
                unit="MPa",
                symbol="f_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Larger of the gross-section and net-section ratios.", "1"),
            Output("gross_stress", "Stress on the gross section N/A.", "MPa", "σ"),
            Output("gross_utilization", "σ/f.", "1"),
            Output("net_stress", "Stress on the net section N/A_n (when net_area is given).", "MPa", "σ_n"),
            Output("net_utilization", "σ_n/(0.7·f_u) (when net_area is given).", "1"),
        ),
        formulas=(
            "σ = N/A ≤ f",
            "σ_n = N/A_n ≤ 0.7·f_u   (sections with unfilled holes)",
        ),
        assumptions=(
            "Every plate of the cross-section is connected directly at the ends and splices, so the whole "
            "section carries the force.",
        ),
        limitations=(
            "Strength of the cross-section only: overall stability (7.2.1) and local stability (7.3) are separate checks.",
            "Members connected through part of the section need the effective net section factor of clause 7.1.3.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2302", "mechanical/G-2003", "mechanical/G-2201"),
        formula=_formula,
    )
)
