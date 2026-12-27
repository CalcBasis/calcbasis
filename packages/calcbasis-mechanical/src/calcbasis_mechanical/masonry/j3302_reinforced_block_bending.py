"""mechanical/J-3302 — reinforced block shear wall under axial force and moment (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BAR_GRADES, GROUTED_STRENGTH, SCOPE, gb50003, scope_error, wrong

CALC_ID = "mechanical/J-3302"


def _formula(v, ctx):
    long, thick, stress = v["wall_length"], v["wall_thickness"], v["strength"]
    force = 1000.0 * v["force"]
    fy, limit = BAR_GRADES[v["grade"]]
    deep, inner = long - v["tension_distance"], v["compression_distance"]
    arm = deep - inner
    if arm <= 0.0:
        raise wrong(CALC_ID, "the bars at both ends overlap.", "Check the distances of the bars from the edges.")
    pull, push = fy * v["tension_bars"], fy * v["compression_bars"]
    web = fy * v["distributed_ratio"] * thick
    slender = 1000.0 * v["height"] / long
    added = slender**2 * long / 2200.0 * (1.0 - 0.022 * slender)
    if added < 0.0:
        raise scope_error(
            CALC_ID, "the wall is too slender for the rule of the added eccentricity.", "Use a longer wall."
        )
    offset = max(1e6 * v["moment"] / force, 0.05 * long)
    outer = offset + added + long / 2.0 - v["tension_distance"]
    depth = (force - push + pull + web * deep) / (stress * thick + 1.5 * web)
    if 1.5 * depth > deep:
        depth = (force - push + pull) / (stress * thick)
    steel, mode = fy, 1.0
    if depth > limit * deep:
        slope = fy / (limit - 0.8)
        depth = (force - push - 0.8 * slope * v["tension_bars"]) / (stress * thick - slope * v["tension_bars"] / deep)
        steel, mode = max(slope * (depth / deep - 0.8), -fy), 3.0
        if steel == -fy:
            depth = (force - push - pull) / (stress * thick)
        if depth > long:
            raise scope_error(
                CALC_ID,
                "the axial force alone is more than the section can carry.",
                "Use a longer or thicker wall or a higher strength.",
            )
    if depth < 2.0 * inner:
        mode = 2.0 if mode == 1.0 else mode
    if mode == 2.0:
        lever = long / 2.0 - inner - added
        most = pull * arm / force + lever
        inside = offset - lever
        used = inside * force / (pull * arm)
        if most > 0.0:  # the force can lie between the bars, where the moment about them says nothing
            used = max(used, offset / most)
    else:
        tail = web * max(deep - 1.5 * depth, 0.0) ** 2 / 2.0 if mode == 1.0 else 0.0
        held = stress * thick * depth * (deep - depth / 2.0) + push * arm - tail
        most = held / force - added - long / 2.0 + v["tension_distance"]
        used = force * outer / held
    out = {
        "moment_capacity": max(most, 0.0) * force / 1e6,
        "utilization": used,
        "mode": mode,
        "compression_depth": depth,
        "limit_depth": limit * deep,
        "bar_stress": steel,
        "bar_eccentricity": outer,
        "added_eccentricity": added,
    }
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The moment is above what the wall carries with this axial force.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced block shear wall under axial force and moment (GB 50003)",
        version="1.0.1",
        summary="Moment that a rectangular wall of reinforced grouted blocks carries in its own plane together with its axial force, with end bars and distributed vertical bars.",
        keywords=(
            "reinforced block masonry",
            "shear wall",
            "axial force and moment",
            "eccentric compression",
            "配筋砌块剪力墙",
            "偏心受压",
            "大偏心",
            "小偏心",
            "正截面承载力",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param("force", "Design axial compression.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param("moment", "Design moment in the plane of the wall.", unit="kN*m", symbol="M", hard_min=0.0),
            Param(
                "wall_length",
                "Length h of the wall section, along the force of wind or earthquake.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness b of the wall.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GROUTED_STRENGTH,
            Param(
                "height",
                "Effective height, usually the height of the storey.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "grade",
                "Grade of the vertical bars.",
                kind="choice",
                choices=("HPB300", "HRB400"),
                required=False,
                default="HRB400",
                default_reason="usual grade",
            ),
            Param(
                "tension_bars",
                "Area of the main bars at the end in tension.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compression_bars",
                "Area of the main bars at the end in compression. Without ties give 0.",
                unit="mm**2",
                symbol="A_s'",
                hard_min=0.0,
            ),
            Param(
                "distributed_ratio",
                "Area of the vertical bars between the ends over the area of the masonry there.",
                symbol="ρ_w",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
                hard_max=0.05,
            ),
            Param(
                "tension_distance",
                "Distance from the middle of the tension bars to the edge.",
                unit="mm",
                symbol="a_s",
                required=False,
                default=300.0,
                default_reason="bars in three cavities at the end",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compression_distance",
                "Distance from the middle of the compression bars to the edge.",
                unit="mm",
                symbol="a_s'",
                required=False,
                default=300.0,
                default_reason="bars in three cavities at the end",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("moment_capacity", "Moment that the wall carries with this axial force.", "kN*m", "M_u"),
            Output("utilization", "Moment of the axial force about the bars over what the section carries.", "1", "u"),
            Output(
                "mode",
                "1: tension bars yield. 2: they yield, with little depth in compression. 3: the masonry fails first.",
                "1",
                "k_e",
            ),
            Output("compression_depth", "Depth of the masonry in compression.", "mm", "x"),
            Output("limit_depth", "Depth at which both fail together.", "mm", "x_b"),
            Output("bar_stress", "Stress of the tension bars.", "MPa", "σ_s"),
            Output("bar_eccentricity", "Distance of the force from the tension bars.", "mm", "e_N"),
            Output("added_eccentricity", "Eccentricity added for the slenderness.", "mm", "e_a"),
        ),
        formulas=(
            "N = f_g·b·x + f_y·A_s' − σ_s·A_s − f_y·ρ_w·b·(h_0 − 1.5·x)",
            "N·e_N ≤ f_g·b·x·(h_0 − x/2) + f_y·A_s'·(h_0 − a_s') − f_y·ρ_w·b·(h_0 − 1.5·x)²/2",
            "x ≤ ξ_b·h_0: σ_s = f_y; x > ξ_b·h_0: σ_s = f_y·(x/h_0 − 0.8)/(ξ_b − 0.8), without distributed bars",
            "x < 2·a_s': N·e_N' ≤ f_y·A_s·(h_0 − a_s'), u not below N·e/M_u",
            "e_N = e + e_a + h/2 − a_s, e_N' = e + e_a − h/2 + a_s', e = M/N ≥ 0.05·h",
            "e_a = β²·h/2200·(1 − 0.022·β), β = H_0/h; ξ_b = 0.57 (HPB300), 0.52 (HRB400)",
        ),
        assumptions=(
            "Plane sections stay plane, and the masonry carries no tension.",
            "The distributed bars count from the tension bars over the length h_0 − 1.5·x, as the code allows, and not at all when the masonry fails first.",
            "The compression bars are held by ties or horizontal bars.",
        ),
        limitations=(
            SCOPE,
            "For rectangular walls. Flanges (GB 50003, 9.2.5) are not covered.",
            "Buckling across the thickness is a check of its own, as plain masonry with f_g (mechanical/J-2001).",
            "Not a check for earthquakes, which need factors and boundary members of their own.",
        ),
        sources=(
            gb50003(
                "8.2.4, 9.2.1, 9.2.4",
                "Eq. 9.2.4-1 to 9.2.4-6, the limit depths of 9.2.4, and the eccentricities of 8.2.4.",
            ),
        ),
        related=(
            "mechanical/J-1003",
            "mechanical/J-3301",
            "mechanical/J-3304",
        ),
        formula=_formula,
    )
)
