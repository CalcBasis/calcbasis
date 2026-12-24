"""mechanical/R-2602 — Shear strength of a beam with stirrups (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._aci import (
    FC,
    FY_TIE,
    INCH,
    PSI,
    SCOPE_CODES,
    SHEAR,
    WEIGHT,
    WEIGHTS,
    aci318,
    check_depth,
    check_range,
    root_stress,
    tie_yield,
)
from ._beam import (
    need_together,
)
from ._prestress import signed

CALC_ID = "mechanical/R-2602"


def _formula(v, ctx):
    f, d, h, web = v["concrete_strength"], v["effective_depth"], v["height"], v["width"]
    check_range("aci318_95", f, None, CALC_ID)
    check_depth(d, h, CALC_ID)
    root = root_stress(f)
    light = WEIGHTS[v["concrete_weight"]]
    gross = web * h if v["gross_area"] is None else v["gross_area"]
    if gross < web * d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: gross_area must be at least width times effective_depth.",
            hint="It is the whole area of the section with its flanges.",
        )
    push = v["axial_force"] * 1000.0
    force = v["shear_force"] * 1000.0
    if v["method"] == "simple":
        stress = 0.0 if push < 0.0 else 2.0 * (1.0 + push / gross / PSI / 2000.0) * root * light
    elif push < 0.0:
        stress = 2.0 * max(1.0 + push / gross / PSI / 500.0, 0.0) * root * light
    else:
        if not need_together(
            CALC_ID,
            "The detailed method needs moment and bending_steel.",
            moment=v["moment"],
            bending_steel=v["bending_steel"],
        ):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the detailed method needs moment and bending_steel.",
                hint="Give both, or choose method simple.",
            )
        bending = v["moment"] * 1e6
        ratio = v["bending_steel"] / (web * d)
        cap = 3.5 * root * light * math.sqrt(1.0 + push / gross / PSI / 500.0)
        if push > 0.0:
            bending -= push * (4.0 * h - d) / 8.0
            share = force * d / bending if bending > 0.0 else None
        else:
            share = min(force * d / bending, 1.0)
        stress = cap if share is None else min(1.9 * root * light + 2500.0 * PSI * ratio * share, cap)
    concrete = stress * web * d
    result = {"concrete_strength_part": SHEAR * concrete / 1000.0}
    area, spacing = v["stirrup_area"], v["stirrup_spacing"]
    fy = tie_yield(v["tie_strength"])
    steel = 0.0
    if need_together(
        CALC_ID,
        "Give stirrup_area and stirrup_spacing together, or leave both out.",
        stirrup_area=area,
        stirrup_spacing=spacing,
    ):
        angle = math.radians(v["stirrup_angle"])
        steel = area * fy * (math.sin(angle) + math.cos(angle)) * d / spacing
        most = 8.0 * root * light * web * d
        if steel > most * (1.0 + 1e-9):
            steel = most
            ctx.warn(
                "stirrups_capped", "The stirrups are stronger than 8·√f'c·b_w·d. Only this part counts (11.5.6.8)."
            )
        limit = min(d / 2.0 * (1.0 + 1.0 / math.tan(angle)), 24.0 * INCH)
        if steel > 4.0 * root * light * web * d * (1.0 + 1e-9):
            limit /= 2.0
        result["largest_spacing"] = limit
        if spacing > limit * (1.0 + 1e-9):
            ctx.warn(
                "spacing_too_large",
                f"The spacing is above {limit:.4g} mm, so some cracks may miss the stirrups (11.5.4).",
            )
    total = SHEAR * (concrete + steel)
    if total <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with this axial tension the concrete carries no shear and there are no stirrups.",
            hint="Give stirrup_area and stirrup_spacing.",
        )
    least = 50.0 * PSI * web / fy
    result |= {
        "utilization": 100.0 * force / total,
        "design_strength": total / 1000.0,
        "stirrup_strength_part": SHEAR * steel / 1000.0,
        "least_stirrups": 1000.0 * least,
        "needed_stirrups": 1000.0 * max(force / SHEAR - concrete, 0.0) / (fy * d),
        "concrete_stress": stress,
        "largest_force": SHEAR * (concrete + 8.0 * root * light * web * d) / 1000.0,
    }
    if force > total * (1.0 + 1e-9):
        ctx.warn("shear_too_high", f"The shear force uses {result['utilization']:.4g} % of the design strength.")
    if force > SHEAR * concrete / 2.0 * (1.0 + 1e-9) and v["exempt"] == "no":
        given = 0.0 if area is None or spacing is None else area / spacing
        if given < least * (1.0 - 1e-9):
            ctx.warn(
                "too_few_stirrups",
                "The shear force is above half of the concrete part, so the least stirrups of 11.5.5 are needed.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of a beam with stirrups (ACI 318-95)",
        version="1.0.0",
        summary="Design shear force of a reinforced concrete beam with vertical or inclined stirrups, by the short or the detailed formula for the concrete, with axial force, spacing and least steel, to ACI 318-95, 11.1 to 11.5.",
        keywords=(
            "shear",
            "stirrups",
            "shear strength",
            "web reinforcement",
            "stirrup spacing",
            "minimum stirrups",
            "axial force",
            "lightweight concrete",
            "ACI 318",
            "箍筋受剪",
            "美标梁受剪",
            "受剪承载力",
            "箍筋间距",
            "最小配箍",
        ),
        inputs=(
            positive(
                "shear_force",
                "Factored shear force at the section. At a support, take it at the distance d from the face (11.1.3.1).",
                "kN",
                "V_u",
            ),
            positive("width", "Width of the web.", "mm", "b_w"),
            positive("height", "Height of the section.", "mm", "h"),
            positive("effective_depth", "Effective depth.", "mm", "d"),
            FC,
            WEIGHT,
            positive("stirrup_area", "Area of all legs of one stirrup.", "mm**2", "A_v", False),
            positive("stirrup_spacing", "Spacing of the stirrups along the beam.", "mm", "s", False),
            FY_TIE,
            Param(
                "stirrup_angle",
                "Angle between the stirrups and the axis of the beam.",
                unit="deg",
                symbol="α",
                default=90.0,
                default_reason="vertical stirrups",
                hard_min=45.0,
                hard_max=90.0,
            ),
            Param(
                "method",
                "simple: the concrete part from the strength only. detailed: with the moment and the bending steel, or with the axial tension.",
                kind="choice",
                choices=("simple", "detailed"),
                default="simple",
                default_reason="safe and short",
            ),
            positive("moment", "detailed: factored moment at the same section.", "kN*m", "M_u", False),
            positive("bending_steel", "detailed: area of the tension bars.", "mm**2", "A_s", False),
            signed(
                "axial_force",
                "Factored axial force together with the shear force. Compression is positive.",
                "kN",
                "N_u",
                0.0,
                "no axial force",
            ),
            positive(
                "gross_area",
                "Whole area of the section, for the axial force. Leave it out for a rectangle.",
                "mm**2",
                "A_g",
                False,
            ),
            Param(
                "exempt",
                "Whether the least stirrups are not needed: slabs, footings, joists, and beams not higher than 10 in, 2.5 times the flange or half the web width (11.5.5.1).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a common beam",
            ),
        ),
        outputs=(
            Output("utilization", "Shear force over the design shear force.", "percent", "η"),
            Output("design_strength", "Design shear force with φ = 0.85.", "kN", "φV_n"),
            Output("concrete_strength_part", "Part of the concrete.", "kN", "φV_c"),
            Output("stirrup_strength_part", "Part of the stirrups.", "kN", "φV_s"),
            Output(
                "needed_stirrups",
                "Vertical stirrups that the force needs, area of the legs per metre.",
                "mm**2/m",
                "a_v",
            ),
            Output("least_stirrups", "Least stirrups, area of the legs per metre.", "mm**2/m", "a_min"),
            Output("largest_spacing", "Largest spacing of the stirrups. Only with stirrups.", "mm", "s_max"),
            Output("largest_force", "Largest design shear force for any stirrups.", "kN", "V_max"),
            Output("concrete_stress", "Shear strength of the concrete.", "MPa", "v_c"),
        ),
        formulas=(
            "φV_n = φV_c + φV_s, φV_c = 0.85·v_c·b_w·d",
            "simple: v_c = 2·√f_ck·[1 + N_u/(2000·A_g)], in psi, 0 with axial tension",
            "detailed: v_c = 1.9·√f_ck + 2500·A_s/(b_w·d)·V_u·d/M_u ≤ 3.5·√f_ck, V_u·d/M_u ≤ 1",
            "with compression M_u − N_u·(4·h − d)/8 replaces M_u, and the cap grows by √(1 + N_u/(500·A_g))",
            "detailed with tension: v_c = 2·√f_ck·[1 + N_u/(500·A_g)] ≥ 0",
            "φV_s = 0.85·A_v·f_yv·(sin α + cos α)·d/s ≤ 0.85·8·√f_ck·b_w·d",
            "s_max = d/2·(1 + cot α) ≤ 24 in, half of it for V_s > 4·√f_ck·b_w·d",
            "a_min = 50·b_w/f_yv, in psi, needed for V_u > φV_c/2",
            "a_v = (V_u/0.85 − V_c)/(f_yv·d)",
            "V_max = φV_c + 0.85·8·√f_ck·b_w·d",
        ),
        assumptions=(
            "√f_ck counts up to 100 psi (11.1.2). It is multiplied by 0.85 or 0.75 for lightweight concrete.",
            "The stirrups are anchored at both faces (12.13).",
        ),
        limitations=(
            SCOPE_CODES,
            "Not for prestressed beams, deep beams, corbels or torsion.",
            "The loads act on top of the beam, and the reaction presses the end of the beam from below.",
        ),
        sources=(
            aci318("11.1", "Design rule."),
            aci318("11.3", "Part of the concrete."),
            aci318("11.5", "Stirrups, spacing and least steel."),
            aci318("11.2", "Lightweight concrete."),
        ),
        related=(
            "mechanical/R-2601",
            "mechanical/R-2603",
            "mechanical/R-2604",
            "mechanical/R-2502",
        ),
        formula=_formula,
    )
)
