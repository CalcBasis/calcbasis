"""mechanical/G-7205 — GB 50018 design strength including the cold-forming effect (clause 4.2.2, appendix C)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7205"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50018 = Source(
    title="GB 50018-2002, Technical code of cold-formed thin-wall steel structures (冷弯薄壁型钢结构技术规范)",
    publisher="Ministry of Construction of the PRC",
    license_status="method_cited",
    section="4.2.2, 4.2.3, appendix C, expressions (C.0.1-1) and (C.0.1-2)",
    note="f' = [1 + η(12γ − 10)t/l · Σθ_i/(2π)]·f. η = 1.7 for square and rectangular tubes made by high-frequency "
    "welding a round tube and then reshaping it; η = 1.0 for round tubes, tubes formed otherwise and open "
    "sections. γ = f_u/f_y, 1.58 for Q235 and 1.48 for Q345. θ_i is the angle of the i-th corner in radians; l is "
    "the centreline length, A/t or l' + ½Σθ_i(2r_i + t) with l' the total flat width. f' may be used only for "
    "the strength of fully effective members in tension, compression or bending (4.2.2), and not after "
    "annealing, welding or hot-dip galvanizing (4.2.3, replaced in 2022 by GB 55006-2021). Method cited; text "
    "not reproduced. Checked against a public online copy of the text of GB 50018-2002 on 2026-12-20.",
)

GAMMA = {"Q235": 1.58, "Q345": 1.48}
FORMING = {"round_to_square_tube": 1.7, "other": 1.0}


def cold_work_factor(eta: float, gamma: float, t: float, length: float, angle_sum: float) -> float:
    """f'/f by (C.0.1-1); angle_sum Σθ in radians."""
    return 1.0 + eta * (12.0 * gamma - 10.0) * t / length * angle_sum / (2.0 * math.pi)


def _formula(v, ctx):
    f, t = v["design_strength"], v["thickness"]
    eta = FORMING[v["forming"]]
    grade = v["steel_grade"]
    if grade == "other":
        gamma = v.get("strength_ratio")
        if gamma is None:
            raise CalcError(
                "missing_input",
                "For other steels the ratio γ = f_u/f_y is needed.",
                hint="Give strength_ratio, or choose Q235 or Q345.",
            )
    else:
        gamma = GAMMA[grade]
    corners = v["corners"]
    angle = math.radians(v["corner_angle"])
    angle_sum = corners * angle
    area, flat = v.get("area"), v.get("flat_width")
    if area is not None:
        length = area / t
    elif flat is not None:
        r = v.get("inner_radius")
        if r is None:
            raise CalcError(
                "missing_input",
                "With the flat width l', the inner corner radius is needed for (C.0.1-2).",
                hint="Give inner_radius, or give the section area instead.",
            )
        length = flat + 0.5 * angle_sum * (2.0 * r + t)
    else:
        raise CalcError(
            "missing_input",
            "Give either the section area A or the total flat width l' to find the centreline length l.",
            hint="l = A/t, or l = l' + ½Σθ(2r + t).",
        )
    ratio = cold_work_factor(eta, gamma, t, length, angle_sum)
    ctx.warn(
        "full_section_only",
        "f' applies only to the strength of fully effective members, and not after annealing, welding or galvanizing.",
    )
    return {
        "enhanced_strength": ratio * f,
        "enhancement_factor": ratio,
        "centreline_length": length,
        "angle_sum": angle_sum,
        "forming_factor": eta,
        "strength_ratio_used": gamma,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design strength including the cold-forming effect of cold-formed sections (GB 50018 appendix C)",
        version="1.0.0",
        summary=(
            "Raised design strength f' of a cold-formed thin-walled section by GB 50018-2002 appendix C, from the "
            "corner angles, thickness and centreline length, the forming factor η and the ratio γ = f_u/f_y; "
            "usable only for the strength of fully effective members (clause 4.2.2)."
        ),
        keywords=(
            "GB 50018 cold work strength",
            "cold-forming effect design strength",
            "corner strength enhancement",
            "冷弯效应",
            "考虑冷弯效应的强度设计值",
            "冷弯薄壁型钢强度提高",
            "成型方式系数",
        ),
        inputs=(
            Param("design_strength", "Design strength f of the flat steel.", unit="MPa", symbol="f", **_POS),
            Param("thickness", "Thickness t.", unit="mm", symbol="t", **_POS),
            Param(
                "forming",
                "round_to_square_tube: square or rectangular tube reshaped from a high-frequency welded round tube "
                "(η = 1.7); other: round tubes, tubes formed directly and open sections (η = 1.0).",
                kind="choice",
                choices=tuple(FORMING),
            ),
            Param(
                "steel_grade",
                "Q235 (γ = 1.58), Q345 (γ = 1.48) or other (give γ).",
                kind="choice",
                choices=("Q235", "Q345", "other"),
            ),
            Param("strength_ratio", "γ = f_u/f_y for other steels.", symbol="γ", required=False, hard_min=1.0),
            Param("corners", "Number n of corners in the section.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "corner_angle",
                "Angle θ of each corner.",
                unit="deg",
                symbol="θ",
                default=90.0,
                default_reason="Right-angle corners, as in channels, Z-sections and tubes.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=180.0,
            ),
            Param("area", "Section area A, giving l = A/t.", unit="mm**2", symbol="A", required=False, **_POS),
            Param("flat_width", "Total flat width l' of the section.", unit="mm", symbol="l'", required=False, **_POS),
            Param(
                "inner_radius",
                "Inner bend radius r of the corners.",
                unit="mm",
                symbol="r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("enhanced_strength", "Design strength f' including the cold-forming effect.", "MPa", "f'"),
            Output("enhancement_factor", "f'/f.", "1", "f'/f"),
            Output("centreline_length", "Centreline length l.", "mm", "l", intermediate=True),
            Output("angle_sum", "Σθ_i.", "rad", "Σθ", intermediate=True),
            Output("forming_factor", "η.", "1", "η", intermediate=True),
            Output("strength_ratio_used", "γ = f_u/f_y.", "1", "γ", intermediate=True),
        ),
        formulas=(
            "f' = [1 + η(12γ − 10)·t/l·Σθ_i/(2π)]·f (C.0.1-1)",
            "l = A/t, or l = l' + ½Σθ_i(2r_i + t) (C.0.1-2)",
            "η = 1.7 (round-to-square tubes), 1.0 otherwise; γ = 1.58 (Q235), 1.48 (Q345)",
        ),
        assumptions=(
            "All corners have the same angle and inner radius.",
            "f is entered by the user; table 4.2.1 of GB 50018 was replaced in 2022 by GB 55006-2021.",
        ),
        limitations=(
            "Only for the strength checks of fully effective members in tension, compression or bending, not for "
            "stability or members with effective sections.",
            "Not for members annealed, welded or hot-dip galvanized after forming.",
        ),
        sources=(GB_50018,),
        related=("mechanical/G-7002", "mechanical/G-7201"),
        formula=_formula,
    )
)
