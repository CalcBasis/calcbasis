"""mechanical/J-3303 — t, L and I shaped shear wall of reinforced blocks under axial force and moment (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BAR_GRADES, GROUTED_STRENGTH, SCOPE, gb50003, jgj14, scope_error, wrong

CALC_ID = "mechanical/J-3303"


def _effective_width(v) -> float:
    one_side = v["shape"] == "L"
    limits = [1000.0 * v["height"] / (6.0 if one_side else 3.0), v["flange_width"]]
    limits.append(v["wall_thickness"] + (6.0 if one_side else 12.0) * v["flange_thickness"])
    if v["web_spacing"] is not None:
        limits.append(v["web_spacing"] / (2.0 if one_side else 1.0))
    return max(min(limits), v["wall_thickness"])


def _formula(v, ctx):
    long, thick, stress, flange = v["wall_length"], v["wall_thickness"], v["strength"], v["flange_thickness"]
    force, (fy, limit) = 1000.0 * v["force"], BAR_GRADES[v["grade"]]
    deep, inner = long - v["tension_distance"], v["compression_distance"]
    arm = deep - inner
    if arm <= 0.0:
        raise wrong(CALC_ID, "the bars at both ends overlap.", "Check the distances of the bars from the edges.")
    if v["flange_width"] < thick:
        raise wrong(CALC_ID, "the flange is narrower than the web.", "Give the whole width of the flange.")
    if flange > (0.5 if v["shape"] == "I" else 1.0) * long:
        raise wrong(CALC_ID, "the flange is thicker than the section is long.", "Check flange_thickness.")
    wide = _effective_width(v)
    wing = (wide - thick) * flange
    area = long * thick + wing * (2.0 if v["shape"] == "I" else 1.0)
    centroid = long / 2.0 if v["shape"] == "I" else (long**2 * thick / 2.0 + wing * flange / 2.0) / area
    slender = 1000.0 * v["height"] / long
    added = slender**2 * long / 2200.0 * (1.0 - 0.022 * slender)
    if added < 0.0:
        raise scope_error(
            CALC_ID, "the wall is too slender for the rule of the added eccentricity.", "Use a longer wall."
        )
    pull, push, web = fy * v["tension_bars"], fy * v["compression_bars"], fy * v["distributed_ratio"] * thick
    border = limit * deep

    def block(x: float) -> tuple[float, float]:
        """Force of the masonry in compression, and its moment about the tension bars."""
        inside = min(x, flange)
        total, moment = stress * thick * x, stress * thick * x * (deep - x / 2.0)
        wings = stress * (wide - thick) * inside
        return total + wings, moment + wings * (deep - inside / 2.0)

    def steel(x: float) -> float:
        return fy if x <= border else max(fy * (x / deep - 0.8) / (limit - 0.8), -fy)

    def axial(x: float, brittle: bool) -> float:
        tail = 0.0 if brittle else web * max(deep - 1.5 * x, 0.0)
        return block(x)[0] + push - steel(x) * v["tension_bars"] - tail

    brittle = axial(border, False) < force
    if brittle and axial(long, True) < force:
        raise scope_error(
            CALC_ID,
            "the axial force alone is more than the section can carry.",
            "Use a longer or thicker wall or a higher strength.",
        )
    low, high = (border, long) if brittle else (0.0, border)
    for _ in range(80):
        middle = (low + high) / 2.0
        low, high = (middle, high) if axial(middle, brittle) < force else (low, middle)
    depth = (low + high) / 2.0
    offset, bars = max(1e6 * v["moment"] / force, 0.05 * long), long - centroid - v["tension_distance"]
    outer, mode = offset + added + bars, 3.0 if brittle else 1.0
    if depth < 2.0 * inner and not brittle:
        mode, held = 2.0, pull * arm
        lever = bars - arm
        most, used = held / force - lever, (offset + added + lever) * force / held
        if most > added:  # the force can lie between the bars, where the moment about them says nothing
            used = max(used, offset / (most - added))
    else:
        tail = 0.0 if brittle else web * max(deep - 1.5 * depth, 0.0) ** 2 / 2.0
        held = block(depth)[1] + push * arm - tail
        most, used = held / force - bars, force * outer / held
    if used > 1.0 + 1e-9:
        ctx.warn("overloaded", "The moment is above what the wall carries with this axial force.")
    return {
        "moment_capacity": max(most - added, 0.0) * force / 1e6,
        "utilization": used,
        "effective_width": wide,
        "mode": mode,
        "compression_depth": depth,
        "limit_depth": border,
        "bar_stress": steel(depth),
        "centroid": centroid,
        "bar_eccentricity": outer,
        "added_eccentricity": added,
    }


register(
    Calculation(
        id=CALC_ID,
        name="T, L and I shaped shear wall of reinforced blocks under axial force and moment (GB 50003)",
        version="1.0.1",
        summary="Width of the flange that works with the web, and the moment that a flanged wall of reinforced grouted blocks carries together with its axial force.",
        keywords=(
            "reinforced block masonry",
            "配筋砌块砌体",
            "配筋砌块剪力墙",
            "flanged wall",
            "T section",
            "L section",
            "effective flange width",
            "axial force and moment",
            "T形截面",
            "L形截面",
            "工形截面",
            "翼缘计算宽度",
            "偏心受压",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param(
                "force",
                "Design axial compression in the middle of the flanged section.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Design moment in the plane of the web that presses the flange.",
                unit="kN*m",
                symbol="M",
                hard_min=0.0,
            ),
            Param(
                "shape",
                "T: flange at the pressed end. L: flange to one side at the pressed end. I: the same flange at both ends.",
                kind="choice",
                choices=("T", "L", "I"),
            ),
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
            Param(
                "flange_width",
                "Real width of the flange with the web.",
                unit="mm",
                symbol="b_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_thickness",
                "Thickness of the flange.",
                unit="mm",
                symbol="h_f'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_spacing",
                "Distance between the webs that share the flange. Omit it for a single wall.",
                unit="mm",
                symbol="L_w",
                required=False,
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
                "Area of the main bars at the pressed end. Without ties give 0.",
                unit="mm**2",
                symbol="A_s'",
                hard_min=0.0,
            ),
            Param(
                "distributed_ratio",
                "Area of the vertical bars in the web between the ends over the area of the masonry there.",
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
            Output("effective_width", "Width of the flange that counts.", "mm", "b_f'"),
            Output(
                "mode",
                "1: tension bars yield. 2: they yield, with little depth in compression. 3: the masonry fails first.",
                "1",
                "k_e",
            ),
            Output("compression_depth", "Depth of the masonry in compression.", "mm", "x"),
            Output("limit_depth", "Depth at which both fail together.", "mm", "x_b"),
            Output("bar_stress", "Stress of the tension bars.", "MPa", "σ_s"),
            Output("centroid", "Distance of the middle of the section from the pressed edge.", "mm", "y_c"),
            Output("bar_eccentricity", "Distance of the force from the tension bars.", "mm", "e_N"),
            Output("added_eccentricity", "Eccentricity added for the slenderness.", "mm", "e_a"),
        ),
        formulas=(
            "T, I: b_f' = min(H_0/3, L_w, b + 12·h_f', b_f)",
            "L: b_f' = min(H_0/6, L_w/2, b + 6·h_f', b_f)",
            "N = f_g·C + f_y·A_s' - σ_s·A_s - f_y·ρ_w·b·(h_0 - 1.5·x)",
            "C = b_f'·x for x ≤ h_f', else b·x + (b_f' - b)·h_f'",
            "N·e_N ≤ f_g·S_C + f_y·A_s'·(h_0 - a_s') - f_y·ρ_w·b·(h_0 - 1.5·x)²/2",
            "x > ξ_b·h_0: σ_s = f_y·(x/h_0 - 0.8)/(ξ_b - 0.8), without distributed bars",
            "e_N = M/N + e_a + h - y_c - a_s, x < 2·a_s': moment about the compression bars, u not below M/M_u",
        ),
        assumptions=(
            "The flange is bonded to the web course by course, with reinforced bond beams at most 1.2 m apart (9.2.5).",
            "Plane sections stay plane, and the masonry carries no tension.",
            "The distributed bars count over the length h_0 - 1.5·x, and not at all when the masonry fails first.",
        ),
        limitations=(
            SCOPE,
            "The flange must be at the pressed end. For the moment that pulls the flange, check a rectangular wall with the bars of the flange as tension bars (mechanical/J-3302).",
            "The code writes h/2 for the middle of the section. Here it is the centroid of the web with the flange that counts, which is the same for a rectangle and an I.",
            "JGJ/T 14-2011, 6.2.5, allows only b + 6·h_f' for T and I, and b + 3·h_f' for L. Enter that smaller width as flange_width to follow it.",
            "Not a check for earthquakes.",
        ),
        sources=(
            gb50003("8.2.4, 9.2.4, 9.2.5", "Equations 9.2.5-1 to 9.2.5-4, the limit depths of 9.2.4 and Table 9.2.5."),
            jgj14("6.2.5", "The narrower flange widths of its Table 6.2.5, mentioned as a limit."),
        ),
        related=(
            "mechanical/J-1003",
            "mechanical/J-3301",
            "mechanical/J-3302",
            "mechanical/J-3304",
        ),
        formula=_formula,
    )
)
