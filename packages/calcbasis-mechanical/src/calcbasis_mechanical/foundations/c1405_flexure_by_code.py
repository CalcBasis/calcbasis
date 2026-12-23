"""mechanical/C-1405 — Reinforcement of a rectangular section in bending (Eurocode 2, IS 456, Hong Kong)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import (
    ALPHA_CC,
    SCOPE_CODES,
    YIELD_STRENGTH,
    block,
    check_range,
    code_param,
    en1992,
    hk_concrete,
    is456,
    slab_minimum_steel,
    steel_stress,
    strength_param,
)
from ._gb import positive

CALC_ID = "mechanical/C-1405"


def _formula(v, ctx):
    code, f, fy = v["code"], v["concrete_strength"], v["yield_strength"]
    check_range(code, f, fy, CALC_ID)
    b, h, moment = v["width"], v["height"], v["moment"] * 1e6
    d = h - v["tension_cover"]
    if d <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tension_cover must be below height.",
            hint="It is the distance from the edge to the centre of the bars.",
        )
    rules = block(code, f, fy, v["long_term_factor"])
    if code == "hk2013":
        largest = (0.156 if f <= 45.0 else 0.120 if f <= 70.0 else 0.094) * f * b * d**2
        limit = rules.solve(largest, b, d)
    else:
        limit = rules.limit * d
        largest = rules.moment(limit, b, d)
    top = v["compression_cover"]
    extra = stress = 0.0
    x = rules.solve(min(moment, largest), b, d)
    arm = d - rules.centre * x
    if code == "hk2013":
        arm = min(arm, 0.95 * d)
        x = (d - arm) / rules.centre
    by_moment = min(moment, largest) / (rules.steel * arm)
    if moment > largest * (1.0 + 1e-12):
        x = limit
        if top is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the moment is above {largest / 1e6:.4g} kN·m, the most without compression steel.",
                hint="Make the section deeper or wider, use stronger concrete, or give compression_cover to add compression steel.",
            )
        if top >= x:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the compression steel lies below the neutral axis at {x:.4g} mm.",
                hint="Reduce compression_cover or make the section deeper.",
            )
        stress = steel_stress(code, fy, rules, rules.strain * (x - top) / x)
        net = stress - (rules.stress if code == "en1992" and top <= rules.depth * x else 0.0)
        if net <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the compression steel is too close to the neutral axis to help.",
                hint="Reduce compression_cover or make the section deeper.",
            )
        extra = (moment - largest) / (net * (d - top))
        by_moment += extra * net / rules.steel
        ctx.warn(
            "compression_steel",
            "The concrete alone cannot carry the moment. A deeper section is often cheaper than steel on both sides.",
        )
    if code == "is456" and v["member"] == "beam":
        least = 0.85 / fy * b * d
    else:
        least = slab_minimum_steel(code, f, fy, b, d, h)
    if by_moment < least:
        ctx.warn("minimum_steel_governs", "The smallest reinforcement decides, not the moment.")
    steel = max(by_moment, least)
    if max(steel, extra) > 0.04 * b * h:
        ctx.warn("too_much_steel", "The steel is above 4 % of the section, the most that the code allows outside laps.")
    return {
        "tension_steel": steel,
        "compression_steel": extra,
        "steel_by_moment": by_moment,
        "minimum_steel": least,
        "neutral_axis": x,
        "relative_depth": x / d,
        "limit_depth": limit / d,
        "singly_moment": largest / 1e6,
        "effective_depth": d,
        "compression_stress": stress,
        "lever_arm": arm,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforcement of a rectangular section in bending (Eurocode 2, IS 456, Hong Kong)",
        version="1.0.0",
        summary="Tension steel of a rectangular section for a design moment to three codes, compression steel if the concrete alone is not enough, the smallest steel area and the largest moment without compression steel.",
        keywords=(
            "bending reinforcement Eurocode 2",
            "rebar area for moment",
            "lever arm z",
            "IS 456 Annex G",
            "moment capacity of a concrete section",
            "Hong Kong code beam design",
            "欧标受弯配筋",
            "受弯配筋",
            "抵抗矩",
            "印度标准配筋",
            "香港守则受弯",
        ),
        inputs=(
            code_param(("en1992", "is456", "hk2013")),
            positive("moment", "Design bending moment, with the load factors.", "kN*m", "M"),
            positive("width", "Width of the section. Take 1000 mm for a strip of a slab.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            positive(
                "tension_cover", "Distance from the tension edge to the centre of the tension steel.", "mm", "a_s"
            ),
            strength_param("of cylinders for EN 1992, of cubes for IS 456 and Hong Kong."),
            YIELD_STRENGTH,
            Param(
                "member",
                "Kind of member, for the smallest reinforcement. Only IS 456 makes a difference.",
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
            ALPHA_CC,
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
            Output("lever_arm", "Distance between the pressure of the concrete and the tension steel.", "mm", "z"),
        ),
        formulas=(
            "M ≤ M_1: M = f·b·x·(d − g·x), z = d − g·x, A_M = M/(f_yd·z)",
            "EN 1992: f = η·λ·α_cc·f_ck/1.5, g = λ/2, f_yd = f_yk/1.15, ξ_lim = 0.448 up to C50",
            "IS 456: f = 0.36·f_ck, g = 0.42, f_yd = 0.87·f_yk, ξ_lim = 0.0035/(0.0055 + f_yd/E_s)",
            "Hong Kong: f = 0.45·f_ck·k, g = k/2, k = 0.9, 0.8 or 0.72, z ≤ 0.95·d, M_1 = K'·f_ck·b·d²",
            "M > M_1: A'_s = (M − M_1)/(σ'_s·(d − a'_s)), A_M = M_1/(f_yd·z) + A'_s·σ'_s/f_yd",
            "A_min: EN 1992 max(0.26·f_ctm/f_yk, 0.0013)·b·d; Hong Kong 0.0013 or 0.0024·α_min·b·h",
            "A_min IS 456: 0.0012 or 0.0015·b·h for slabs, 0.85/f_yk·b·d for beams",
        ),
        assumptions=(
            "Plane sections stay plane, and concrete carries no tension.",
            "For EN 1992 the stress of the concrete is taken off the compression steel. IS 456 and Hong Kong do not ask for it.",
            "IS 456, Annex G, rounds the factor 0.42·0.87/0.36 to 1. The exact value is used here, which gives up to 1 % more steel.",
            "EN 1992: no redistribution of moments, and the recommended values of 5.5.",
        ),
        limitations=(
            SCOPE_CODES,
            "One layer of steel on each side; no axial force and no flanges.",
            "Hong Kong and IS 456: no redistribution of moments above 10 % or by 37.1.1.",
            "Shear, crack width and anchorage need their own checks.",
        ),
        sources=(
            en1992("3.1.7, 5.5, 6.1 and 9.2.1.1", "Bending and smallest reinforcement."),
            is456("38.1, Annex G, 26.5.1.1 and 26.5.2.1", "Bending and smallest reinforcement."),
            hk_concrete("6.1.2.4, 9.2.1.1 and 9.3.1.1", "Bending and smallest reinforcement."),
        ),
        related=(
            "mechanical/C-1402",
            "mechanical/C-1404",
            "mechanical/C-1407",
        ),
        formula=_formula,
    )
)
