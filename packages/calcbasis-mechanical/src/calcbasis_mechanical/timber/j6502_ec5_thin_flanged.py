"""mechanical/J-6502 — glued panel with thin flanges on ribs (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, en1995, wrong

CALC_ID = "mechanical/J-6502"


# Table 9.1: share of the span for shear lag, thicknesses for buckling
_WIDTHS = {
    "plywood_parallel": (0.10, 20.0),
    "plywood_perpendicular": (0.10, 25.0),
    "osb": (0.15, 25.0),
    "particleboard_fibreboard": (0.20, 30.0),
}


def _formula(v, ctx):
    lag, fold = _WIDTHS[v["sheet"]]
    room, rib, deep, top, low = (
        v[key] for key in ("clear_spacing", "rib_width", "rib_depth", "top_thickness", "bottom_thickness")
    )
    sides = 1.0 if v["rib"] == "inner" else 0.5
    if room > 2.0 * fold * top * (1.0 + 1e-9):
        ctx.warn(
            "wide_panel",
            "The clear distance between the ribs is above twice the buckling width (9.1.2(5)). Use closer ribs.",
        )
    upper = rib + sides * min(room, lag * 1000.0 * v["span"], fold * top)
    lower = rib + sides * min(room, lag * 1000.0 * v["span"]) if low > 0.0 else 0.0
    if v["bottom_modulus"] is not None and low == 0.0:
        raise wrong(
            CALC_ID, "bottom_modulus without a bottom sheet.", "Give bottom_thickness or leave the modulus out."
        )
    parts = [
        (v["top_modulus"], upper, top, top / 2.0),
        (v["rib_modulus"], rib, deep, top + deep / 2.0),
        (v["bottom_modulus"] or v["top_modulus"], lower, low, top + deep + low / 2.0),
    ]
    total = sum(e * b * h for e, b, h, _ in parts)
    axis = sum(e * b * h * z for e, b, h, z in parts) / total
    stiffness = sum(e * b * h * (h**2 / 12.0 + (z - axis) ** 2) for e, b, h, z in parts)
    curve = 1e6 * v["moment"] / stiffness
    squeezed = parts[0][0] * curve * (axis - parts[0][3])
    pulled = parts[2][0] * curve * (parts[2][3] - axis) if low > 0.0 else 0.0
    bent = v["rib_modulus"] * curve * max(abs(axis - top), abs(top + deep - axis))
    glue = glue_use = 0.0
    for e, b, h, z in (parts[0], parts[2]):
        if h > 0.0:
            stress = 1000.0 * v["shear"] * e * b * h * abs(z - axis) / (stiffness * rib)
            strength = v["rolling_shear_strength"] * min(1.0, 8.0 * sides * h / rib) ** 0.8
            glue, glue_use = max(glue, stress), max(glue_use, stress / strength)
    use = max(
        squeezed / v["sheet_compression_strength"],
        pulled / (v["sheet_tension_strength"] or v["sheet_compression_strength"]),
        bent / v["rib_bending_strength"],
        glue_use,
    )
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "A sheet, the rib or a glue line is not strong enough.")
    return {
        "top_width": upper,
        "bottom_width": lower,
        "stiffness": stiffness / 1e9,
        "axis_depth": axis,
        "top_stress": squeezed,
        "bottom_stress": pulled,
        "rib_stress": bent,
        "glue_stress": glue,
        "glue_use": glue_use,
        "utilization": use,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Glued panel with thin flanges on ribs (Eurocode 5)",
        version="1.0.0",
        summary="Effective width of the sheets glued to timber ribs, the stiffness of one rib with them, and the stresses in the sheets, the rib and the glue lines.",
        keywords=(
            "thin-flanged beam",
            "stressed skin panel",
            "effective flange width",
            "shear lag",
            "plate buckling",
            "ribbed panel",
            "薄翼缘梁",
            "肋梁",
            "有效宽度",
            "应力蒙皮板",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "sheet",
                "Material of the sheets. For plywood the direction of the outer plies to the ribs.",
                kind="choice",
                choices=("plywood_parallel", "plywood_perpendicular", "osb", "particleboard_fibreboard"),
            ),
            Param(
                "rib",
                "inner: sheets on both sides. edge: sheet on one side.",
                kind="choice",
                choices=("inner", "edge"),
                required=False,
                default="inner",
                default_reason="inner rib",
            ),
            Param("span", "Span.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "clear_spacing",
                "Clear distance between the ribs.",
                unit="mm",
                symbol="b_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("rib_width", "Width of a rib.", unit="mm", symbol="b_w", hard_min=0.0, hard_min_exclusive=True),
            Param("rib_depth", "Depth of a rib.", unit="mm", symbol="h_w", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "top_thickness",
                "Thickness of the top sheet, which is compressed.",
                unit="mm",
                symbol="h_f,c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bottom_thickness",
                "Thickness of the bottom sheet, 0 without one.",
                unit="mm",
                symbol="h_f,t",
                required=False,
                default=0.0,
                default_reason="no bottom sheet",
                hard_min=0.0,
            ),
            Param(
                "top_modulus",
                "Modulus of elasticity of the top sheet along the ribs.",
                unit="MPa",
                symbol="E_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bottom_modulus",
                "Modulus of elasticity of the bottom sheet along the ribs. Without it that of the top sheet.",
                unit="MPa",
                symbol="E_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rib_modulus",
                "Modulus of elasticity of the ribs.",
                unit="MPa",
                symbol="E_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment", "Design moment on one rib.", unit="kN*m", symbol="M_d", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("shear", "Design shear force on one rib.", unit="kN", symbol="V_d", hard_min=0.0),
            Param(
                "sheet_compression_strength",
                "Design compressive strength of the top sheet.",
                unit="MPa",
                symbol="f_f,c,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sheet_tension_strength",
                "Design tensile strength of the bottom sheet. Without it that in compression.",
                unit="MPa",
                symbol="f_f,t,d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rolling_shear_strength",
                "Design planar (rolling) shear strength of the sheets.",
                unit="MPa",
                symbol="f_v,90,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rib_bending_strength",
                "Design bending strength of the ribs.",
                unit="MPa",
                symbol="f_m,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("top_width", "Effective width of the top sheet with the rib.", "mm", "b_ef,c"),
            Output("bottom_width", "The same of the bottom sheet, 0 without one.", "mm", "b_ef,t"),
            Output("stiffness", "Effective bending stiffness of one rib with its sheets.", "kN*m**2", "EI_ef"),
            Output("axis_depth", "Depth of the neutral axis below the top.", "mm", "z_0"),
            Output("top_stress", "Mean compression in the top sheet.", "MPa", "σ_f,c"),
            Output("bottom_stress", "Mean tension in the bottom sheet.", "MPa", "σ_f,t"),
            Output("rib_stress", "Largest bending stress in the rib.", "MPa", "σ_w"),
            Output("glue_stress", "Largest shear stress between a sheet and the rib.", "MPa", "τ_g"),
            Output("glue_use", "Utilization of the glue lines.", "1", "U_g"),
            Output("utilization", "Largest utilization.", "1", "U"),
        ),
        formulas=(
            "b_ef = b_c,ef + b_w (inner), 0.5·b_c,ef + b_w (edge)",
            "b_c,ef = min(b_f, k_s·l, k_b·h_f,c), b_t,ef = min(b_f, k_s·l)",
            "k_s = 0.1 (plywood), 0.15 (OSB), 0.2 (other); k_b = 20, 25, 25, 30",
            "EI_ef = Σ(E_i·I_i + E_i·A_i·(z_i - z_0)²)",
            "σ_i = E_i·M_d·|z_i - z_0|/EI_ef",
            "τ_g = V_d·E_f·A_f·|z_f - z_0|/(EI_ef·b_w)",
            "τ_g ≤ f_v,90,d·min(1, (k_n·h_f/b_w)^0.8), k_n = 8 (inner), 4 (edge)",
        ),
        assumptions=(
            "Sheets and ribs are glued along their full length, and strain is linear over the depth.",
            "The moment compresses the top sheet.",
        ),
        limitations=(
            EC5_SCOPE,
            "Nailed or screwed sheets slip: take mechanical/J-6503 for them.",
            "The sheet also spans between the ribs under the load on it. That bending is not covered.",
            "The rib is a beam with axial force once it has a sheet on one side; its bending stress at the edge is held against the bending strength alone.",
            "Splices of the sheets and the final state with creep need their own checks.",
        ),
        sources=(en1995("9.1.2, Table 9.1", "Equations 9.12 to 9.16."),),
        related=(
            "mechanical/J-6501",
            "mechanical/J-6503",
            "mechanical/J-8201",
        ),
        formula=_formula,
    )
)
