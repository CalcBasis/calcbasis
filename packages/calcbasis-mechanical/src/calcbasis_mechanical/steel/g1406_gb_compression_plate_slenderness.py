"""mechanical/G-1406 — GB 50017 width-to-thickness limits of plates in axially compressed members."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1406"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.3.1, expressions (7.3.1-1) to (7.3.1-6), and 7.3.2",
    note="Width-to-thickness limits for solid-web members in axial compression where local buckling is not "
    "allowed: H-section web (25 + 0.5λ)·ε_k and flange (10 + 0.1λ)·ε_k, box wall 40·ε_k, tee web "
    "(15 + 0.2λ)·ε_k hot-rolled or (13 + 0.17λ)·ε_k welded, equal-angle leg 15·ε_k up to λ = 80·ε_k, round "
    "tube D/t = 100·ε_k²; and the amplification √(φ·A·f/N) of clause 7.3.2. The expression for an angle leg "
    "with λ above 80·ε_k, (7.3.1-7), is not legible in the public copy and is not implemented. Method cited; "
    "text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

# element -> (constant, coefficient of λ); the limit is (constant + coefficient·λ)·ε_k
LINEAR = {
    "h_web": (25.0, 0.5),
    "h_flange": (10.0, 0.1),
    "tee_flange": (10.0, 0.1),
    "tee_web_rolled": (15.0, 0.2),
    "tee_web_welded": (13.0, 0.17),
}
ELEMENTS = tuple(LINEAR) + ("box_wall", "equal_angle_leg", "round_tube")


def basic_limit(element: str, slenderness: float | None, eps: float) -> float:
    """Limit of clause 7.3.1 before the amplification of 7.3.2."""
    if element == "box_wall":
        return 40.0 * eps
    if element == "round_tube":
        return 100.0 * eps**2
    if slenderness is None:
        raise CalcError(
            "invalid_value",
            "This plate element needs the member slenderness.",
            hint="Enter member_slenderness.",
        )
    if element == "equal_angle_leg":
        if slenderness > 80.0 * eps:
            raise CalcError(
                "out_of_scope",
                f"The angle slenderness {slenderness:.4g} exceeds 80·ε_k = {80.0 * eps:.4g}; that branch of "
                "clause 7.3.1 is not implemented.",
                hint="Take the limit for this case from expression (7.3.1-7) of the standard.",
            )
        return 15.0 * eps
    constant, slope = LINEAR[element]
    return (constant + slope * min(max(slenderness, 30.0), 100.0)) * eps


def _formula(v, ctx):
    element, lam = v["element"], v["member_slenderness"]
    eps = math.sqrt(235.0 / v["yield_strength"])
    ratio = v["width"] / v["thickness"]
    base = basic_limit(element, lam, eps)
    load_ratio = v["load_ratio"]
    amplification = 1.0 / math.sqrt(load_ratio)
    limit = base * amplification
    if element in LINEAR and lam is not None and not 30.0 <= lam <= 100.0:
        ctx.warn(
            "slenderness_clamped",
            f"The member slenderness {lam:.4g} is outside 30 to 100; the limit uses {min(max(lam, 30.0), 100.0):.0f}.",
        )
    if ratio > limit:
        ctx.warn(
            "limit_exceeded",
            f"The width-to-thickness ratio {ratio:.4g} exceeds the limit {limit:.4g}; stiffen the plate or use the "
            "effective section of clauses 7.3.3 and 7.3.4 (G-2306).",
        )
    return {
        "width_ratio": ratio,
        "basic_limit": base,
        "amplification": amplification,
        "limit": limit,
        "utilization": ratio / limit,
        "steel_grade_factor": eps,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Plate width-to-thickness limits in axial compression (GB 50017)",
        version="1.0.0",
        summary=(
            "Width-to-thickness limit of a plate element of a solid-web member in axial compression where "
            "local buckling is not allowed, GB 50017 clause 7.3.1: H-section web and flange, box wall, tee "
            "web and flange, equal-angle leg and round tube. When the axial force is below the stability "
            "resistance the limit is raised by the factor of clause 7.3.2."
        ),
        keywords=(
            "GB 50017 width-to-thickness limit",
            "local buckling axial compression",
            "column web slenderness limit",
            "flange outstand limit",
            "板件宽厚比限值",
            "轴心受压构件局部稳定",
            "腹板高厚比",
            "翼缘宽厚比",
            "圆管径厚比",
        ),
        inputs=(
            Param(
                "element",
                "Plate element: h_web, h_flange, box_wall, tee_web_rolled, tee_web_welded, tee_flange, "
                "equal_angle_leg or round_tube.",
                kind="choice",
                choices=ELEMENTS,
            ),
            Param(
                "width",
                "Web depth h_0, free flange outstand b, clear width b of a box wall (between wall and stiffener "
                "when stiffened), flat width w of an angle leg (b − 2t for a quick check) or outside diameter D "
                "of a tube.",
                unit="mm",
                symbol="b",
                **_POS,
            ),
            Param("thickness", "Thickness of the plate element or tube wall.", unit="mm", symbol="t", **_POS),
            Param(
                "member_slenderness",
                "The larger slenderness of the member; for an angle, the slenderness about its non-symmetric "
                "principal axis. Not needed for a box wall or a round tube.",
                symbol="λ",
                required=False,
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the steel, for ε_k.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "load_ratio",
                "Axial force divided by the stability resistance, N/(φ·A·f), for the relaxation of clause "
                "7.3.2; 1 gives the basic limit.",
                symbol="N/(φAf)",
                default=1.0,
                default_reason="1 means the member is fully used, which gives the basic limit of clause 7.3.1.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "limit", "Width-to-thickness limit, with the amplification when load_ratio is below 1.", "1", "[b/t]"
            ),
            Output("width_ratio", "Width-to-thickness ratio of the element.", "1", "b/t"),
            Output("utilization", "Ratio divided by its limit; above 1 the element can buckle locally.", "1", "η"),
            Output("basic_limit", "Limit of clause 7.3.1 before amplification.", "1", "[b/t]_0", intermediate=True),
            Output("amplification", "α = √(φ·A·f/N).", "1", "α", intermediate=True),
            Output("steel_grade_factor", "ε_k = √(235/f_y).", "1", "ε_k", intermediate=True),
        ),
        formulas=(
            "ε_k = √(235/f_y); λ taken as not less than 30 and not more than 100",
            "H web: h_0/t_w ≤ (25 + 0.5·λ)·ε_k; H or tee flange: b/t_f ≤ (10 + 0.1·λ)·ε_k",
            "box wall: b/t ≤ 40·ε_k",
            "tee web: h_0/t_w ≤ (15 + 0.2·λ)·ε_k hot-rolled, (13 + 0.17·λ)·ε_k welded",
            "equal-angle leg, λ ≤ 80·ε_k: w/t ≤ 15·ε_k; round tube: D/t ≤ 100·ε_k²",
            "α = √(φ·A·f/N), limit = α·(basic limit)",
        ),
        assumptions=(
            "The limits of 30 and 100 on λ are applied to every expression that contains λ except the angle.",
            "The amplification of clause 7.3.2 is applied to whichever basic limit is used.",
        ),
        limitations=(
            "An equal-angle leg in a member with λ above 80·ε_k is refused: that expression could not be read "
            "in the public copy of the standard.",
            "Unequal angles have no limit in this clause; their check is the flexural-torsional one (G-2304).",
            "Plates beyond the limit may be used with the effective section of clauses 7.3.3 and 7.3.4 (G-2306).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2306", "mechanical/G-2302", "mechanical/G-1405"),
        formula=_formula,
    )
)
