"""mechanical/G-7114 — wall stud or joist of cold-formed steel: utilisation and greatest span, AISI S240-20 and S100-16."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, basis_param, s100, s240

CALC_ID = "mechanical/G-7114"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _combined(v, ctx, line_axial, length):
    """Interaction H1.2 with the amplifier B_1 of C1.2.1.1."""
    alpha = 1.6 if v["design_basis"] == "ASD" else 1.0
    euler = math.pi**2 * E_STEEL * v["second_moment"] * 1e4 / length**2 / 1e3
    axial, moment = v["axial_force"], line_axial * length**2 / 8.0 / 1e6
    ratio = alpha * axial / euler
    if ratio >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force reaches the elastic buckling load of the stud. No result is returned.",
            hint="Use a deeper section or a shorter stud.",
        )
    b1 = 1.0 / (1.0 - ratio)
    axial_use = axial / v["axial_strength"]
    if axial_use > 1.0:
        ctx.warn("axial_exceeded", "The axial force alone is above the available strength.")
    return axial_use, b1, axial_use + b1 * moment / v["moment_strength"]


def _formula(v, ctx):
    length, spacing = v["span"], v["spacing"]
    line = v["design_pressure"] * spacing / 1e3  # kPa·mm -> N/mm
    service = v["service_pressure"] * spacing / 1e3
    stiffness = E_STEEL * v["second_moment"] * 1e4
    moment, shear = line * length**2 / 8.0 / 1e6, line * length / 2.0 / 1e3
    deflection = 5.0 * service * length**4 / (384.0 * stiffness)
    limit = length / v["deflection_ratio"]
    uses = {
        "bending_utilisation": moment / v["moment_strength"],
        "shear_utilisation": shear / v["shear_strength"],
        "deflection_utilisation": deflection / limit,
    }
    spans = {
        "bending_span": math.sqrt(8.0 * v["moment_strength"] * 1e6 / line),
        "shear_span": 2.0 * v["shear_strength"] * 1e3 / line,
        "deflection_span": (384.0 * stiffness / (5.0 * service * v["deflection_ratio"])) ** (1.0 / 3.0),
    }
    if v["reaction_strength"] is not None:
        uses["reaction_utilisation"] = shear / v["reaction_strength"]
        spans["reaction_span"] = 2.0 * v["reaction_strength"] * 1e3 / line
    else:
        ctx.warn("end_not_checked", "The end strength is not given, so web crippling or the track is not checked.")
    out = {
        "bending_moment": moment,
        "end_reaction": shear,
        "deflection": deflection,
        "greatest_spacing": spacing / max(uses.values()),
    }
    axial = v["axial_force"]
    if axial > 0.0:
        if v["axial_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: axial_strength is needed with an axial force. No result is returned.",
                hint="Take it from mechanical/G-7118 for this height and bracing.",
            )
        pressure = v["design_pressure"] if v["pressure_with_axial"] is None else v["pressure_with_axial"]
        axial_use, b1, both = _combined(v, ctx, pressure * spacing / 1e3, length)
        uses |= {"axial_utilisation": axial_use, "combined_utilisation": both}
        out["moment_amplifier"] = b1
        del out["greatest_spacing"]
    else:
        out["greatest_span"] = min(spans.values()) / 1e3
        out |= {name: value / 1e3 for name, value in spans.items()}
    if spacing > 610.0:
        ctx.warn("spacing", "Spacing above 610 mm: the sheathing braced design of AISI S240 does not apply.")
    use = max(uses.values())
    out |= uses | {"utilisation": use}
    if use > 1.0 and not math.isclose(use, 1.0, rel_tol=1e-9):
        ctx.warn("strength_exceeded", f"The largest utilisation is {use:.2f}. The member does not pass.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel wall stud or joist: check and greatest span (AISI S240)",
        version="1.0.0",
        summary=(
            "Checks a simply supported light steel stud or joist for wind or floor load, axial load and deflection, and "
            "gives the greatest span and spacing as in a span table."
        ),
        keywords=(
            "cold-formed steel stud height table",
            "metal stud limiting height",
            "steel joist span table light gauge",
            "wall stud wind and axial load",
            "AISI S240 stud design",
            "curtain wall stud deflection L/360",
            "轻钢龙骨 墙立柱 高度选用",
            "轻钢 楼盖格栅 跨度表",
            "冷弯型钢 墙骨柱 风荷载 AISI S240",
        ),
        inputs=(
            basis_param(),
            Param("span", "Height of the stud or span of the joist.", unit="mm", symbol="L", **_POS),
            Param("spacing", "Distance between members.", unit="mm", symbol="s", **_POS),
            Param(
                "design_pressure",
                "Required load per area for bending and shear: factored for LRFD and LSD.",
                unit="kPa",
                symbol="p",
                **_POS,
            ),
            Param(
                "service_pressure",
                "Load per area for the deflection. For walls S240 allows 42 % of the wind on components and cladding.",
                unit="kPa",
                symbol="p_s",
                **_POS,
            ),
            Param(
                "deflection_ratio",
                "Span over the largest allowed deflection, for example 240, 360 or 600 for brick veneer.",
                symbol="n",
                hard_min=100.0,
                hard_max=2000.0,
            ),
            Param(
                "second_moment",
                "Effective second moment of area at the service stress.",
                unit="cm^4",
                symbol="I_x",
                **_POS,
            ),
            Param("moment_strength", "Available moment strength.", unit="kN*m", symbol="M_a", **_POS),
            Param("shear_strength", "Available shear strength of the web.", unit="kN", symbol="V_a", **_POS),
            Param(
                "reaction_strength",
                "Available strength at the end: web crippling or the connection to the track.",
                unit="kN",
                symbol="R_a",
                required=False,
                **_POS,
            ),
            Param(
                "axial_force",
                "Required axial force per stud.",
                unit="kN",
                symbol="P",
                default=0.0,
                default_reason="A curtain wall stud or a joist.",
                hard_min=0.0,
            ),
            Param(
                "axial_strength",
                "Available axial strength for this height and bracing.",
                unit="kN",
                symbol="P_a",
                required=False,
                **_POS,
            ),
            Param(
                "pressure_with_axial",
                "Load per area that acts together with the axial force. The design pressure if left out.",
                unit="kPa",
                symbol="p_1",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilisation", "Largest utilisation.", "1", "U"),
            Output("greatest_span", "Greatest span or height for this spacing, without axial force.", "m", "L_max"),
            Output("greatest_spacing", "Greatest spacing for this span, without axial force.", "mm", "s_max"),
            Output("bending_utilisation", "Moment over the available moment.", "1", "U_m"),
            Output("shear_utilisation", "Shear over the available shear.", "1", "U_v"),
            Output("reaction_utilisation", "End reaction over the end strength.", "1", "U_r"),
            Output("deflection_utilisation", "Deflection over its limit.", "1", "U_d"),
            Output("axial_utilisation", "Axial force over the available strength.", "1", "U_p"),
            Output("combined_utilisation", "Axial force with bending.", "1", "U_c"),
            Output("bending_moment", "Moment at midspan.", "kN*m", "M"),
            Output("end_reaction", "Reaction at each end.", "kN", "R"),
            Output("deflection", "Deflection at midspan.", "mm", "δ"),
            Output("bending_span", "Greatest span for bending.", "m", "L_m"),
            Output("shear_span", "Greatest span for shear.", "m", "L_v"),
            Output("reaction_span", "Greatest span for the end strength.", "m", "L_r"),
            Output("deflection_span", "Greatest span for the deflection.", "m", "L_d"),
            Output(
                "moment_amplifier", "Amplifier for the axial force on the curved stud.", "1", "B_1", intermediate=True
            ),
        ),
        formulas=(
            "M = p·s·L²/8, R = p·s·L/2",
            "δ = 5·p_s·s·L⁴/(384·E·I_x) ≤ L/n",
            "L_m = √(8·M_a/(p·s)), L_v = 2·V_a/(p·s), L_r = 2·R_a/(p·s)",
            "L_d = [384·E·I_x/(5·p_s·s·n)]^(1/3)",
            "L_max = min(L_m, L_v, L_r, L_d), s_max = s/U",
            "P/P_a + B_1·p_1·s·L²/(8·M_a) ≤ 1",
            "B_1 = 1/(1 − α·P/P_e), P_e = π²·E·I_x/L², α = 1.0 (LRFD, LSD), 1.6 (ASD)",
        ),
        assumptions=(
            "Simple supports, uniform load, E = 203 000 MPa.",
            "The stud is not part of the system that resists sway, so only the amplifier B_1 applies, with C_m = 1.",
            "The strengths fit the bracing at the span: sheathing on both sides or braces at a known distance.",
        ),
        limitations=(
            "The greatest span is given only without axial force, as the axial strength changes with the height.",
            "With sheathing braced design, S240 also asks for a check without the sheathing under 1.2D + (0.5L or 0.2S) "
            "+ 0.2W.",
            "Continuous members, openings, connections and floor vibration are not covered.",
        ),
        sources=(s240("B1.1.2, B1.2.2, B2.2, B3.2.1 to B3.2.5, B3.5"), s100("C1.2.1.1, H1.2")),
        related=("mechanical/G-7118", "mechanical/G-7119", "mechanical/G-7115", "mechanical/G-7125"),
        formula=_formula,
    )
)
