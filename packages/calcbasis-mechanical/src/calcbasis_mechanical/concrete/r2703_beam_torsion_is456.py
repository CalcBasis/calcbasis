"""mechanical/R-2703 — Beam with torsion: equivalent shear and moment (IS 456)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    BAR_STRENGTH,
    CUBE_STRENGTH,
    SCOPE_IS,
    bending_steel,
    block,
    check_range,
    is456,
    is_shear,
    is_shear_limit,
    sp16,
)

CALC_ID = "mechanical/R-2703"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("is456", f, fy, CALC_ID)
    b, h, d, turn = v["width"], v["height"], v["effective_depth"], v["torsion"] * 1e6
    if d >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="It ends at the centre of the tension bars.",
        )
    b1, d1, x1, y1 = v["bar_distance_width"], v["bar_distance_height"], v["link_width"], v["link_height"]
    if b1 >= b or d1 >= h or x1 >= b or y1 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars and links must lie inside the section.",
            hint="Give distances between centres of the corner bars, and the sides of the link.",
        )
    shear = v["shear"] * 1e3 + 1.6 * turn / b
    ratio = 100.0 * v["steel_area"] / (b * d)
    stress, own, top = shear / (b * d), is_shear(f, ratio), is_shear_limit(f)
    extra = turn * (1.0 + h / b) / 1.7
    first = v["moment"] * 1e6 + extra
    second = max(extra - v["moment"] * 1e6, 0.0)
    rules = block("is456", f, fy)
    most = rules.moment(rules.limit * d, b, d)
    design = 0.87 * min(v["link_strength"], 415.0)
    least = 0.4 * b / design
    crossed = stress > own
    by_force = (turn / (b1 * d1) + v["shear"] * 1e3 / (2.5 * d1)) / design
    by_stress = max(stress - own, 0.0) * b / design
    needed = max(by_force, by_stress, least) if crossed else least
    short, long = min(x1, y1), max(x1, y1)
    result = {
        "equivalent_shear": shear / 1e3,
        "shear_stress": stress,
        "concrete_stress": own,
        "stress_limit": top,
        "torsion_moment": extra / 1e6,
        "equivalent_moment": first / 1e6,
        "opposite_moment": second / 1e6,
        "limiting_moment": most / 1e6,
        "needed_links": 1e3 * needed,
        "largest_spacing": min(short, (short + long) / 4.0, 300.0),
        "side_steel": 0.001 * b * h if max(b, h) > 450.0 else 0.0,
    }
    floor = 0.85 * b * d / fy
    if first <= most:
        result["needed_steel"] = max(bending_steel("is456", f, fy, first, b, d, CALC_ID), floor)
        result["opposite_steel"] = bending_steel("is456", f, fy, second, b, d, CALC_ID) if second > 0.0 else 0.0
    else:
        ctx.warn(
            "compression_steel_needed",
            "The equivalent moment is above the limiting moment. Use a larger section, or add steel in compression with mechanical/R-2701.",
        )
    if stress > top * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The equivalent shear stress is above the largest one, whatever the links. Use a larger section or stronger concrete.",
        )
    if not crossed:
        ctx.warn(
            "smallest_links_suffice",
            "The equivalent shear stress is below the strength of the concrete, so the smallest links are enough.",
        )
    legs, spacing = v["link_area"], v["link_spacing"]
    if (legs is None) != (spacing is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: your links need link_area and link_spacing.",
            hint="Give both, or leave both out.",
        )
    if legs is not None:
        result["link_utilization"] = 100.0 * needed * spacing / legs
        if needed * spacing > legs * (1.0 + 1e-9):
            ctx.warn("too_few_links", "The links are not enough. Use thicker links or a smaller spacing.")
        if spacing > result["largest_spacing"] * (1.0 + 1e-9):
            ctx.warn("links_too_far_apart", "The links are farther apart than the code allows for torsion.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam with torsion: equivalent shear and moment (IS 456)",
        version="1.0.0",
        summary="Equivalent shear force and bending moment of a beam with torsion, and the long bars and closed links that it needs, to IS 456:2000, clause 41.",
        keywords=(
            "torsion",
            "equivalent shear",
            "equivalent bending moment",
            "closed stirrups",
            "torsion reinforcement",
            "IS 456",
            "印度规范",
            "梁受扭",
            "等效剪力",
            "等效弯矩",
            "抗扭箍筋",
        ),
        inputs=(
            positive("torsion", "Design torsion moment.", "kN*m", "T_u"),
            not_negative("shear", "Design shear force.", "kN", "V_u"),
            not_negative("moment", "Design bending moment.", "kN*m", "M_u"),
            positive("width", "Width of the beam, or of the web.", "mm", "b"),
            positive("height", "Whole depth of the beam.", "mm", "D"),
            positive("effective_depth", "Effective depth of the beam.", "mm", "d"),
            positive(
                "steel_area", "Area of the tension bars, for the shear strength of the concrete.", "mm**2", "A_st"
            ),
            positive(
                "bar_distance_width", "Distance between the centres of the corner bars across the width.", "mm", "b_1"
            ),
            positive(
                "bar_distance_height", "Distance between the centres of the corner bars over the depth.", "mm", "d_1"
            ),
            positive("link_width", "Width of the closed link, between the centres of its legs.", "mm", "x_1"),
            positive("link_height", "Height of the closed link, between the centres of its legs.", "mm", "y_1"),
            CUBE_STRENGTH,
            BAR_STRENGTH,
            Param(
                "link_strength",
                "Characteristic yield strength of the links. At most 415 MPa counts.",
                unit="MPa",
                symbol="f_yv",
                default=415.0,
                default_reason="Fe 415, the most that counts",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "link_area", "Area of the two legs of one closed link, to check your links.", "mm**2", "A_sv", False
            ),
            positive("link_spacing", "Spacing of the links along the beam.", "mm", "s_v", False),
        ),
        outputs=(
            Output("equivalent_shear", "Equivalent shear force.", "kN", "V_e"),
            Output("shear_stress", "Equivalent shear stress.", "MPa", "τ_ve"),
            Output("concrete_stress", "Shear strength of the concrete.", "MPa", "τ_c"),
            Output("stress_limit", "Largest shear stress with any links.", "MPa", "τ_max"),
            Output("torsion_moment", "Bending moment that stands for the torsion.", "kN*m", "M_t"),
            Output("equivalent_moment", "Equivalent moment for the tension bars.", "kN*m", "M_e1"),
            Output(
                "opposite_moment",
                "Equivalent moment for the bars at the other face. Zero if M_t is below M_u.",
                "kN*m",
                "M_e2",
            ),
            Output("limiting_moment", "Largest moment without steel in compression.", "kN*m", "M_lim"),
            Output("needed_steel", "Tension bars that you need.", "mm**2", "A_1"),
            Output("opposite_steel", "Bars that you need at the other face.", "mm**2", "A_2"),
            Output(
                "needed_links", "Area of the two link legs that you need on each metre of beam.", "mm**2/m", "a_req"
            ),
            Output("link_utilization", "Needed links over yours.", "percent", "η"),
            Output("largest_spacing", "Largest spacing of the links.", "mm", "s_max"),
            Output("side_steel", "Bars along both sides together. Zero if no side is above 450 mm.", "mm**2", "A_side"),
        ),
        formulas=(
            "V_e = V_u + 1.6·T_u/b, τ_ve = V_e/(b·d) ≤ τ_max",
            "M_t = T_u·(1 + D/b)/1.7",
            "M_e1 = M_u + M_t",
            "M_e2 = M_t − M_u for M_t > M_u",
            "τ_ve > τ_c: a_req = T_u/(b_1·d_1·0.87·f_yv) + V_u/(2.5·d_1·0.87·f_yv)",
            "a_req ≥ (τ_ve − τ_c)·b/(0.87·f_yv), a_req ≥ 0.4·b/(0.87·f_yv)",
            "τ_ve ≤ τ_c: a_req = 0.4·b/(0.87·f_yv)",
            "f_yv ≤ 415 MPa, η = a_req·s_v/A_sv",
            "s_max = min[x_1, (x_1 + y_1)/4, 300 mm], x_1 is the short side of the link",
            "A_1 = M_e1/[0.87·f_yk·(d − 0.42·x_u)] ≥ 0.85·b·d/f_yk, M_e1 = 0.36·f_ck·b·x_u·(d − 0.42·x_u), A_2 in the same way",
            "M_lim = 0.36·f_ck·b·k·d²·(1 − 0.42·k), k = 0.0035/(0.0055 + 0.87·f_yk/E_s)",
            "A_side = 0.001·b·D if D or b > 450 mm",
            "τ_c is the formula of SP 16 behind Table 19 with p_t = 100·A_st/(b·d)",
        ),
        assumptions=(
            "The other face has its bars at the same effective depth.",
            "The links are closed and stand at right angles to the beam.",
        ),
        limitations=(
            SCOPE_IS,
            "Torsion that only comes from stiff joints, and that the beam does not need for balance, may be left out in the design if its cracking is controlled (41.1).",
            "For a flanged beam the web alone counts, which is on the safe side.",
            "At least one long bar goes in each corner of the links.",
            "The side bars lie at most 300 mm or the web width apart.",
        ),
        sources=(
            is456("41.3", "Equivalent shear force."),
            is456("41.4", "Equivalent moments and closed links."),
            is456("26.5.1.7", "Spacing of the links and bars along the sides."),
            sp16("4.1", "Formula behind the table of the shear strength."),
        ),
        related=(
            "mechanical/R-2702",
            "mechanical/R-2701",
            "mechanical/R-2504",
        ),
        formula=_formula,
    )
)
