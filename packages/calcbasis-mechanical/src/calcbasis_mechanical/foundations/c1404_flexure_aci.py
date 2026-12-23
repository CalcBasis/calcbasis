"""mechanical/C-1404 — Reinforcement of a rectangular section in bending (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import PSI, SCOPE_CODES, YIELD_STRENGTH, aci318, block, check_range, strength_param
from ._gb import positive

CALC_ID = "mechanical/C-1404"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("aci318_95", f, fy, CALC_ID)
    b, h, moment = v["width"], v["height"], v["moment"] * 1e6
    d = h - v["tension_cover"]
    if d <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tension_cover must be below height.",
            hint="It is the distance from the edge to the centre of the bars.",
        )
    rules = block("aci318_95", f, fy)
    nominal = moment / 0.9
    limit = rules.limit * d
    largest = rules.moment(limit, b, d)
    top = v["compression_cover"]
    extra = stress = 0.0
    if nominal <= largest * (1.0 + 1e-12):
        x = rules.solve(nominal, b, d)
        by_moment = rules.stress * rules.depth * b * x / fy
    else:
        x = limit
        if top is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the moment is above {0.9 * largest / 1e6:.4g} kN·m, the most without compression steel.",
                hint="Make the section deeper or wider, use stronger concrete, or give compression_cover to add compression steel.",
            )
        if top >= x:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the compression steel lies below the neutral axis at {x:.4g} mm.",
                hint="Reduce compression_cover or make the section deeper.",
            )
        stress = min(rules.modulus * rules.strain * (x - top) / x, fy)
        net = stress - (rules.stress if top <= rules.depth * x else 0.0)
        if net <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the compression steel is too close to the neutral axis to help.",
                hint="Reduce compression_cover or make the section deeper.",
            )
        extra = (nominal - largest) / (net * (d - top))
        by_moment = (rules.stress * rules.depth * b * x + extra * net) / fy
        ctx.warn(
            "compression_steel",
            "The concrete alone cannot carry the moment. A deeper section is often cheaper than steel on both sides.",
        )
    fy_psi = fy / PSI
    if v["member"] == "slab":
        share = 0.0020 if fy_psi < 59990.0 else max(0.0018 * 60000.0 / fy_psi, 0.0014)
        least = share * b * h
    else:
        least = max(3.0 * math.sqrt(f / PSI), 200.0) / fy_psi * b * d
        least = min(least, by_moment * 4.0 / 3.0)
    if by_moment < least:
        ctx.warn("minimum_steel_governs", "The smallest reinforcement decides, not the moment.")
    steel = max(by_moment, least)
    return {
        "tension_steel": steel,
        "compression_steel": extra,
        "steel_by_moment": by_moment,
        "minimum_steel": least,
        "neutral_axis": x,
        "relative_depth": x / d,
        "limit_depth": rules.limit,
        "singly_moment": 0.9 * largest / 1e6,
        "effective_depth": d,
        "compression_stress": stress,
        "block_depth": rules.depth * x,
        "steel_ratio": 100.0 * steel / (b * d),
        "balanced_ratio": 100.0 * rules.stress * rules.depth * rules.limit / 0.75 / fy,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforcement of a rectangular section in bending (ACI 318-95)",
        version="1.0.0",
        summary="Tension steel of a rectangular section for a factored moment, compression steel if the concrete alone is not enough, the smallest steel area and the largest moment without compression steel.",
        keywords=(
            "bending reinforcement ACI",
            "rebar area for moment ACI 318",
            "flexural design",
            "balanced reinforcement ratio",
            "0.75 rho balanced",
            "minimum steel",
            "美标受弯配筋",
            "受弯配筋 ACI 318",
            "平衡配筋率",
            "最小配筋率",
        ),
        inputs=(
            positive("moment", "Factored bending moment (load factors of 9.2).", "kN*m", "M_u"),
            positive("width", "Width of the section. Take 1000 mm for a strip of a slab.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            positive(
                "tension_cover", "Distance from the tension edge to the centre of the tension steel.", "mm", "a_s"
            ),
            strength_param("the cylinder strength f'c."),
            YIELD_STRENGTH,
            Param(
                "member",
                "Kind of member, for the smallest reinforcement. ACI asks for less in slabs of even thickness (10.5.4).",
                kind="choice",
                choices=("slab", "beam"),
                default="slab",
                default_reason="footings and rafts count as slabs",
            ),
            positive(
                "compression_cover",
                "Distance from the compression edge to the centre of the compression steel. Give it to allow compression steel.",
                "mm",
                "a'_s",
                False,
            ),
        ),
        outputs=(
            Output("tension_steel", "Area of tension steel that is needed.", "mm**2", "A_s"),
            Output(
                "compression_steel",
                "Area of compression steel that is needed; 0 if the concrete is enough.",
                "mm**2",
                "A'_s",
            ),
            Output("steel_by_moment", "Tension steel for the moment alone.", "mm**2", "A_M"),
            Output("minimum_steel", "Smallest area of tension steel.", "mm**2", "A_min"),
            Output("neutral_axis", "Depth of the neutral axis.", "mm", "x"),
            Output("relative_depth", "Depth of the neutral axis over the effective depth.", "1", "ξ"),
            Output(
                "limit_depth", "Largest relative depth of the neutral axis without compression steel.", "1", "ξ_lim"
            ),
            Output("singly_moment", "Largest moment without compression steel.", "kN*m", "M_1"),
            Output("effective_depth", "Distance from the compression edge to the tension steel.", "mm", "d"),
            Output("compression_stress", "Stress of the compression steel.", "MPa", "σ'_s"),
            Output("block_depth", "Depth of the rectangular stress block.", "mm", "a"),
            Output("steel_ratio", "Tension steel over width times effective depth.", "percent", "ρ"),
            Output(
                "balanced_ratio",
                "Steel ratio at which steel and concrete reach their limits together.",
                "percent",
                "ρ_b",
            ),
        ),
        formulas=(
            "d = h − a_s, a = β_1·x, β_1 = 0.85 less 0.05 per 1000 psi above 4000 psi, ≥ 0.65",
            "ξ_lim = 0.75·87000/(87000 + f_yk), with f_yk in psi",
            "M_1 = 0.90·0.85·f_ck·b·a·(d − a/2) at x = ξ_lim·d",
            "A_M = 0.85·f_ck·b·a/f_yk, with M_u = 0.90·A_M·f_yk·(d − a/2)",
            "M_u > M_1: A'_s = (M_u − M_1)/(0.90·(σ'_s − 0.85·f_ck)·(d − a'_s))",
            "A_min slab: 0.0020·b·h below Grade 60, else 0.0018·60000/f_yk·b·h ≥ 0.0014·b·h",
            "A_min beam: max(3·√f_ck, 200)/f_yk·b·d in psi, or 4/3·A_M if less",
        ),
        assumptions=(
            "Plane sections stay plane, concrete carries no tension, and the concrete fails at a strain of 0.003.",
            "The resistance factor is 0.90, and the steel stays below 75 % of the balanced ratio (10.3.3).",
        ),
        limitations=(
            SCOPE_CODES,
            "For the load factors of the 1995 edition. Newer editions use other load factors and strain limits.",
            "One layer of steel on each side; no axial force and no flanges.",
            "Shear, crack width and anchorage need their own checks. Bars in slabs may not be further apart than 3·h or 18 in.",
        ),
        sources=(
            aci318("8.4.3, 9.3.2, 10.2.7, 10.3.2 and 10.3.3", "Bending of a rectangular section."),
            aci318("7.12.2.1 and 10.5.1 to 10.5.4", "Smallest reinforcement."),
        ),
        related=(
            "mechanical/C-1402",
            "mechanical/C-1405",
            "mechanical/C-1407",
        ),
        formula=_formula,
    )
)
