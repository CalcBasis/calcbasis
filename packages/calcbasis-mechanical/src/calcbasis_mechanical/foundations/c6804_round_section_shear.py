"""mechanical/C-6804 — Shear in a round concrete pile (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, above_c50, gb50010
from ._gb import jgj94, positive, zero
from ._pile_body import SCOPE

CALC_ID = "mechanical/C-6804"


def _formula(v, ctx):
    if v["axial_load"] > 0.0 and v["tension"] > 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the pile is pressed and pulled at once.", hint="Give axial_load or tension."
        )
    radius = v["diameter"] / 2.0
    width, depth = 1.76 * radius, 1.6 * radius
    fc, ft, _ = CONCRETE[v["concrete"]]
    limit = 0.25 * above_c50(v["concrete"], 1.0, 0.8) * fc * width * depth / 1000.0
    concrete = 1.75 / (min(max(v["shear_span"], 1.5), 3.0) + 1.0) * ft * width * depth / 1000.0
    strength = min(v["tie_strength"], 360.0)
    legs = 2.0 * math.pi * v["tie_diameter"] ** 2 / 4.0
    ties = strength * legs / v["tie_spacing"] * depth / 1000.0
    if v["tension"] > 0.0:
        axial = -0.2 * v["tension"]
        least = 0.36 * ft * width * depth / 1000.0
        if ties < least * (1.0 - 1e-9):
            ctx.warn(
                "weak_ties",
                f"With tension the ties alone must carry {least:.4g} kN (6.3.14). They carry {ties:.4g} kN.",
            )
    else:
        axial = 0.07 * min(v["axial_load"], 0.3 * fc * math.pi * radius**2 / 1000.0)
    capacity = min(max(concrete + ties + axial, ties), limit)
    result = {}
    if v.get("load") is not None:
        shear = v["load"]
        result["utilization"] = use = 100.0 * shear / capacity
        rest = shear - max(concrete + axial, 0.0)
        if shear > limit * (1.0 + 1e-9):
            ctx.warn("section_too_small", f"The section can take at most {limit:.4g} kN, whatever the ties (6.3.1).")
        else:
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn("overloaded", f"The shear is {use:.4g} % of what the pile can take.")
            if v["tension"] > 0.0:
                rest = max(rest, least)
            if rest > 0.0:
                result["spacing_needed"] = strength * legs * depth / (rest * 1000.0)
    return {
        "capacity": capacity,
        **result,
        "section_limit": limit,
        "concrete_part": concrete,
        "tie_part": ties,
        "axial_part": axial,
        "shear_width": width,
        "effective_depth": depth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear in a round concrete pile (GB/T 50010)",
        version="1.0.0",
        summary="Shear that a round reinforced concrete pile can take with its round ties, and the spacing of the ties that it needs, to GB/T 50010, 6.3.15.",
        keywords=(
            "圆桩箍筋间距要多密",
            "圆桩的箍筋",
            "pile shear",
            "round section shear",
            "circular section",
            "ties",
            "spiral",
            "stirrups",
            "lateral load",
            "圆形截面受剪",
            "桩身受剪",
            "圆形箍筋",
            "螺旋箍筋",
            "斜截面受剪",
            "箍筋间距",
            "灌注桩抗剪",
            "GB/T 50010",
        ),
        inputs=(
            positive("diameter", "Diameter of the pile.", "mm", "D"),
            Param("concrete", "Concrete grade.", kind="choice", choices=tuple(CONCRETE), symbol="C"),
            positive("tie_diameter", "Diameter of the round ties or of the spiral.", "mm", "d_v"),
            positive("tie_spacing", "Spacing of the ties along the pile.", "mm", "s_v"),
            positive(
                "tie_strength",
                "Design strength of the ties. At most 360 MPa counts.",
                "MPa",
                "f_yv",
                default=270.0,
                default_reason="HPB300",
            ),
            positive(
                "shear_span",
                "Shear span: moment over shear and effective depth. Values below 1.5 count as 1.5, values above 3 as 3.",
                "1",
                "λ",
                default=1.5,
                default_reason="evenly spread load (6.3.12)",
            ),
            zero("axial_load", "Design compression that acts with the shear.", "kN", "N", "no help from compression"),
            zero("tension", "Design tension that acts with the shear.", "kN", "N_t", "no tension"),
            positive("load", "Design shear, for a check.", "kN", "V", False),
        ),
        outputs=(
            Output("capacity", "Shear that the pile can take.", "kN", "V_R"),
            Output("utilization", "Shear over strength.", "percent", "η"),
            Output("spacing_needed", "Largest spacing of these ties that is enough for the shear.", "mm", "s_max"),
            Output("section_limit", "Upper limit of the section.", "kN", "V_max"),
            Output("concrete_part", "Part of the concrete.", "kN", "V_c"),
            Output("tie_part", "Part of the ties.", "kN", "V_s"),
            Output("axial_part", "Part of the axial load, negative for tension.", "kN", "V_N"),
            Output("shear_width", "Width of the equal rectangle.", "mm", "b"),
            Output("effective_depth", "Effective depth of the equal rectangle.", "mm", "h_0"),
        ),
        formulas=(
            "b = 1.76·r, h_0 = 1.6·r, r = D/2",
            "V_R = min(V_c + V_s + V_N, V_max)",
            "V_c = 1.75/(λ + 1)·f_t·b·h_0, λ from 1.5 to 3",
            "V_s = f_yv·A_sv/s_v·h_0, A_sv = 2·π·d_v²/4",
            "V_N = 0.07·N, N ≤ 0.3·f_c·A; tension: V_N = −0.2·N_t",
            "tension: V_R ≥ V_s, V_s ≥ 0.36·f_t·b·h_0",
            "V_max = 0.25·β_c·f_c·b·h_0",
            "s_max = f_yv·A_sv·h_0/(V − V_c − V_N)",
            "η = V/V_R",
        ),
        assumptions=(
            "At λ = 1.5 the part of the concrete is 0.7·f_t·b·h_0, the value of the code for bending without axial load.",
            "The legs on both sides of the pile count, so the area is twice that of the bar.",
        ),
        limitations=(
            SCOPE,
            "No earthquake. GB/T 50010, chapter 11, then lowers the part of the concrete.",
            "The code also limits the spacing of the ties: JGJ 94, 4.1.1, asks for at most 100 mm over the top five diameters of a pile with a large lateral load.",
            "For pipe piles see C-6806.",
        ),
        sources=(
            gb50010("6.3.15", "Round sections as equal rectangles."),
            gb50010("6.3.1, 6.3.12, 6.3.14", "Limit of the section, and shear with compression and tension."),
            jgj94("5.8.10", "Shear at the head of the pile."),
        ),
        related=(
            "mechanical/C-6803",
            "mechanical/C-6812",
            "mechanical/C-6601",
            "mechanical/C-6806",
        ),
        formula=_formula,
    )
)
