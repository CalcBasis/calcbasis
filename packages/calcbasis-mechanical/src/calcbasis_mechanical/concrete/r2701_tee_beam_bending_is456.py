"""mechanical/R-2701 — T-beam in bending (IS 456)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    BAR_STRENGTH,
    CUBE_STRENGTH,
    SCOPE_IS,
    TEE_WIDTHS,
    beam_section,
    block,
    check_range,
    is456,
    steel_stress,
)

CALC_ID = "mechanical/R-2701"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("is456", f, fy, CALC_ID)
    s = beam_section(v, CALC_ID)
    if s.top > 0.0 and fy > 250.0 and s.top_cover <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: compression_cover must be above zero.",
            hint="It goes from the edge to the centre of the bars.",
        )
    rules, wings = block("is456", f, fy), s.flange - s.web
    limit = rules.limit * s.depth

    def flange_depth(x):
        return min(x, s.thickness) if x <= s.thickness else min(0.15 * x + 0.65 * s.thickness, s.thickness)

    def concrete(x):
        """Force in N and moment about the tension bars in N·mm of the pressed concrete."""
        if x <= s.thickness:
            force = 0.36 * f * s.flange * x
            return force, force * (s.depth - 0.42 * x)
        web, y = 0.36 * f * s.web * x, flange_depth(x)
        side = 0.45 * f * wings * y
        return web + side, web * (s.depth - 0.42 * x) + side * (s.depth - y / 2.0)

    def bars(x):
        """Stress of the compression bars."""
        return steel_stress("is456", fy, rules, 0.0035 * (x - s.top_cover) / x) if x > s.top_cover else 0.0

    pull = rules.steel * s.steel
    low, high = 1e-9 * s.depth, limit
    full = concrete(limit)[0] + s.top * bars(limit)
    if pull < full:
        for _ in range(100):
            x = (low + high) / 2.0
            if concrete(x)[0] + s.top * bars(x) < pull:
                low = x
            else:
                high = x
    x = high
    if pull > full * (1.0 + 1e-9):
        ctx.warn(
            "too_much_tension_steel",
            "The section has more tension steel than it can use before the concrete crushes. The strength counts only the usable part. Add compression steel or a larger section.",
        )
    strength = concrete(x)[1] + s.top * bars(x) * (s.depth - s.top_cover)
    most = concrete(limit)[1]
    least, largest = 0.85 * s.web * s.depth / fy, 0.04 * s.web * s.height
    result = {
        "moment_strength": strength / 1e6,
        "neutral_axis": x,
        "neutral_axis_ratio": x / s.depth,
        "ratio_limit": rules.limit,
        "limiting_moment": most / 1e6,
        "minimum_steel": least,
        "maximum_steel": largest,
        "side_steel": 0.001 * s.web * s.height if s.height > 750.0 else 0.0,
    }
    if s.top > 0.0:
        result["compression_stress"] = bars(x)
    if s.steel < least * (1.0 - 1e-9):
        ctx.warn("steel_below_minimum", "The tension steel is below the smallest amount.")
    if max(s.steel, s.top) > largest * (1.0 + 1e-9):
        ctx.warn("steel_above_maximum", "The steel is above 4 % of the web section.")
    if v["moment"] is not None:
        wanted = v["moment"] * 1e6
        result["utilization"] = 100.0 * wanted / strength
        if wanted > strength * (1.0 + 1e-9):
            ctx.warn("too_weak", "The moment is above the strength of the beam.")
        if wanted <= most:
            low, high = 0.0, limit
            for _ in range(100):
                x = (low + high) / 2.0
                if x > 0.0 and concrete(x)[1] < wanted:
                    low = x
                else:
                    high = x
            result["needed_steel"] = max(concrete(high)[0] / rules.steel, least)
            result["needed_top_steel"] = 0.0
        elif s.top_cover > 0.0 and bars(limit) > 0.0:
            force = (wanted - most) / (s.depth - s.top_cover)
            result["needed_steel"] = (concrete(limit)[0] + force) / rules.steel
            result["needed_top_steel"] = force / bars(limit)
        else:
            ctx.warn(
                "compression_steel_needed",
                "The moment is above the limiting moment, so the beam needs steel in compression. Give compression_cover to get its area.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="T-beam in bending (IS 456)",
        version="1.0.0",
        summary="Moment strength of a rectangular or T-shaped beam with or without steel in compression, the steel for a moment, and the limits for the steel, to IS 456:2000, Annex G.",
        keywords=(
            "T-beam",
            "flanged beam",
            "doubly reinforced beam",
            "moment of resistance",
            "limiting moment",
            "IS 456",
            "minimum reinforcement",
            "side face reinforcement",
            "印度规范",
            "T形梁受弯",
            "双筋梁",
            "极限弯矩",
        ),
        inputs=(
            positive("width", "Width of the web, or of a rectangular beam.", "mm", "b_w"),
            positive("height", "Whole depth of the beam.", "mm", "D"),
            positive("effective_depth", "Distance from the pressed edge to the centre of the tension bars.", "mm", "d"),
            *TEE_WIDTHS,
            positive("steel_area", "Area of the tension bars.", "mm**2", "A_st"),
            zero("compression_steel", "Area of the bars in compression.", "mm**2", "A_sc", "no steel in compression"),
            positive(
                "compression_cover",
                "Distance from the pressed edge to the centre of the compression bars.",
                "mm",
                "d_2",
                False,
            ),
            CUBE_STRENGTH,
            BAR_STRENGTH,
            not_negative("moment", "Design moment, to check the beam and get the steel.", "kN*m", "M_u", False),
        ),
        outputs=(
            Output("moment_strength", "Moment strength with your steel.", "kN*m", "M_R"),
            Output("utilization", "Moment over strength.", "percent", "η"),
            Output("neutral_axis", "Depth of the neutral axis.", "mm", "x_u"),
            Output("neutral_axis_ratio", "This depth over the effective depth.", "1", "k_u"),
            Output("ratio_limit", "Largest value of this ratio.", "1", "k_max"),
            Output("limiting_moment", "Largest moment without steel in compression.", "kN*m", "M_lim"),
            Output("compression_stress", "Stress of the compression bars.", "MPa", "f_sc"),
            Output("needed_steel", "Tension steel that the moment needs, not below the minimum.", "mm**2", "A_1"),
            Output("needed_top_steel", "Compression steel that the moment needs.", "mm**2", "A_2"),
            Output("minimum_steel", "Smallest tension steel.", "mm**2", "A_min"),
            Output("maximum_steel", "Largest steel at each face.", "mm**2", "A_max"),
            Output(
                "side_steel", "Steel along both sides of the web together. Zero up to 750 mm depth.", "mm**2", "A_side"
            ),
        ),
        formulas=(
            "x_u ≤ h_f: C = 0.36·f_ck·b_f·x_u, M_c = C·(d − 0.42·x_u)",
            "x_u > h_f: C = 0.36·f_ck·b_w·x_u + 0.45·f_ck·(b_f − b_w)·y_f",
            "x_u > h_f: M_c = 0.36·f_ck·b_w·x_u·(d − 0.42·x_u) + 0.45·f_ck·(b_f − b_w)·y_f·(d − y_f/2)",
            "y_f = min(0.15·x_u + 0.65·h_f, h_f)",
            "C + A_sc·f_sc = 0.87·f_yk·A_st, x_u ≤ k_max·d",
            "M_R = M_c + A_sc·f_sc·(d − d_2), k_u = x_u/d, η = M_u/M_R",
            "f_sc follows Figure 23 of the code at the strain 0.0035·(x_u − d_2)/x_u",
            "k_max = 0.0035/(0.0055 + 0.87·f_yk/E_s), E_s = 200000 MPa",
            "M_lim is M_c at x_u = k_max·d",
            "M_u > M_lim: A_2 = (M_u − M_lim)/[f_sc·(d − d_2)], A_1 = [C + A_2·f_sc]/(0.87·f_yk)",
            "A_min = 0.85·b_w·d/f_yk, A_max = 0.04·b_w·D",
            "D > 750 mm: A_side = 0.001·b_w·D",
        ),
        assumptions=(
            "The flange is in compression. For a moment that presses the web side, enter a rectangle.",
            "The bars of the tension side yield, because the neutral axis stays below its limit.",
        ),
        limitations=(
            SCOPE_IS,
            "The code gives the T-beam without steel in compression. Here that steel adds in the same way as in a rectangle.",
            "The concrete that the compression bars replace is not taken off, as in Annex G.",
            "The code rounds the largest neutral axis ratio to 0.53, 0.48 and 0.46 for Fe 250, Fe 415 and Fe 500.",
            "The side steel uses the whole depth as the web, which is on the safe side. Its bars lie at most 300 mm or the web width apart.",
            "For the effective width of the flange see mechanical/R-1410. For a rectangle by several codes see mechanical/C-1405.",
        ),
        sources=(
            is456("Annex G", "Moment strength of rectangular and flanged sections."),
            is456("38.1", "Assumptions, stress block and largest neutral axis depth."),
            is456("26.5.1.1, 26.5.1.3", "Smallest, largest and side face steel."),
        ),
        related=(
            "mechanical/C-1405",
            "mechanical/R-1410",
            "mechanical/R-2702",
            "mechanical/R-2704",
        ),
        formula=_formula,
    )
)
