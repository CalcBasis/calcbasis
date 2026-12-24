"""mechanical/C-7009 — Cap beam below a masonry wall on piles (JGJ 94)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb import jgj94, positive

CALC_ID = "mechanical/C-7009"
SCOPE = "Follows JGJ 94-2008. GB 55003-2021 overrides it where the two differ; regional codes may set other values."


def _formula(v, ctx):
    clear, thick = v["clear_span"], v["wall_thickness"] / 1000.0
    span = 1.05 * clear
    inertia = v["beam_width"] / 1000.0 * (v["beam_height"] / 1000.0) ** 3 / 12.0
    stiffness = (v["concrete_modulus"] * inertia / (v["masonry_modulus"] / 1000.0 * thick)) ** (1.0 / 3.0)
    q = v["line_load"]
    result = {}
    for name, factor in (("inner", 3.14), ("end", 2.4)):
        half = factor * stiffness
        if half >= span:
            top, below, peak = q * span**2 / 12.0, q * span**2 / 24.0, q
        else:
            peak = q * span / half
            top = peak * half**2 / 12.0 * (2.0 - half / span)
            if half < span / 2.0:
                below = peak * half**3 / (12.0 * span)
            else:
                below = (
                    peak
                    / 12.0
                    * (span * (6.0 * half - 3.0 * span + 0.5 * span**2 / half) - half**2 * (4.0 - half / span))
                )
        result |= {
            f"support_moment_{name}": top,
            f"span_moment_{name}": below,
            f"pressure_length_{name}": half,
            f"peak_load_{name}": peak,
        }
    peak = max(result["peak_load_inner"], result["peak_load_end"])
    result = {
        "support_moment": max(result["support_moment_inner"], result["support_moment_end"]),
        "span_moment": max(result["span_moment_inner"], result["span_moment_end"]),
        "shear": q * span / 2.0,
        "masonry_pressure": peak / thick / 1000.0,
        "design_span": span,
        "plain_beam_moment": q * span**2 / 12.0,
        **result,
    }
    if v["masonry_strength"] is not None:
        use = 100.0 * result["masonry_pressure"] / v["masonry_strength"]
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "masonry_overloaded",
                f"The wall above the piles is pressed with {use:.4g} % of its strength: use a higher beam, stronger masonry or a thicker wall.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Cap beam below a masonry wall on piles (JGJ 94)",
        version="1.0.0",
        summary="Moments, shear and masonry pressure of a continuous cap beam on piles below a brick wall, as an upside-down beam on the elastic wall, to JGJ 94-2008, Appendix G.",
        keywords=(
            "cap beam",
            "grade beam on piles",
            "masonry wall on piles",
            "wall beam",
            "inverted elastic foundation beam",
            "arch action",
            "承台梁",
            "墙下条形承台梁",
            "桩基承台梁",
            "砌体墙下承台",
            "倒置弹性地基梁",
            "JGJ 94 附录 G",
        ),
        inputs=(
            positive("line_load", "Design load of the wall on the beam, with the weight of both.", "kN/m", "q"),
            positive("clear_span", "Clear distance between two piles.", "m", "L"),
            positive("beam_width", "Width of the beam.", "mm", "b"),
            positive("beam_height", "Height of the beam.", "mm", "h"),
            positive("concrete_modulus", "Elastic modulus of the concrete of the beam.", "GPa", "E_n"),
            positive("wall_thickness", "Thickness of the wall.", "mm", "b_k"),
            positive("masonry_modulus", "Elastic modulus of the masonry.", "MPa", "E_k"),
            positive(
                "masonry_strength",
                "Compression strength of the masonry, with the rise for local pressure if your code allows it.",
                "MPa",
                "f_m",
                False,
            ),
        ),
        outputs=(
            Output("support_moment", "Largest moment over a pile per beam, tension at the top.", "kN*m", "M_s"),
            Output("span_moment", "Largest moment between the piles, tension at the bottom.", "kN*m", "M_m"),
            Output("shear", "Largest shear beside a pile.", "kN", "V"),
            Output("masonry_pressure", "Largest pressure in the wall above a pile.", "MPa", "σ_k"),
            Output("utilization", "This pressure over the strength.", "percent", "η"),
            Output("design_span", "Span for the calculation.", "m", "L_c"),
            Output("plain_beam_moment", "Moment over a pile if the wall did not help.", "kN*m", "M_0"),
            Output("support_moment_inner", "Moment over a pile, inner spans.", "kN*m", "M_s1"),
            Output("span_moment_inner", "Moment between the piles, inner spans.", "kN*m", "M_m1"),
            Output(
                "pressure_length_inner", "Length over which the wall presses beside a pile, inner spans.", "m", "a_01"
            ),
            Output("peak_load_inner", "Largest line load at the pile, inner spans.", "kN/m", "p_01"),
            Output("support_moment_end", "Moment over a pile, end spans.", "kN*m", "M_s2"),
            Output("span_moment_end", "Moment between the piles, end spans.", "kN*m", "M_m2"),
            Output("pressure_length_end", "Length over which the wall presses, end spans.", "m", "a_02"),
            Output("peak_load_end", "Largest line load at the pile, end spans.", "kN/m", "p_02"),
        ),
        formulas=(
            "L_c = 1.05·L, I = b·h³/12",
            "a_0 = 3.14·(E_n·I/(E_k·b_k))^(1/3) inner spans, 2.4 for end spans",
            "p_0 = q·L_c/a_0",
            "a_0 < L_c: M_s = p_0·a_0²/12·(2 − a_0/L_c)",
            "a_0 < L_c/2: M_m = p_0·a_0³/(12·L_c)",
            "L_c/2 ≤ a_0 < L_c: M_m = p_0/12·(L_c·(6·a_0 − 3·L_c + 0.5·L_c²/a_0) − a_0²·(4 − a_0/L_c))",
            "a_0 ≥ L_c: M_s = q·L_c²/12, M_m = q·L_c²/24",
            "V = q·L_c/2, σ_k = p_0/b_k",
        ),
        assumptions=(
            "The wall has no openings above the beam and is at least as high as the span is long.",
            "The beam runs over at least six equal spans.",
            "The wall presses with a triangle beside each pile.",
        ),
        limitations=(
            SCOPE,
            "The code compares a_0 with the spacing in a figure that is hard to read in the copy. Here L_c is used, so the results have no jump.",
            "With doors or windows above, or with fewer than six spans, use the real beam. Where the masonry above an opening is lower than the opening is wide, the beam carries the load alone.",
            "Size the bars and links with GB/T 50010 (mechanical/C-1403 and C-1406).",
            "For a cap beam below columns use a beam on springs (mechanical/C-5004).",
        ),
        sources=(jgj94("5.9.5 and Appendix G", "Cap beam below a wall as an upside-down beam on an elastic ground."),),
        related=(
            "mechanical/C-7001",
            "mechanical/C-7008",
            "mechanical/C-5004",
            "mechanical/C-7105",
        ),
        formula=_formula,
    )
)
