"""mechanical/G-7704 — shear strength of an outer steel column against a sideways load, after UFC 4-023-03, Section 3-3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._collapse import collapse_manual

CALC_ID = "mechanical/G-7704"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# Load of the mechanism w H^2/M and shear at the fixed end over w H, elastic start of the plastic hinges
_ENDS = {"both_pinned": (8.0, 0.5), "fixed_pinned": (12.0, 0.625), "both_fixed": (16.0, 0.5)}


def _formula(v, ctx):
    shape, share = _ENDS[v["ends"]]
    height, strength = v["clear_height"], v["expected_yield"]
    web_depth, web = v["web_depth"], v["web_thickness"]
    moment = strength * v["plastic_modulus"] / 1.0e6  # kN m
    flexure = shape * moment / height**2  # kN/m
    needed = flexure
    if v["occupancy_category"] == "IV":
        if v["gravity_plastic_modulus"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: category IV compares the column with a design for gravity loads only. No result is returned.",
                hint="Enter the plastic section modulus that the column needs for gravity loads alone.",
            )
        needed = max(flexure, 2.0 * shape * strength * v["gravity_plastic_modulus"] / 1.0e6 / height**2)
    shear = share * needed * height
    capacity = 0.6 * strength * web_depth * web / 1000.0
    out = {
        "shear_use": shear / capacity,
        "flexure_use": needed / flexure,
        "flexural_resistance": flexure,
        "required_resistance": needed,
        "plastic_moment": moment,
        "shear": shear,
        "far_reaction": (1.0 - share) * needed * height,
        "shear_strength": capacity,
    }
    if needed > flexure * (1.0 + 1.0e-9):
        ctx.warn(
            "column_too_weak",
            "The column needs twice the bending resistance of the gravity design. Choose a stronger section and repeat the check.",
        )
    elif shear > capacity:
        ctx.warn(
            "shear_governs", "The column fails in shear before it reaches its bending resistance. Thicken the web."
        )
        # The added plate also raises the plastic moment: k f (Z + t h^2/4)/H = 0.6 f h (t_w + t)
        lever = shape * share / (height * 1000.0)
        gain = 0.6 * web_depth - lever * web_depth**2 / 4.0
        if gain > 0.0:
            out["web_plate"] = (lever * v["plastic_modulus"] - 0.6 * web_depth * web) / gain
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Outer steel column: shear strength for its full bending resistance against collapse",
        version="1.0.0",
        summary="Sideways load that bends an outer column to failure, the shear that belongs to it, the shear strength of the web and the thickness of an added web plate, for robustness of the lower storeys.",
        keywords=(
            "enhanced local resistance column",
            "UFC 4-023-03 perimeter column shear",
            "web doubler plate column progressive collapse",
            "column flexural resistance uniform lateral load three hinge",
            "加强局部抗力 外围钢柱",
            "抗连续倒塌 底层柱 抗剪",
            "钢柱 腹板补强板 三铰机构",
        ),
        inputs=(
            Param(
                "ends",
                "Ends of the column in the storey. The example of the manual has a pinned base and a fixed top.",
                kind="choice",
                choices=("both_pinned", "fixed_pinned", "both_fixed"),
            ),
            Param(
                "occupancy_category",
                "Class of the building. II and III: outer columns must reach their own bending resistance. IV: also twice that of a gravity design.",
                kind="choice",
                choices=("II", "III", "IV"),
            ),
            Param("clear_height", "Clear height of the column.", unit="m", symbol="H", **_POS),
            Param(
                "expected_yield",
                "Expected yield strength, 1.1 times the minimum for ASTM A992 in the example.",
                unit="MPa",
                symbol="f_ye",
                **_POS,
            ),
            Param(
                "plastic_modulus",
                "Plastic section modulus for bending out of the facade.",
                unit="mm^3",
                symbol="Z",
                **_POS,
            ),
            Param(
                "web_depth", "Depth of the web, or of the plates that carry the shear.", unit="mm", symbol="h", **_POS
            ),
            Param(
                "web_thickness", "Thickness of the web, or of these plates together.", unit="mm", symbol="t_w", **_POS
            ),
            Param(
                "gravity_plastic_modulus",
                "Plastic section modulus of the column that gravity loads alone need. For category IV.",
                unit="mm^3",
                symbol="Z_g",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("shear_use", "Shear over the shear strength. At most 1.", "1", "η_V"),
            Output("flexure_use", "Required over present bending resistance. At most 1.", "1", "η_M"),
            Output("flexural_resistance", "Sideways load at which the column fails in bending.", "kN/m", "q"),
            Output("required_resistance", "Sideways load that the column must carry.", "kN/m", "q_r"),
            Output("plastic_moment", "Plastic moment without axial load.", "kN*m", "M_p"),
            Output("shear", "Greatest shear. The connection there must carry it too.", "kN", "V_u"),
            Output("far_reaction", "Reaction at the other end.", "kN", "V_2"),
            Output("shear_strength", "Shear strength of the web.", "kN", "V_n"),
            Output("web_plate", "Thickness of an added web plate that closes the gap.", "mm", "t"),
        ),
        formulas=(
            "M_p = f_ye·Z; q = k·M_p/H²",
            "Pinned ends: k = 8, s = 0.5; one fixed: k = 12, s = 0.625; both fixed: k = 16, s = 0.5",
            "II, III: q_r = q; IV: q_r = max(q; 2·k·f_ye·Z_g/H²)",
            "V_u = s·q_r·H; V_2 = (1 − s)·q_r·H; V_n = 0.6·f_ye·h·t_w",
            "t = (k·s·Z/H − 0.6·h·t_w)/(0.6·h − k·s·h²/(4·H))",
        ),
        assumptions=(
            "The load is even over the height of the storey.",
            "The axial load does not raise the bending resistance.",
        ),
        limitations=(
            "Class II needs this for the corner columns and their neighbours in the first storey, class III for all outer columns there, class IV for all outer columns of two storeys.",
            "Corner columns need the check in both directions.",
            "The factors for one fixed end are those of the example. The exact mechanism gives 11.7 and a shear of 6.8·M_p/H in place of 7.5.",
            "The web must be stocky enough to yield in shear. Weld the web plate for its full strength.",
            "Resistance factors are left out, as the manual asks.",
            "This is the edition of July 2009 as first issued. Later changes exist, so check the edition that your project uses.",
        ),
        sources=(collapse_manual("Section 3-3, pages 59 to 62; Section E-3.5 and equation E-1, page 139"),),
        related=(
            "mechanical/G-7701",
            "mechanical/G-7703",
        ),
        formula=_formula,
    )
)
