"""mechanical/R-4603 — Bars, ties, spiral and shear of a column (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    COLUMN_SHAPE,
    column_shape,
)
from ._aci import (
    FC,
    FY_TIE,
    INCH,
    PSI,
    SCOPE_CODES,
    SHEAR,
    aci318,
    check_depth,
    check_range,
    root_stress,
    tie_yield,
)
from ._beam import (
    need_together,
)

CALC_ID = "mechanical/R-4603"


def _formula(v, ctx):
    f, h, b = v["concrete_strength"], v["height"], v["width"]
    check_range("aci318_95", f, None, CALC_ID)
    gross, _ = column_shape(v, CALC_ID)
    count, bar, wire, pitch = round(v["bars"]), v["bar_diameter"], v["tie_diameter"], v["tie_spacing"]
    steel = count * math.pi * bar**2 / 4.0
    share = 100.0 * steel / gross
    if not 1.0 - 1e-9 <= share <= 8.0 * (1.0 + 1e-9):
        ctx.warn("steel_ratio", "The long bars must be 1 to 8 % of the section (10.9.1).")
    spiral = v["ties"] == "spiral"
    if count < (6 if spiral else 4):
        ctx.warn("too_few_bars", "A column needs at least 4 bars inside ties and 6 inside a spiral (10.9.2).")
    result = {"steel_share": share, "least_steel": 0.01 * gross, "largest_steel": 0.08 * gross}
    fy = tie_yield(v["tie_strength"])
    if spiral:
        core = v["core_diameter"]
        if core is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a spiral needs core_diameter.",
                hint="It is the outer diameter of the spiral.",
            )
        if core >= (h if b is None else min(b, h)):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: core_diameter must be below the size of the column.",
                hint="It is the outer diameter of the spiral, in mm.",
            )
        inside = math.pi * core**2 / 4.0
        needed = 0.45 * (gross / inside - 1.0) * f / fy
        section = math.pi * wire**2 / 4.0
        given = 4.0 * section * (core - wire) / (core**2 * pitch)
        result |= {
            "spiral_needed": 100.0 * needed,
            "spiral_given": 100.0 * given,
            "largest_spacing": min(4.0 * section * (core - wire) / (core**2 * needed), 3.0 * INCH + wire),
            "utilization": 100.0 * needed / given,
        }
        if given < needed * (1.0 - 1e-9):
            ctx.warn("spiral_too_weak", "The spiral has less steel than Eq. (10-6) asks.")
        if wire < 0.375 * INCH * (1.0 - 1e-9):
            ctx.warn("spiral_too_thin", "The bar of a spiral must be at least 3/8 in (9.5 mm) thick (7.10.4.2).")
        if not 1.0 * INCH * (1.0 - 1e-9) <= pitch - wire <= 3.0 * INCH * (1.0 + 1e-9):
            ctx.warn("spiral_spacing", "The clear gap between the turns must be 1 to 3 in, 25 to 76 mm (7.10.4.3).")
    else:
        if v["core_diameter"] is not None:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: core_diameter belongs to a spiral.", hint="Leave it out for ties."
            )
        limit = min(16.0 * bar, 48.0 * wire, h if b is None else min(b, h))
        thin = 0.375 * INCH if bar <= 1.27 * INCH * (1.0 + 1e-2) else 0.5 * INCH
        result |= {"largest_spacing": limit, "least_tie": thin, "utilization": 100.0 * pitch / limit}
        if pitch > limit * (1.0 + 1e-9):
            ctx.warn("spacing_too_large", f"The ties must be at most {limit:.4g} mm apart (7.10.5.2).")
        if wire < thin * (1.0 - 1e-9):
            ctx.warn("ties_too_thin", f"These bars need ties of at least {thin:.3g} mm (7.10.5.1).")
    if need_together(
        CALC_ID,
        "Give shear_force, effective_depth and tie_area together, or leave all out.",
        shear_force=v["shear_force"],
        effective_depth=v["effective_depth"],
        tie_area=v["tie_area"],
    ):
        if b is None or spiral:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the shear strength is only for rectangular columns with ties.",
                hint="Leave shear_force, effective_depth and tie_area out.",
            )
        d = v["effective_depth"]
        check_depth(d, h, CALC_ID)
        root = root_stress(f)
        concrete = 2.0 * (1.0 + v["axial_force"] * 1000.0 / gross / PSI / 2000.0) * root * b * d
        ties = v["tie_area"] * fy * d / pitch
        if ties > 8.0 * root * b * d:
            ties = 8.0 * root * b * d
            ctx.warn("ties_capped", "The ties are stronger than 8·√f'c·b·d. Only this part counts (11.5.6.8).")
        force = v["shear_force"] * 1000.0
        strength = SHEAR * (concrete + ties)
        result |= {
            "shear_strength": strength / 1000.0,
            "concrete_part": SHEAR * concrete / 1000.0,
            "shear_use": 100.0 * force / strength,
        }
        if force > strength * (1.0 + 1e-9):
            ctx.warn("shear_too_high", f"The shear force uses {result['shear_use']:.4g} % of the design strength.")
        if force > SHEAR * concrete / 2.0:
            apart = min(d / 2.0, 24.0 * INCH) / (2.0 if ties > 4.0 * root * b * d * (1.0 + 1e-9) else 1.0)
            result["shear_spacing"] = apart
            if pitch > apart * (1.0 + 1e-9) or v["tie_area"] < 50.0 * PSI * b * pitch / fy * (1.0 - 1e-9):
                ctx.warn(
                    "ties_for_shear", "The ties are too far apart or too thin for this shear force (11.5.4 and 11.5.5)."
                )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars, ties, spiral and shear of a column (ACI 318-95)",
        version="1.0.0",
        summary="Checks the long bars, ties or spiral of a column and gives the shear strength of a rectangular tied column with axial compression, to ACI 318-95, 7.10, 10.9 and 11.3.",
        keywords=(
            "column ties",
            "spiral reinforcement",
            "volumetric ratio",
            "tie spacing",
            "minimum bars",
            "column shear",
            "ACI 318",
            "柱箍筋",
            "螺旋箍筋",
            "体积配箍率",
            "柱纵筋配筋率",
            "箍筋间距",
            "美标柱受剪",
        ),
        inputs=(
            *COLUMN_SHAPE,
            Param("bars", "Number of all long bars.", whole=True, unit="1", symbol="n", hard_min=3.0, hard_max=200.0),
            positive("bar_diameter", "Diameter of the long bars.", "mm", "d_b"),
            Param("ties", "Single ties or a spiral.", kind="choice", choices=("ties", "spiral")),
            positive("tie_diameter", "Diameter of the ties or the spiral bar.", "mm", "d_t"),
            positive("tie_spacing", "Spacing of the ties, or pitch of the spiral.", "mm", "s"),
            positive("core_diameter", "spiral: outer diameter of the spiral.", "mm", "D_c", False),
            FC,
            FY_TIE,
            not_negative(
                "axial_force",
                "Factored axial compression together with the shear force. 0 is on the safe side for the shear strength.",
                "kN",
                "N_u",
            ),
            positive("shear_force", "Factored shear force. Rectangular columns with ties only.", "kN", "V_u", False),
            positive("effective_depth", "Effective depth for this shear force.", "mm", "d", False),
            positive("tie_area", "Area of all tie legs along the shear force.", "mm**2", "A_v", False),
        ),
        outputs=(
            Output(
                "utilization",
                "Spiral: needed over given ratio. Ties: spacing over the largest spacing.",
                "percent",
                "η",
            ),
            Output("steel_share", "Long bars over the area of the column.", "percent", "ρ_g"),
            Output("least_steel", "Smallest area of the long bars.", "mm**2", "A_min"),
            Output("largest_steel", "Largest area of the long bars.", "mm**2", "A_max"),
            Output("largest_spacing", "Largest spacing of the ties, or pitch of the spiral.", "mm", "s_max"),
            Output("least_tie", "Smallest diameter of the ties. Ties only.", "mm", "d_m"),
            Output("spiral_needed", "Needed ratio of spiral steel to core. Spiral only.", "percent", "ρ_s"),
            Output("spiral_given", "Given ratio. Spiral only.", "percent", "ρ_1"),
            Output("shear_strength", "Design shear strength. Only with shear_force.", "kN", "φV_n"),
            Output("concrete_part", "Part of the concrete.", "kN", "φV_c"),
            Output("shear_use", "Shear force over design shear strength.", "percent", "η_V"),
            Output(
                "shear_spacing", "Largest spacing of the ties for the shear force. Only for V_u > φV_c/2.", "mm", "s_v"
            ),
        ),
        formulas=(
            "A_min = 0.01·A_g, A_max = 0.08·A_g",
            "ties: s_max = min(16·d_b, 48·d_t, smallest side)",
            "d_m = 3/8 in for bars up to No. 10 (32 mm), else 1/2 in",
            "ρ_s = 0.45·(A_g/A_c − 1)·f_ck/f_yv, A_c = π·D_c²/4",
            "ρ_1 = 4·A_t·(D_c − d_t)/(D_c²·s), A_t = π·d_t²/4",
            "spiral: s_max from ρ_1 = ρ_s, with a clear gap of at most 3 in",
            "φV_c = 0.85·2·[1 + N_u/(2000·A_g)]·√f_ck·b·d in psi",
            "φV_n = φV_c + 0.85·A_v·f_yv·d/s",
            "s_v = d/2 ≤ 24 in, half of it for V_s > 4·√f_ck·b·d",
        ),
        assumptions=(
            "All long bars have the same diameter.",
            "The spiral is a single bar with a constant pitch.",
        ),
        limitations=(
            SCOPE_CODES,
            "For columns without earthquake. Special frames need more ties (21.4).",
            "Every corner bar and every second long bar needs the corner of a tie (7.10.5.3). This is not checked.",
            "For a column larger than its loads need, the least steel may be found for a smaller section, at least half of the real one (10.8.4).",
        ),
        sources=(
            aci318("7.10.4", "Spirals."),
            aci318("7.10.5", "Ties."),
            aci318("10.9", "Long bars and spiral ratio."),
            aci318("11.3.1.2", "Shear with axial compression."),
        ),
        related=(
            "mechanical/R-4601",
            "mechanical/R-4602",
            "mechanical/R-4508",
            "mechanical/R-4005",
        ),
        formula=_formula,
    )
)
