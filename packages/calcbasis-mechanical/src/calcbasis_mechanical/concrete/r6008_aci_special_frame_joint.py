"""mechanical/R-6008 — Beam-column joint of a special moment frame (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._aci import (
    FC,
    FY,
    INCH,
    SCOPE_CODES,
    SHEAR,
    aci318,
    check_range,
    root_stress,
    special_materials,
)

CALC_ID = "mechanical/R-6008"
LIMITS = {"four_faces": 20.0, "three_or_two_opposite": 15.0, "other": 12.0}


def _formula(v, ctx):
    f, fy, h, b, beam = (
        v["concrete_strength"],
        v["yield_strength"],
        v["column_depth"],
        v["column_width"],
        v["beam_width"],
    )
    check_range("aci318_95", f, None, CALC_ID)
    special_materials(ctx, f, fy)
    light = v["lightweight"] == "yes"
    side = b / 2.0 if v["side_distance"] is None else v["side_distance"]
    if side > b / 2.0 * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: side_distance must not be above half of the column width.",
            hint="It is the smaller distance from the axis of the beam to a side of the column.",
        )
    wide = min(beam + h, 2.0 * side) if beam < b else b
    pull = 1.25 * fy * (v["top_steel"] + v["bottom_steel"])
    column = v["column_shear"] * 1000.0
    if column >= pull:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column shear must be below the pull of the beam bars.",
            hint="It comes from the same beam moments and is much smaller.",
        )
    force = pull - column
    root = root_stress(f)
    strength = SHEAR * LIMITS[v["confined"]] * (0.75 if light else 1.0) * root * wide * h
    if force > strength * (1.0 + 1e-9):
        ctx.warn(
            "joint_too_weak",
            f"The shear force uses {100.0 * force / strength:.4g} % of the design strength. More ties do not help. Make the column larger or its concrete stronger.",
        )
    result = {
        "utilization": 100.0 * force / strength,
        "shear_force": force / 1000.0,
        "design_strength": strength / 1000.0,
        "beam_pull": pull / 1000.0,
        "joint_width": wide,
        "joint_area": wide * h,
    }
    bar = v["bar_diameter"]
    if v["bars"] == "through":
        result["least_depth"] = (26.0 if light else 20.0) * bar
        if h < result["least_depth"] * (1.0 - 1e-9):
            ctx.warn("column_too_small", "The beam bars are too thick to run through this column (21.5.1.4).")
    else:
        if bar > 36.0 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the lengths of 21.5.4 are for bars up to No. 11 (36 mm).",
                hint="Use thinner bars.",
            )
        more = 1.25 if light else 1.0
        need = more * max(fy * bar / (65.0 * root), 8.0 * bar, 6.0 * INCH)
        need *= {"hook": 1.0, "straight": 2.5, "straight_top": 3.5}[v["bars"]]
        result["anchorage"] = need
        if need > h * (1.0 + 1e-9):
            ctx.warn(
                "bars_too_long", "The beam bars do not fit into the column. Use thinner bars, hooks or a larger column."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam-column joint of a special moment frame (ACI 318-95)",
        version="1.0.0",
        summary="Shear force and shear strength of a joint in an earthquake zone, and the size of the column that the beam bars need, to ACI 318-95, 21.5.",
        keywords=(
            "beam-column joint",
            "special moment frame",
            "joint shear",
            "anchorage of beam bars",
            "hooked bars",
            "confined joint",
            "ACI 318",
            "梁柱节点",
            "节点核心区",
            "节点受剪",
            "抗震节点",
            "梁筋锚固",
            "美标节点",
        ),
        inputs=(
            positive("column_depth", "Depth of the column, along the beam.", "mm", "h"),
            positive("column_width", "Width of the column, across the beam.", "mm", "b"),
            positive("beam_width", "Width of the beam.", "mm", "b_w"),
            positive(
                "side_distance",
                "Smaller distance from the axis of the beam to a side of the column. Leave it out for a beam in the middle.",
                "mm",
                "x",
                False,
            ),
            positive("top_steel", "Top bars of the beam on one side of the joint.", "mm**2", "A_s"),
            not_negative(
                "bottom_steel",
                "Bottom bars of the beam on the other side. 0 if there is a beam on one side only.",
                "mm**2",
                "A_s2",
            ),
            not_negative(
                "column_shear",
                "Shear force of the column above the joint, from the same probable beam moments. 0 is on the safe side.",
                "kN",
                "V_col",
            ),
            FC,
            FY,
            Param(
                "confined",
                "Faces of the joint that beams cover to at least three quarters.",
                kind="choice",
                choices=("four_faces", "three_or_two_opposite", "other"),
            ),
            positive("bar_diameter", "Diameter of the thickest beam bar.", "mm", "d_b"),
            Param(
                "bars",
                "through: bars run through the joint. hook: 90 degree hook in the core. straight: straight end with up to 12 in of concrete below. straight_top: with more below.",
                kind="choice",
                choices=("through", "hook", "straight", "straight_top"),
            ),
            Param(
                "lightweight",
                "Whether the concrete has light aggregate.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="normal weight concrete",
            ),
        ),
        outputs=(
            Output("utilization", "Shear force over design strength of the joint.", "percent", "η"),
            Output("shear_force", "Horizontal shear force in the joint.", "kN", "V_u"),
            Output("design_strength", "Design shear strength.", "kN", "φV_n"),
            Output("beam_pull", "Pull of the bars at 1.25·f_yk.", "kN", "T_b"),
            Output("joint_width", "Width of the joint that counts.", "mm", "b_j"),
            Output("joint_area", "Area of the joint that counts.", "mm**2", "A_j"),
            Output("least_depth", "Least depth of the column for bars that run through.", "mm", "h_min"),
            Output("anchorage", "Development length of the bars that end in the joint.", "mm", "l_a"),
        ),
        formulas=(
            "T_b = 1.25·f_yk·(A_s + A_s2), V_u = T_b − V_col",
            "φV_n = 0.85·k·√f_ck·A_j in psi, k = 20, 15 or 12",
            "A_j = b_j·h, b_j = min(b_w + h, 2·x) for a beam narrower than the column, else b_j = b",
            "light concrete: φV_n times 0.75",
            "bars through the joint: h_min = 20·d_b, 26·d_b in light concrete",
            "hook: l_a = max[f_yk·d_b/(65·√f_ck), 8·d_b, 6 in] in psi, times 1.25 in light concrete",
            "straight bars: 2.5 times this, 3.5 times with more than 12 in of concrete below",
        ),
        assumptions=(
            "The bars of both beams yield at the same time, one on top and one at the bottom.",
            "The pressed concrete of the other beam pushes with the same force as its bars pull.",
        ),
        limitations=(
            SCOPE_CODES,
            "The joint needs the ties of the column ends all through, or half of them if beams of at least 3/4 of the column width frame into all four sides (21.5.2). See R-4604.",
            "Straight bars must stay inside the core. The part outside counts 1.6 times (21.5.4.3). Epoxy coated bars need more length (21.5.4.4).",
            "The strong column check is in R-4604.",
        ),
        sources=(
            aci318("21.0", "Area of the joint."),
            aci318("21.5", "Joints of frames."),
            aci318("9.3.4.1", "Strength factor of joints."),
        ),
        related=(
            "mechanical/R-2808",
            "mechanical/R-4604",
            "mechanical/R-6408",
            "mechanical/R-6007",
        ),
        formula=_formula,
    )
)
