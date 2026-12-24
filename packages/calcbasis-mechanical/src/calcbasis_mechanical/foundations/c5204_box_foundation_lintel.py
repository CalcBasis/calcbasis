"""mechanical/C-5204 — Lintels above and below a wall opening in a box foundation (JGJ 6)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import jgj6, not_negative, positive

CALC_ID = "mechanical/C-5204"
SCOPE = "Follows JGJ 6-2011, 6.3.12 and 6.3.13."


def _formula(v, ctx):
    wide, span, shear = v["wall_thickness"], v["opening_width"], v["wall_shear"]
    tall, deep = v["upper_height"], v["lower_height"]
    first, second = v["upper_width"] or wide, v["lower_width"] or wide
    area = first * tall, second * deep
    stiff = first * tall**3, second * deep**3
    share = 0.5 * (area[0] / sum(area) + stiff[0] / sum(stiff))
    up = share * shear + v["upper_load"] * span / 2.0
    down = (1.0 - share) * shear + v["lower_load"] * span / 2.0
    result = {
        "upper_share": 100.0 * share,
        "upper_shear": up,
        "lower_shear": down,
        "upper_moment": share * shear * span / 2.0 + v["upper_load"] * span**2 / 12.0,
        "lower_moment": (1.0 - share) * shear * span / 2.0 + v["lower_load"] * span**2 / 12.0,
    }
    cover = v["bar_distance"]
    if cover >= min(tall, deep):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bar_distance must be smaller than the lintels.",
            hint="Distance from the edge to the middle of the bars.",
        )

    def factor(height, width):
        return 0.25 - 0.05 * (min(max(height / width, 4.0), 6.0) - 4.0) / 2.0

    top = first * (tall - cover)
    bottom = second * (deep - cover)
    if v["slab_thickness"] is not None:
        if v["slab_thickness"] <= cover:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: slab_thickness must be larger than bar_distance.",
                hint="Thickness of the base slab.",
            )
        flat = v["slab_thickness"] - cover
        bottom = max(bottom, (second + 2.0 * flat) * flat)
    strength = 1000.0 * v["concrete_strength"]
    limits = factor(tall, first) * strength * top, factor(deep, second) * strength * bottom
    uses = 100.0 * up / limits[0], 100.0 * down / limits[1]
    result |= {
        "upper_limit": limits[0],
        "lower_limit": limits[1],
        "upper_utilization": uses[0],
        "lower_utilization": uses[1],
    }
    if max(uses) > 100.0 * (1.0 + 1e-9):
        ctx.warn("lintel_too_small", f"The section of a lintel is too small: {max(uses):.4g} % of the largest shear.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lintels above and below a wall opening in a box foundation (JGJ 6)",
        version="1.0.0",
        summary="Shear, moment and least section of the two lintels at a door opening in a wall of a box foundation, to JGJ 6-2011, 6.3.12 and 6.3.13.",
        keywords=(
            "箱基墙上开门洞",
            "door in a box foundation wall",
            "box foundation",
            "lintel",
            "coupling beam",
            "door opening",
            "wall opening",
            "shear",
            "basement wall",
            "箱形基础",
            "过梁",
            "洞口",
            "上过梁",
            "下过梁",
            "门洞",
            "墙体开洞",
            "受剪截面",
            "JGJ 6",
        ),
        inputs=(
            positive(
                "wall_shear",
                "Shear in the middle of the opening from the bending of the whole box, design value.",
                "kN",
                "V",
            ),
            positive("opening_width", "Clear width of the opening.", "m", "l"),
            positive("wall_thickness", "Thickness of the wall.", "m", "b"),
            positive("upper_height", "Height of the upper lintel.", "m", "h_1"),
            positive("lower_height", "Height of the lower lintel.", "m", "h_2"),
            positive("upper_width", "Width of the upper lintel. Left out, the wall thickness.", "m", "b_1", False),
            positive("lower_width", "Width of the lower lintel. Left out, the wall thickness.", "m", "b_2", False),
            not_negative("upper_load", "Even load on the upper lintel, design value.", "kN/m", "q_1"),
            not_negative("lower_load", "Even load on the lower lintel, design value.", "kN/m", "q_2"),
            positive("concrete_strength", "Design compressive strength of the concrete.", "MPa", "f_c"),
            positive(
                "bar_distance",
                "Distance from the edge to the middle of the bars.",
                "m",
                "a_s",
                default=0.07,
                default_reason="70 mm fits 50 mm cover with large bars",
            ),
            positive(
                "slab_thickness",
                "Thickness of the base slab, to count a strip of it with the lower lintel.",
                "m",
                "h_s",
                False,
            ),
        ),
        outputs=(
            Output("upper_share", "Share of the shear for the upper lintel.", "percent", "μ"),
            Output("upper_shear", "Shear in the upper lintel.", "kN", "V_1"),
            Output("lower_shear", "Shear in the lower lintel.", "kN", "V_2"),
            Output("upper_moment", "Moment at the ends of the upper lintel.", "kN*m", "M_1"),
            Output("lower_moment", "Moment at the ends of the lower lintel.", "kN*m", "M_2"),
            Output("upper_limit", "Largest shear for the section of the upper lintel.", "kN", "V_max1"),
            Output("lower_limit", "Largest shear for the section of the lower lintel.", "kN", "V_max2"),
            Output("upper_utilization", "Shear over the largest shear, upper lintel.", "percent", "η_1"),
            Output("lower_utilization", "Shear over the largest shear, lower lintel.", "percent", "η_2"),
        ),
        formulas=(
            "μ = 0.5·(b_1·h_1/(b_1·h_1 + b_2·h_2) + b_1·h_1³/(b_1·h_1³ + b_2·h_2³))",
            "V_1 = μ·V + q_1·l/2",
            "V_2 = (1 − μ)·V + q_2·l/2",
            "M_1 = μ·V·l/2 + q_1·l²/12",
            "M_2 = (1 − μ)·V·l/2 + q_2·l²/12",
            "V_max = 0.25·f_c·A (h/b ≤ 4), 0.20·f_c·A (h/b ≥ 6)",
        ),
        assumptions=(
            "The lintels are fixed at both ends and bend with a point of zero moment in the middle.",
            "Between height ratios of 4 and 6 the factor runs in a straight line.",
            "The lower lintel may count a strip of the base slab, 45 degrees to each side.",
        ),
        limitations=(
            SCOPE,
            "The readable text prints both cases of the shear limit with ≥. The first is read as h/b ≤ 4.",
            "The bars for moment and shear, and the extra steel at the corners of the opening, are a separate step (C-5203, GB/T 50010).",
        ),
        sources=(
            jgj6("6.3.12", "Shear limit of the lintel sections."),
            jgj6("6.3.13", "Moments and shears of the lintels."),
        ),
        related=(
            "mechanical/C-5201",
            "mechanical/C-5301",
        ),
        formula=_formula,
    )
)
