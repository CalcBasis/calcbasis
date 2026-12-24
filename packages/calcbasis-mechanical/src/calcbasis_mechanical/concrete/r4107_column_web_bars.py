"""mechanical/R-4107 — Column with bars spread along its web (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    cube,
    gb50010,
    limit_depth,
    need_together,
    stress_block,
)
from ._column import extra_eccentricity, solve

CALC_ID = "mechanical/R-4107"


def _formula(v, ctx):
    b, h, near, far = v["width"], v["height"], v["cover"], v["cover"]
    h0 = h - far
    fc, fy, fyw = CONCRETE[v["concrete"]][0], STEEL[v["steel"]][1], STEEL[v["web_steel"]][1]
    alpha, beta = stress_block(v["concrete"])
    crush = 0.0033 - max(cube(v["concrete"]) - 50.0, 0.0) * 1e-5
    limit = limit_depth(v["concrete"], v["steel"])
    wide, thick = b, 0.0
    if need_together(
        CALC_ID, "Enter both for an I-section.", flange_width=v["flange_width"], flange_thickness=v["flange_thickness"]
    ):
        wide, thick = v["flange_width"], v["flange_thickness"]
        if wide < b or 2.0 * thick >= h:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the flanges do not fit this section.",
                hint="flange_width is at least width, and two flanges are thinner than height.",
            )
    if 2.0 * near >= limit * h0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bars lie too deep in the section.",
            hint="Reduce cover or make the section higher.",
        )
    zone = h0 - near
    omega = zone / h0
    side, web = v["side_bars"], v["web_bars"]
    modulus = STEEL[v["steel"]][2]

    def block(x):
        x = min(x, h)
        parts = [(b, 0.0, x), (wide - b, 0.0, min(x, thick)), (wide - b, h - thick, max(x, h - thick))]
        push = sum(w * (hi - lo) for w, lo, hi in parts)
        return alpha * fc * push, alpha * fc * sum(w * (hi - lo) * (h0 - (lo + hi) / 2.0) for w, lo, hi in parts)

    def far_stress(x):
        if x <= limit * h0:
            return fy
        return max(modulus * crush * (beta * h0 / x - 1.0), -fy)

    def total(x, top):
        ratio = min(x / h0, beta)
        push, turn = block(x)
        axial = (1.0 + (ratio - beta) / (0.5 * beta * omega)) * fyw * web
        bend = (0.5 - ((ratio - beta) / (beta * omega)) ** 2) * fyw * web * zone
        return push + fy * top - far_stress(x) * side + axial, turn + fy * top * zone + bend

    force = v["force"] * 1000.0
    pull = modulus * crush
    last = max(beta * h0 * pull / (pull - fy), h)
    top = side
    if force > total(last, side)[0] * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the force alone is above the strength of {total(last, side)[0] / 1000.0:.4g} kN.",
            hint="Use a larger section, stronger concrete or more bars.",
        )
    low = 2.0 * near
    if force < total(low, side)[0]:
        # the bars near the force do not yield, so they are left out
        top, low = 0.0, beta * near
        if force < total(low, 0.0)[0]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the force is too small for this rule.",
                hint="Below about "
                + f"{max(total(low, 0.0)[0], 0.0) / 1000.0:.4g} kN use a calculation for bending, such as R-2001.",
            )
        ctx.warn(
            "near_bars_left_out",
            "The stress block is so shallow that the bars near the force may not yield. They are left out, which is on the safe side.",
        )
    x = solve(lambda depth: total(depth, top)[0] - force, low, last)
    turn = total(x, top)[1]
    start = turn / force - h / 2.0 + far
    extra = extra_eccentricity(h)
    strength = max(force * (start - extra), 0.0) / 1e6
    result = {
        "moment_strength": strength,
        "block_depth": min(x, h),
        "limit_depth": limit * h0,
        "start_eccentricity": start,
        "extra_eccentricity": extra,
        "web_force": (1.0 + (min(x / h0, beta) - beta) / (0.5 * beta * omega)) * fyw * web / 1000.0,
        "far_stress": far_stress(x),
        "large_eccentricity": 1.0 if x <= limit * h0 else 0.0,
    }
    if v["moment"] is not None:
        if strength <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: with this force the section carries no moment beyond the extra eccentricity.",
                hint="Use a larger section or more bars.",
            )
        result["utilization"] = 100.0 * v["moment"] / strength
        if v["moment"] > strength * (1.0 + 1e-9):
            ctx.warn("overloaded", "The moment is above the strength together with this force.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Column with bars spread along its web (GB/T 50010)",
        version="1.0.0",
        summary="Strength of a rectangular or I-shaped column under axial force and bending that also has bars spread evenly along its web, to GB/T 50010, 6.2.19.",
        keywords=(
            "web bars",
            "distributed reinforcement",
            "column",
            "wall-like column",
            "I-section",
            "eccentric compression",
            "GB 50010",
            "沿腹部均匀配筋",
            "偏心受压",
            "I形截面",
            "腹部纵筋",
            "正截面承载力",
        ),
        inputs=(
            positive("force", "Design axial compression.", "kN", "N"),
            positive("moment", "Design moment with its second-order effects.", "kN*m", "M", False),
            positive("width", "Width of the section, or thickness of the web.", "mm", "b"),
            positive("height", "Height of the section in the plane of bending.", "mm", "h"),
            positive("flange_width", "Width of both flanges of an I-section.", "mm", "b_f", False),
            positive("flange_thickness", "Thickness of one flange.", "mm", "h_f", False),
            positive(
                "cover",
                "Distance from the edge to the centre of the bars at this side, the same at both sides.",
                "mm",
                "a_s",
            ),
            CONCRETE_GRADE,
            BARS,
            positive("side_bars", "Area of the bars at one side. The other side has the same.", "mm**2", "A_s"),
            Param(
                "web_steel",
                "Grade of the bars along the web.",
                kind="choice",
                choices=("HPB300", "HRB400", "HRB500"),
                default="HRB400",
                default_reason="the usual grade",
            ),
            positive("web_bars", "Area of all bars spread along the web, at least 4 at each face.", "mm**2", "A_sw"),
        ),
        outputs=(
            Output("moment_strength", "Largest moment together with the force.", "kN*m", "M_u"),
            Output("utilization", "Moment over the strength.", "percent", "η"),
            Output("block_depth", "Depth of the stress block.", "mm", "x"),
            Output("limit_depth", "Depth up to which the far bars yield.", "mm", "x_b"),
            Output("large_eccentricity", "1 if the far bars yield in tension, else 0.", "1", "k_e"),
            Output("web_force", "Force of the web bars, compression positive.", "kN", "N_sw"),
            Output("far_stress", "Stress of the far bars, tension positive.", "MPa", "σ_s"),
            Output("start_eccentricity", "Eccentricity at failure with the extra part.", "mm", "e_i"),
            Output("extra_eccentricity", "Extra eccentricity.", "mm", "e_a"),
        ),
        formulas=(
            "N = α_1·f_c·(ξ·b·h_0 + (b_f − b)·h_f) + f_y·A_s − σ_s·A_s + N_sw, ξ = x/h_0, h_0 = h − a_s",
            "N·e = α_1·f_c·(ξ·(1 − 0.5·ξ)·b·h_0² + (b_f − b)·h_f·(h_0 − h_f/2)) + f_y·A_s·(h_0 − a_s) + M_sw",
            "N_sw = (1 + (ξ − β_1)/(0.5·β_1·ω))·f_yw·A_sw, ω = h_sw/h_0, h_sw = h_0 − a_s",
            "M_sw = (0.5 − ((ξ − β_1)/(β_1·ω))²)·f_yw·A_sw·h_sw, ξ ≤ β_1 in both",
            "σ_s = f_y for x ≤ x_b, else E_s·ε_cu·(β_1·h_0/x − 1) ≥ −f_y",
            "e_i = e − h/2 + a_s, e_a = max(20 mm, h/30)",
            "M_u = N·(e_i − e_a)",
            "η = M/M_u",
        ),
        assumptions=(
            "Plane sections stay plane, and concrete carries no tension.",
            "A flange counts only as far as the stress block reaches.",
        ),
        limitations=(
            SCOPE,
            "For at least 4 web bars at each face, spread evenly between the bars at the two sides.",
            "The moment must already hold the second-order effects of R-4101 and R-4102.",
            "Bending out of this plane and the bars across the section need their own checks.",
        ),
        sources=(
            gb50010("6.2.19", "Section with bars spread along the web."),
            gb50010("6.2.17 and 6.2.18", "Stress of the far bars, eccentricity and flanges."),
        ),
        related=(
            "mechanical/R-4105",
            "mechanical/R-4104",
            "mechanical/R-5001",
        ),
        formula=_formula,
    )
)
