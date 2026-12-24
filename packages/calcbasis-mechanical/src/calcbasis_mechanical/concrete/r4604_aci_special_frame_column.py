"""mechanical/R-4604 — Column of a special moment frame (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    COLUMN_SHAPE,
    column_shape,
)
from ._aci import (
    FC,
    FY,
    FY_TIE,
    INCH,
    PSI,
    SCOPE_CODES,
    SHEAR,
    aci318,
    check_depth,
    check_range,
    root_stress,
    special_materials,
    tie_yield,
)
from ._beam import (
    need_together,
)

CALC_ID = "mechanical/R-4604"


def _formula(v, ctx):
    f, fy, h, b = v["concrete_strength"], v["yield_strength"], v["height"], v["width"]
    check_range("aci318_95", f, None, CALC_ID)
    gross, _ = column_shape(v, CALC_ID)
    axial = v["axial_force"] * 1000.0
    if axial <= gross * f / 10.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is not above A_g·f'c/10, so the member counts as a beam.",
            hint="Use R-2808 (21.3.1).",
        )
    special_materials(ctx, f, fy)
    round_one = b is None
    side = h if round_one else min(b, h)
    if side < 12.0 * INCH * (1.0 - 1e-3) or side < 0.4 * (h if round_one else max(b, h)) * (1.0 - 1e-9):
        ctx.warn(
            "size_limits", "The smaller side must be at least 12 in (305 mm) and 0.4 times the larger one (21.4.1)."
        )
    share = v["steel_area"] / gross
    if not 0.01 * (1.0 - 1e-9) <= share <= 0.06 * (1.0 + 1e-9):
        ctx.warn("steel_limits", "The long bars must be 1 to 6 % of the section (21.4.3.1).")
    grip, spacing, core, leg = tie_yield(v["tie_strength"]), v["tie_spacing"], v["core_width"], v["tie_area"]
    if core >= (h if round_one else b):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: core_width must be below the size of the column.",
            hint="It is the size of the core inside the cover, in mm.",
        )
    if round_one:
        if v["core_area"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: core_area belongs to rectangular columns.",
                hint="Leave it out. It follows from core_width.",
            )
        inside = math.pi * core**2 / 4.0
        ratio = max(0.12, 0.45 * (gross / inside - 1.0)) * f / grip
        wire = math.sqrt(4.0 * leg / math.pi)
        needed = ratio * core**2 * spacing / (4.0 * (core - wire))
    else:
        inside = v["core_area"]
        if inside is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rectangular column needs core_area.",
                hint="Give the area inside the outer edges of the hoops.",
            )
        if inside >= gross:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: core_area must be below the area of the column.",
                hint="It ends at the outer edges of the hoops.",
            )
        needed = max(0.09, 0.3 * (gross / inside - 1.0)) * spacing * core * f / grip
    apart = min(side / 4.0, 4.0 * INCH)
    height = v["clear_height"] * 1000.0
    use = needed / leg
    result = {
        "needed_ties": needed,
        "tie_use": 100.0 * use,
        "largest_spacing": apart,
        "tie_zone": max(h, height / 6.0, 18.0 * INCH),
        "middle_spacing": min(6.0 * v["bar_diameter"], 6.0 * INCH),
        "steel_share": 100.0 * share,
    }
    if use > 1.0 + 1e-9:
        ctx.warn("too_few_ties", "The ties are too weak to hold the core together (21.4.4.1).")
    if spacing > apart * (1.0 + 1e-9):
        ctx.warn("spacing_too_large", f"The ties at the ends must be at most {apart:.4g} mm apart (21.4.4.2).")
    if need_together(
        CALC_ID,
        "Give column_moments and beam_moments together, or leave both out.",
        column_moments=v["column_moments"],
        beam_moments=v["beam_moments"],
    ):
        result["moment_ratio"] = v["column_moments"] / v["beam_moments"]
        if result["moment_ratio"] < 1.2 * (1.0 - 1e-9):
            ctx.warn(
                "weak_column",
                "The columns are weaker than 6/5 of the beams. They must not count for the frame, and need close ties over their whole height (21.4.2).",
            )
    if need_together(
        CALC_ID,
        "Give top_moment, bottom_moment and effective_depth together, or leave all out.",
        top_moment=v["top_moment"],
        bottom_moment=v["bottom_moment"],
        effective_depth=v["effective_depth"],
    ):
        if round_one:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the shear strength is only for rectangular columns.",
                hint="Leave top_moment, bottom_moment and effective_depth out.",
            )
        d = v["effective_depth"]
        check_depth(d, h, CALC_ID)
        force = max((v["top_moment"] + v["bottom_moment"]) * 1e6 / height, v["frame_shear"] * 1000.0)
        root = root_stress(f)
        concrete = 2.0 * (1.0 + axial / gross / PSI / 2000.0) * root * b * d
        ties = leg * grip * d / spacing
        if ties > 8.0 * root * b * d * (1.0 + 1e-9):
            ties = 8.0 * root * b * d
            ctx.warn("ties_capped", "The ties are stronger than 8·√f'c·b·d. Only this part counts (11.5.6.8).")
        strength = SHEAR * (concrete + ties)
        result |= {
            "design_shear": force / 1000.0,
            "shear_strength": strength / 1000.0,
            "concrete_part": SHEAR * concrete / 1000.0,
            "shear_use": 100.0 * force / strength,
        }
        use = max(use, force / strength)
        if force > strength * (1.0 + 1e-9):
            ctx.warn(
                "shear_too_high", f"The design shear force uses {result['shear_use']:.4g} % of the design strength."
            )
    elif v["frame_shear"] > 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: frame_shear needs top_moment, bottom_moment and effective_depth.",
            hint="Give all of them, or leave frame_shear out.",
        )
    return result | {"utilization": 100.0 * use}


register(
    Calculation(
        id=CALC_ID,
        name="Column of a special moment frame (ACI 318-95)",
        version="1.0.0",
        summary="Strong column check, ties that confine the core, and design shear of a frame column in an earthquake zone, to ACI 318-95, 21.4.",
        keywords=(
            "special moment frame",
            "seismic column",
            "strong column weak beam",
            "confinement reinforcement",
            "hoops",
            "crossties",
            "spiral",
            "ACI 318",
            "抗震框架柱",
            "强柱弱梁",
            "约束箍筋",
            "柱端加密区",
            "美标抗震柱",
        ),
        inputs=(
            *COLUMN_SHAPE,
            positive("clear_height", "Clear height of the column.", "m", "H_n"),
            FC,
            FY,
            positive("steel_area", "Area of all long bars.", "mm**2", "A_st"),
            positive("bar_diameter", "Diameter of the long bars.", "mm", "d_b"),
            not_negative("axial_force", "Factored axial compression.", "kN", "P_u"),
            positive(
                "core_width",
                "Rectangle: size of the core across the legs of tie_area, between the centres of the hoop bars. Circle: outer diameter of the hoops or the spiral.",
                "mm",
                "h_c",
            ),
            positive(
                "core_area", "Rectangle: area of the core to the outer edges of the hoops.", "mm**2", "A_ch", False
            ),
            positive(
                "tie_area",
                "Rectangle: area of all legs along height at one level. Circle: area of the hoop or spiral bar.",
                "mm**2",
                "A_sh",
            ),
            positive("tie_spacing", "Spacing of the ties at the ends of the column.", "mm", "s"),
            FY_TIE,
            positive(
                "column_moments",
                "Sum of the design moment strengths of the columns above and below the joint, with the axial force that makes them smallest.",
                "kN*m",
                "ΣM_e",
                False,
            ),
            positive(
                "beam_moments", "Sum of the design moment strengths of the beams at this joint.", "kN*m", "ΣM_g", False
            ),
            positive(
                "top_moment",
                "Probable moment at the top, from the column itself or from the beams there if this is smaller.",
                "kN*m",
                "M_pr1",
                False,
            ),
            positive("bottom_moment", "Probable moment at the bottom.", "kN*m", "M_pr2", False),
            positive("effective_depth", "Effective depth for the shear force.", "mm", "d", False),
            zero(
                "frame_shear",
                "Factored shear force from the analysis of the frame. The design shear is never smaller.",
                "kN",
                "V_a",
                "only the probable moments",
            ),
        ),
        outputs=(
            Output("utilization", "The larger one of the tie use and the shear use.", "percent", "η"),
            Output("needed_ties", "Needed area of these legs, or of the hoop or spiral bar.", "mm**2", "A_r"),
            Output("tie_use", "Needed over given tie area.", "percent", "η_t"),
            Output("moment_ratio", "Strength of the columns over strength of the beams. At least 1.2.", "1", "r_m"),
            Output("largest_spacing", "Largest spacing of the ties at the ends.", "mm", "s_max"),
            Output("tie_zone", "Length with close ties, from each joint.", "mm", "l_o"),
            Output("middle_spacing", "Largest spacing of the ties between.", "mm", "s_m"),
            Output("steel_share", "Long bars over the area of the column.", "percent", "ρ_g"),
            Output("design_shear", "Design shear force.", "kN", "V_e"),
            Output("shear_strength", "Design shear strength.", "kN", "φV_n"),
            Output("concrete_part", "Part of the concrete.", "kN", "φV_c"),
            Output("shear_use", "Design shear force over this strength.", "percent", "η_V"),
        ),
        formulas=(
            "r_m = ΣM_e/ΣM_g ≥ 6/5",
            "rectangle: A_r = max[0.09, 0.3·(A_g/A_ch − 1)]·s·h_c·f_ck/f_yv",
            "circle: ρ_s = max[0.12, 0.45·(A_g/A_c − 1)]·f_ck/f_yv, A_c = π·h_c²/4",
            "A_r = ρ_s·h_c²·s/[4·(h_c − d_t)], d_t is the diameter of the bar",
            "s_max = min(smaller side/4, 4 in), l_o = max(h, H_n/6, 18 in), s_m = min(6·d_b, 6 in)",
            "V_e = (M_pr1 + M_pr2)/H_n ≥ V_a",
            "φV_n = 0.85·[2·(1 + P_u/(2000·A_g))·√f_ck·b·d + A_sh·f_yv·d/s] in psi",
            "ρ_g between 1 and 6 %",
        ),
        assumptions=("The shear force acts along height, so the same legs confine the core and carry the shear.",),
        limitations=(
            SCOPE_CODES,
            "Check a rectangular column in both directions.",
            "The legs of the ties must be at most 14 in (356 mm) apart across the column (21.4.4.3). This is not checked.",
            "Eq. (21-3) and Eq. (10-6) may be left out if the core alone carries the loads (21.4.4.1). Here they always count.",
            "Columns below stiff walls that end there need close ties over their whole height (21.4.4.5).",
        ),
        sources=(
            aci318("21.0", "Core sizes and probable moments."),
            aci318("21.2", "Materials."),
            aci318("21.4", "Columns of frames."),
            aci318("10.9.3 and 11.3.1.2", "Spirals, and shear with axial force."),
        ),
        related=(
            "mechanical/R-2808",
            "mechanical/R-6008",
            "mechanical/R-4601",
            "mechanical/R-4603",
            "mechanical/R-4706",
        ),
        formula=_formula,
    )
)
