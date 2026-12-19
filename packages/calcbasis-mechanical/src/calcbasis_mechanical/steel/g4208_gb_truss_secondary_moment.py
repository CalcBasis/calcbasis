"""mechanical/G-4208 — GB 50017 truss members with secondary moments from rigid joints."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4208"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.5.2, expressions (8.5.2-1) and (8.5.2-2), Table 8.5.2",
    note="Section strength at the ends of H-section and box truss members with secondary moments from rigid "
    "joints, allowing plastic redistribution: with ε = M·A/(N·W) not more than 0.2, N/A ≤ f; otherwise "
    "N/A + α·M/W_p ≤ β·f, with α and β of 0.85 and 1.15 for an H-section with its web in the truss plane, "
    "0.60 and 1.08 with its web perpendicular to it, and 0.80 and 1.13 for a square box. Method cited; text "
    "not reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

# section -> (α, β)
FACTORS = {
    "h_web_in_plane": (0.85, 1.15),
    "h_web_perpendicular": (0.60, 1.08),
    "square_box": (0.80, 1.13),
}


def secondary_moment_check(section: str, force: float, moment: float, area: float, elastic: float, plastic: float):
    """Return (ε, stress, limit factor on f). Force in N, moment in N·mm."""
    epsilon = moment * area / (force * elastic)
    if epsilon <= 0.2:
        return epsilon, force / area, 1.0
    alpha, beta = FACTORS[section]
    return epsilon, force / area + alpha * moment / plastic, beta


def _formula(v, ctx):
    f = v["design_strength"]
    epsilon, stress, factor = secondary_moment_check(
        v["section"],
        v["axial_force"] * 1e3,
        v["secondary_moment"] * 1e6,
        v["area"],
        v["elastic_modulus_section"],
        v["plastic_modulus_section"],
    )
    out = {
        "moment_ratio": epsilon,
        "stress": stress,
        "stress_limit": factor * f,
        "utilization": stress / (factor * f),
    }
    if epsilon <= 0.2:
        ctx.warn("moment_neglected", "ε ≤ 0.2: the secondary moment is not included in the strength check.")
    if out["utilization"] > 1.0:
        ctx.warn("strength_exceeded", f"The section strength check fails: utilization {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Truss members with secondary moments (GB 50017)",
        version="1.0.0",
        summary=(
            "Section strength at the end of an H-section or box truss member that carries a secondary moment "
            "from joint rigidity, GB 50017 clause 8.5.2: the ratio ε of bending to axial stress, the check "
            "without the moment when ε ≤ 0.2 and the plastic interaction with the factors of Table 8.5.2 "
            "when it is larger."
        ),
        keywords=(
            "GB 50017 secondary moment truss",
            "rigid joint truss member strength",
            "secondary bending stress truss",
            "H-section truss member plastic",
            "桁架次弯矩",
            "承受次弯矩的桁架杆件",
            "刚接桁架杆件强度",
            "节点刚性弯矩",
        ),
        inputs=(
            Param(
                "section",
                "h_web_in_plane (H-section, web in the truss plane), h_web_perpendicular, or square_box.",
                kind="choice",
                choices=tuple(FACTORS),
            ),
            Param(
                "axial_force", "Design axial force in the member, as a positive size.", unit="kN", symbol="N", **_POS
            ),
            Param(
                "secondary_moment",
                "Secondary moment at the joint, as a positive size.",
                unit="kN*m",
                symbol="M",
                hard_min=0.0,
            ),
            Param("area", "Section area.", unit="mm**2", symbol="A", **_POS),
            Param(
                "elastic_modulus_section",
                "Elastic section modulus for the axis of the secondary moment.",
                unit="mm**3",
                symbol="W",
                **_POS,
            ),
            Param(
                "plastic_modulus_section",
                "Plastic section modulus for the same axis.",
                unit="mm**3",
                symbol="W_p",
                **_POS,
            ),
            Param("design_strength", "Design strength f of the steel.", unit="MPa", symbol="f", **_POS),
        ),
        outputs=(
            Output("utilization", "Stress divided by its limit.", "1", "U"),
            Output("moment_ratio", "ε = M·A/(N·W), bending stress over axial stress.", "1", "ε"),
            Output("stress", "N/A, or N/A + α·M/W_p when ε > 0.2.", "MPa", "σ"),
            Output("stress_limit", "f, or β·f when ε > 0.2.", "MPa", "βf"),
        ),
        formulas=(
            "ε = M·A/(N·W)",
            "ε ≤ 0.2: N/A ≤ f",
            "ε > 0.2: N/A + α·M/W_p ≤ β·f",
            "α, β = 0.85, 1.15 (H, web in plane); 0.60, 1.08 (H, web perpendicular); 0.80, 1.13 (square box)",
        ),
        assumptions=("The truss carries joint loads only and its joints act as rigid connections.",),
        limitations=(
            "Applies to tension members and to compression members whose plates meet grade S2 for "
            "beam-columns in Table 3.5.1 (G-1405).",
            "Member stability is checked separately as a beam-column (G-4202, G-4203).",
            "The commentary notes that secondary bending stress should in practice stay within about 20 % of "
            "the primary stress.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4201", "mechanical/G-4202", "mechanical/G-1405"),
        formula=_formula,
    )
)
