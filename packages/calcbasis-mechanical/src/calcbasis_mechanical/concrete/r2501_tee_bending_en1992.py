"""mechanical/R-2501 — Tension steel of a T-beam in bending (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    CYLINDER,
    ES,
    SCOPE_EN,
    block,
    check_range,
    en1992,
    en_mean_tension,
)

CALC_ID = "mechanical/R-2501"


def _formula(v, ctx):
    f, fy, b, flange, thick = (
        v["concrete_strength"],
        v["yield_strength"],
        v["width"],
        v["flange_width"],
        v["flange_thickness"],
    )
    check_range("en1992", f, fy, CALC_ID)
    h, moment, top = v["height"], v["moment"] * 1e6, v["compression_cover"]
    d = h - v["tension_cover"]
    if d <= thick:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars must lie below the flange.",
            hint="Check height, tension_cover and flange_thickness, all in the same unit.",
        )
    if flange < b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: flange_width must be at least width.",
            hint="It is the whole effective width with the web.",
        )
    rules = block("en1992", f, fy, v["long_term_factor"])

    def push(y):
        """Force and moment about the bars for a stress block of depth y."""
        wings = (flange - b) * min(y, thick)
        return rules.stress * (b * y + wings), rules.stress * (
            b * y * (d - y / 2.0) + wings * (d - min(y, thick) / 2.0)
        )

    deepest = rules.depth * rules.limit * d
    largest = push(deepest)[1]
    extra = stress = 0.0
    if moment > largest * (1.0 + 1e-12):
        x = rules.limit * d
        if top is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the moment is above {largest / 1e6:.4g} kN·m, the most without compression steel.",
                hint="Make the beam deeper, use stronger concrete, or give compression_cover to add compression steel.",
            )
        stress = min(ES * rules.strain * (x - top) / x, rules.steel)
        net = stress - (rules.stress if top <= rules.depth * x else 0.0)
        if net <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the compression steel lies too close to the neutral axis at {x:.4g} mm.",
                hint="Reduce compression_cover or make the beam deeper.",
            )
        extra = (moment - largest) / (net * (d - top))
        force = push(deepest)[0] + extra * net
        y = deepest
        ctx.warn(
            "compression_steel",
            "The concrete alone cannot carry the moment. A deeper beam is often cheaper than steel on both sides.",
        )
    else:
        low, high = 0.0, deepest
        for _ in range(200):
            y = (low + high) / 2.0
            low, high = (y, high) if push(y)[1] < moment else (low, y)
        force = push(y)[0]
    by_moment = force / rules.steel
    least = max(0.26 * en_mean_tension(f) / fy, 0.0013) * b * d
    if by_moment < least:
        ctx.warn("minimum_steel_governs", "The smallest reinforcement decides, not the moment.")
    steel, most = max(by_moment, least), 0.04 * (b * h + (flange - b) * thick)
    if max(steel, extra) > most:
        ctx.warn("too_much_steel", "The steel is above 4 % of the section, the most that the code allows outside laps.")
    result = {
        "tension_steel": steel,
        "steel_by_moment": by_moment,
        "minimum_steel": least,
        "maximum_steel": most,
        "neutral_axis": y / rules.depth,
        "neutral_axis_limit": rules.limit * d,
        "block_depth": y,
        "largest_moment": largest / 1e6,
        "flange_moment": push(min(thick, deepest))[1] / 1e6,
        "compression_steel": extra,
    }
    if extra > 0.0:
        result["compression_stress"] = stress
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tension steel of a T-beam in bending (EN 1992-1-1)",
        version="1.0.0",
        summary="Bending steel of a T-beam or L-beam with the flange in compression, with compression steel if needed, to EN 1992-1-1, 6.1.",
        keywords=(
            "T-beam",
            "L-beam",
            "flanged beam",
            "bending reinforcement",
            "flexure",
            "ultimate moment",
            "EN 1992",
            "Eurocode 2",
            "欧标T形梁",
            "T形截面受弯",
            "欧标受弯配筋",
        ),
        inputs=(
            positive("moment", "Design moment that presses on the flange.", "kN*m", "M_Ed"),
            positive("width", "Width of the web, or of a rectangular section.", "mm", "b_w"),
            positive("flange_width", "Effective width of the flange, with the web.", "mm", "b_f"),
            positive("flange_thickness", "Thickness of the flange.", "mm", "h_f"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("tension_cover", "Distance from the edge in tension to the centre of the bars.", "mm", "a_s"),
            positive(
                "compression_cover",
                "Distance from the compressed edge to the centre of the compression bars. Give it to allow compression steel.",
                "mm",
                "d_2",
                False,
            ),
            CYLINDER,
            BAR_STRENGTH,
            ALPHA_CC,
        ),
        outputs=(
            Output("tension_steel", "Tension steel to provide.", "mm**2", "A_s"),
            Output("steel_by_moment", "Tension steel for the moment alone.", "mm**2", "A_sM"),
            Output("minimum_steel", "Smallest tension steel.", "mm**2", "A_min"),
            Output("maximum_steel", "Largest steel outside laps.", "mm**2", "A_max"),
            Output("compression_steel", "Compression steel.", "mm**2", "A_s2"),
            Output("compression_stress", "Stress of the compression steel.", "MPa", "σ_s2"),
            Output("neutral_axis", "Depth of the neutral axis.", "mm", "x"),
            Output("neutral_axis_limit", "Deepest neutral axis without redistribution of moments.", "mm", "x_lim"),
            Output("block_depth", "Depth of the stress block.", "mm", "y"),
            Output("largest_moment", "Largest moment without compression steel.", "kN*m", "M_lim"),
            Output(
                "flange_moment",
                "Moment at which the stress block fills the flange. Below it the beam works like a rectangle of width b_f.",
                "kN*m",
                "M_f",
            ),
        ),
        formulas=(
            "y = λ·x, σ_c = η·f_cd, f_cd = α_cc·f_ck/1.5, f_yd = f_yk/1.15",
            "d = h − a_s, t = min(y, h_f)",
            "M_Ed = σ_c·[b_w·y·(d − y/2) + (b_f − b_w)·t·(d − t/2)]",
            "A_sM = σ_c·[b_w·y + (b_f − b_w)·t]/f_yd",
            "λ = 0.8, η = 1.0 for f_ck ≤ 50 MPa; λ = 0.8 − (f_ck − 50)/400, η = 1.0 − (f_ck − 50)/200 above",
            "x_lim = 0.448·d for f_ck ≤ 50 MPa, from k_1 to k_4 of 5.5 without redistribution",
            "M_Ed > M_lim: A_s2 = (M_Ed − M_lim)/[(σ_s2 − σ_c)·(d − d_2)], σ_s2 = min[E_s·ε_cu3·(x_lim − d_2)/x_lim, f_yd]",
            "A_min = max(0.26·f_ctm/f_yk, 0.0013)·b_w·d",
            "A_max = 0.04·A_c",
        ),
        assumptions=(
            "Plane sections stay plane, and the concrete takes no tension.",
            "The bars yield. The limit of the neutral axis makes sure of this.",
            "The partial factors are 1.5 for concrete and 1.15 for steel.",
        ),
        limitations=(
            SCOPE_EN,
            "The flange is in compression. For a moment that pulls on the flange, use mechanical/C-1405 with the width of the web.",
            "The effective width of the flange is an input. It follows from 5.3.2.1.",
            "The joint of flange and web also needs bars across it, see mechanical/R-2504.",
        ),
        sources=(
            en1992("3.1.7", "Rectangular stress block."),
            en1992("5.5", "Limit of the neutral axis without redistribution."),
            en1992("6.1", "Bending."),
            en1992("9.2.1.1", "Smallest and largest steel."),
        ),
        related=(
            "mechanical/C-1405",
            "mechanical/R-2504",
            "mechanical/R-2506",
            "mechanical/R-2001",
        ),
        formula=_formula,
    )
)
