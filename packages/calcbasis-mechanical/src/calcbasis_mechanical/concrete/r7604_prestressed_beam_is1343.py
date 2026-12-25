"""mechanical/R-7604 — Prestressed beam in bending and shear (IS 1343)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    CUBE_STRENGTH,
    SCOPE_IS,
    TEE_WIDTHS,
    is1343,
    is_shear,
    sp16,
)
from ._fire_en import (
    interpolate,
)

CALC_ID = "mechanical/R-7604"
# Table 11: steel index, share of 0.87·f_pu and x_u/d, for pre-tensioned and for post-tensioned tendons
PRE = (
    (0.025, 1.0, 0.054),
    (0.05, 1.0, 0.109),
    (0.10, 1.0, 0.217),
    (0.15, 1.0, 0.326),
    (0.20, 1.0, 0.435),
    (0.25, 1.0, 0.542),
    (0.30, 1.0, 0.655),
    (0.40, 0.9, 0.783),
)
POST = (
    (0.025, 1.0, 0.054),
    (0.05, 1.0, 0.109),
    (0.10, 1.0, 0.217),
    (0.15, 1.0, 0.316),
    (0.20, 0.95, 0.414),
    (0.25, 0.90, 0.488),
    (0.30, 0.85, 0.558),
    (0.40, 0.75, 0.653),
)
# Table 9: grade and largest shear stress, MPa
LARGEST = ((30.0, 3.5), (35.0, 3.7), (40.0, 4.0), (45.0, 4.3), (50.0, 4.6), (55.0, 4.8))


def _formula(v, ctx):
    f, fpu, fpe = v["concrete_strength"], v["tendon_strength"], v["effective_stress"]
    if not 30.0 * (1.0 - 1e-9) <= f <= 60.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: only for M30 to M60.",
            hint="Stronger grades need values from tests or the literature.",
        )
    if fpe < 0.45 * fpu * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: Table 11 needs a prestress of at least 0.45·f_pu after all losses.",
            hint="Use strain compatibility instead.",
        )
    if fpe > fpu:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: effective_stress is above tendon_strength.", hint="Check both stresses."
        )
    web, d, height = v["width"], v["effective_depth"], v["height"]
    if d >= height:
        raise CalcError("invalid_value", f"{CALC_ID}: effective_depth must be below height.", hint="Check both.")
    wide, thick = v["flange_width"], v["flange_thickness"]
    if (wide is None) != (thick is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: a flange needs flange_width and flange_thickness.", hint="Enter both or none."
        )
    if wide is None:
        wide, thick = web, height
    if wide < web:
        raise CalcError("invalid_value", f"{CALC_ID}: the flange is narrower than the web.", hint="Check flange_width.")
    area = v["tendon_area"]
    index = area * fpu / (wide * d * f)
    if index > 0.40 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the steel index of {index:.3g} is above 0.40, the end of Table 11.",
            hint="Use a larger section or fewer tendons.",
        )
    table = PRE if v["method"] == "pre_tensioned" else POST
    used = max(index, 0.025)
    share = interpolate(tuple((r, s) for r, s, _ in table), used)
    depth = interpolate(tuple((r, x) for r, _, x in table), used) * d
    if depth > thick * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the neutral axis lies below the flange.",
            hint="Annex D covers only sections with the neutral axis in the flange. Use strain compatibility.",
        )
    stress = share * 0.87 * fpu
    moment = stress * area * (d - 0.42 * depth) / 1e6
    needed = 1.0
    if v["method"] == "post_tensioned" and index >= 0.20 * (1.0 - 1e-9):
        needed = 1.15
        ctx.warn(
            "extra_strength_needed",
            "Table 11 asks here for a bending strength that is 15 % above the needed one, because the tendons stretch little before the concrete fails.",
        )
    result = {"moment_strength": moment, "tendon_stress": stress, "pressed_depth": depth, "steel_index": index}
    if v["moment"] is not None:
        result["moment_utilization"] = 100.0 * needed * v["moment"] / moment
        if needed * v["moment"] > moment * (1.0 + 1e-9):
            ctx.warn("overloaded", "The moment is above the bending strength that may be used.")
    if v["shear"] is None:
        return result
    if v["moment"] is None or v["centroid_stress"] is None or v["zero_moment"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the shear check needs moment, centroid_stress and zero_moment.",
            hint="zero_moment is M_0 = 0.8·f_pt·I/y.",
        )
    shear = v["shear"]
    pull = 0.24 * math.sqrt(f)
    whole = 0.67 * web * height * math.sqrt(pull * pull + 0.8 * v["centroid_stress"] * pull) / 1000.0 + v["tendon_lift"]
    counted = min(fpe, 0.6 * fpu)
    zeta = is_shear(f, 100.0 * area / (web * d))
    split = (1.0 - 0.55 * counted / fpu) * zeta * web * d / 1000.0
    split += v["zero_moment"] * shear / v["moment"]
    split = max(split, 0.1 * web * d * math.sqrt(f) / 1000.0)
    alone = min(whole, split)
    largest = max(s for grade, s in LARGEST if grade <= f * (1.0 + 1e-9)) * web * d / 1000.0
    fy = min(v["link_strength"], 415.0)
    reach = max(d, v["link_depth"] or 0.0)
    least = 0.4 * web / (0.87 * fy)
    links = max(least, (shear - alone) * 1000.0 / (0.87 * fy * reach)) if shear > alone else least
    space = 0.5 * reach if shear > 1.8 * alone else 0.75 * reach
    if v["flange_width"] is not None:
        space = min(space, 4.0 * web)
    if shear > largest * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The shear force is above the largest that Table 9 allows. Stirrups do not help. Make the web wider or deeper.",
        )
    result.update(
        {
            "shear_uncracked": whole,
            "shear_cracked": split,
            "concrete_shear": alone,
            "largest_shear": largest,
            "shear_utilization": 100.0 * shear / largest,
            "links_per_length": links * 1000.0,
            "largest_spacing": space,
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestressed beam in bending and shear (IS 1343)",
        version="1.0.0",
        summary="Bending strength of a rectangular or T-section with bonded tendons, its shear strength uncracked and cracked, and its stirrups, to IS 1343:2012.",
        keywords=(
            "prestressed beam",
            "bending strength",
            "shear strength",
            "stirrups",
            "IS 1343",
            "India",
            "bonded tendons",
            "预应力梁",
            "印度规范",
            "受弯承载力",
            "受剪承载力",
            "箍筋",
        ),
        inputs=(
            Param(
                "method",
                "How the tendons are stressed. post_tensioned needs grouted ducts.",
                kind="choice",
                choices=("pre_tensioned", "post_tensioned"),
            ),
            positive("moment", "Moment from the factored loads.", "kN*m", "M_u", False),
            positive(
                "shear",
                "Shear force from the factored loads at the same section. Leave it out for bending alone.",
                "kN",
                "V_u",
                False,
            ),
            positive("width", "Width of the web, or of a rectangle.", "mm", "b_w"),
            *TEE_WIDTHS,
            positive("height", "Height of the section.", "mm", "D"),
            positive("effective_depth", "Distance from the pressed edge to the centre of the tendons.", "mm", "d"),
            positive("tendon_area", "Area of the tendons in the tension zone.", "mm**2", "A_p"),
            positive("tendon_strength", "Characteristic tensile strength of the tendons.", "MPa", "f_pu"),
            positive("effective_stress", "Stress of the tendons after all losses.", "MPa", "f_pe"),
            CUBE_STRENGTH,
            not_negative(
                "centroid_stress",
                "Compression of the concrete at the centroid from the prestress after all losses. If the centroid is in the flange, use the place where flange and web meet, with 0.8 of the stress.",
                "MPa",
                "f_cp",
                False,
            ),
            not_negative(
                "zero_moment",
                "Moment that brings the concrete at the level of the tendons to zero stress, M_0 = 0.8·f_pt·I/y.",
                "kN*m",
                "M_0",
                False,
            ),
            zero(
                "tendon_lift",
                "Upward pull of inclined tendons. It counts only for the uncracked section.",
                "kN",
                "V_p",
                "straight tendons",
            ),
            positive(
                "link_depth",
                "Distance from the pressed edge to the bars that the stirrups hold, if they lie below the tendons.",
                "mm",
                "d_t",
                False,
            ),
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
        ),
        outputs=(
            Output("moment_strength", "Bending strength.", "kN*m", "M_uR"),
            Output(
                "moment_utilization",
                "Moment over the bending strength, with the 15 % extra where it is asked for.",
                "percent",
                "η_M",
            ),
            Output("tendon_stress", "Stress of the tendons at failure.", "MPa", "f_pb"),
            Output("pressed_depth", "Depth of the neutral axis.", "mm", "x_u"),
            Output("steel_index", "Strength of the tendons over that of the concrete.", "1", "ω"),
            Output("shear_uncracked", "Shear strength of the uncracked section.", "kN", "V_co"),
            Output("shear_cracked", "Shear strength of the section that is cracked in bending.", "kN", "V_cr"),
            Output("concrete_shear", "Shear strength of the concrete, the smaller of the two.", "kN", "V_c"),
            Output("largest_shear", "Largest shear force that the section may carry.", "kN", "V_max"),
            Output("shear_utilization", "Shear force over the largest one.", "percent", "η_V"),
            Output("links_per_length", "Area of all stirrup legs per metre of beam.", "mm**2/m", "A_sv"),
            Output("largest_spacing", "Largest spacing of the stirrups.", "mm", "s_max"),
        ),
        formulas=(
            "ω = A_p·f_pu/(b·d·f_ck), b is the width of the flange, ω ≤ 0.40",
            "f_pb = k_1·0.87·f_pu, x_u = k_2·d, with k_1 and k_2 from Table 11, linear between",
            "M_uR = f_pb·A_p·(d − 0.42·x_u)",
            "V_co = 0.67·b_w·D·√(f_t² + 0.8·f_cp·f_t) + V_p, f_t = 0.24·√f_ck",
            "V_cr = (1 − 0.55·f_pe/f_pu)·ζ_c·b_w·d + M_0·V_u/M_u ≥ 0.1·b_w·d·√f_ck, f_pe ≤ 0.6·f_pu",
            "V_c = min(V_co, V_cr), ζ_c from Table 8 for 100·A_p/(b_w·d)",
            "V_max = τ_max·b_w·d, τ_max = 3.5 for M30 to 4.8 MPa from M55 on",
            "A_sv = max(0.4·b_w, (V_u − V_c)/d_t)/(0.87·f_yv), f_yv ≤ 415 MPa",
            "s_max = 0.75·d_t, 0.5·d_t if V_u > 1.8·V_c, with a flange also 4·b_w",
            "η_M = M_u/M_uR, η_V = V_u/V_max",
        ),
        assumptions=(
            "ζ_c comes from the formula behind the table of IS 456 (SP 16, 4.1), which has the same values. It is at most 0.01 MPa away from Table 8.",
            "Tendons and bars in the pressed zone, and plain bars in tension, are left out.",
        ),
        limitations=(
            SCOPE_IS,
            "For bonded tendons, M30 to M60, and a neutral axis inside the flange.",
            "Stirrups may be left out where V_u is below 0.5·V_c, or in members of minor importance (23.4.3.1).",
            "The values for shear hold for d/2 from the section towards the larger moment. Check several sections.",
        ),
        sources=(
            is1343("23.1, Annex D, Table 11", "Bending strength."),
            is1343("23.4, Tables 8 and 9", "Shear strength and stirrups."),
            sp16("4.1", "Formula behind the table of the shear strength."),
        ),
        related=(
            "mechanical/R-7601",
            "mechanical/R-2701",
            "mechanical/R-2702",
        ),
        formula=_formula,
    )
)
