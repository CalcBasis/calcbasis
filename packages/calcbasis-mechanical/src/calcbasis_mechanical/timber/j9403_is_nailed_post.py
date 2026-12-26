"""mechanical/J-9403 — nailed timber post for an overhead line (IS 7683)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, TIMBER_STATICS, is883, is7683, missing, scope_error

CALC_ID = "mechanical/J-9403"


def _formula(v, ctx):
    wide, flange, deep, web = v["flange_width"], v["flange_thickness"], v["web_depth"], v["web_thickness"]
    if web > wide:
        raise scope_error(CALC_ID, "the web is thicker than the flange is wide.", "Check the section.")
    if v["force_height"] > v["height"]:
        raise scope_error(CALC_ID, "the wires hang above the post.", "Check force_height and height.")
    if v["axial_load"] > 0.0 and v["axial_strength"] is None:
        raise missing(
            CALC_ID, "a load down the post needs axial_strength.", "Give the permissible stress with buckling."
        )
    whole = deep + 2.0 * flange
    inertia = (wide * whole**3 - (wide - web) * deep**3) / 12.0
    modulus = 2.0 * inertia / whole
    moment = v["top_force"] * v["force_height"] + v["wind"] * v["height"] ** 2 / 2.0
    shear = v["top_force"] + v["wind"] * v["height"]
    bending = 1e6 * moment / modulus
    axial = 1000.0 * v["axial_load"] / (2.0 * wide * flange + web * deep)
    use = bending / v["bending_strength"]
    if v["axial_load"] > 0.0:
        use += axial / v["axial_strength"]
    if min(flange, web) < 45.0 * (1.0 - 1e-9):
        ctx.warn("thin_boards", "The boards should be at least 45 mm thick (4.1).")
    if use > 1.0:
        ctx.warn("overloaded", "The post is not strong enough.")
    first = wide * flange * (deep + flange) / 2.0
    return {
        "utilization": use,
        "moment": moment,
        "bending_stress": bending,
        "section_modulus": modulus,
        "needed_modulus": 1e6 * moment / v["bending_strength"],
        "axial_stress": axial,
        "shear": shear,
        "nail_spacing": v["nail_rows"] * v["nail_load"] * inertia / (shear * first),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Nailed timber post for an overhead line (IS 7683)",
        version="1.0.0",
        summary="Bending of an I-shaped post that is nailed together from small boards for a low voltage line, the nails between web and flanges, and the added load at an angle of the line.",
        keywords=(
            "nailed post",
            "built-up post",
            "I section",
            "overhead line",
            "distribution pole",
            "钉合木电杆",
            "工字形截面",
            "低压线路",
            "钉距",
            "timber",
            "木结构",
            "IS 7683",
            "India",
        ),
        inputs=(
            Param(
                "top_force",
                "Level force of the wires, working load.",
                unit="kN",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force_height",
                "Height of that force above the ground.",
                unit="m",
                symbol="h_F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wind", "Wind on the post for each metre of height.", unit="kN/m", symbol="w", hard_min=0.0),
            Param(
                "height",
                "Height of the post above the ground.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_width",
                "Width of a flange, across the bending direction.",
                unit="mm",
                symbol="b_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_thickness",
                "Thickness of a flange.",
                unit="mm",
                symbol="t_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_depth",
                "Depth of the web between the flanges.",
                unit="mm",
                symbol="h_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "bending_strength",
                "Permissible bending stress.",
                unit="MPa",
                symbol="f_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nail_load",
                "Permissible load of one nail in one shear plane.",
                unit="kN",
                symbol="P_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("nail_rows", "Nails side by side at each place of a flange.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "axial_load",
                "Load down the post at an angle of the line, from its stay.",
                unit="kN",
                symbol="N",
                required=False,
                default=0.0,
                default_reason="straight line",
                hard_min=0.0,
            ),
            Param(
                "axial_strength",
                "Permissible compression with buckling, for example from mechanical/J-6605.",
                unit="MPa",
                symbol="f_ac",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization, the largest of the checks. Safe up to 1.", "1", "u"),
            Output("moment", "Moment at the ground.", "kN*m", "M"),
            Output("bending_stress", "Bending stress at the outer face.", "MPa", "σ_b"),
            Output("section_modulus", "Section modulus.", "mm**3", "Z"),
            Output("needed_modulus", "Section modulus that the moment needs.", "mm**3", "Z_n"),
            Output("axial_stress", "Compression from the load down the post.", "MPa", "σ_c"),
            Output("shear", "Shear at the ground.", "kN", "V"),
            Output("nail_spacing", "Largest distance of the nails up the post.", "mm", "s_n"),
        ),
        formulas=(
            "M = F·h_F + w·H²/2 ≤ f_b·Z",
            "I = (b_f·h³ - (b_f - t_w)·h_w³)/12, h = h_w + 2·t_f, Z = 2·I/h",
            "s_n = n·P_n·I/(V·S_f), S_f = b_f·t_f·(h_w + t_f)/2; σ_c/f_ac + σ_b/f_b ≤ 1",
        ),
        assumptions=(
            "The post is fixed in the ground and free at the top. Web and flanges work together without slip, as the simple formula M = f·Z of the code implies.",
            "The boards are whole where the moment is largest. Splices lie higher up.",
        ),
        limitations=(
            IS_SCOPE,
            "Follows IS 7683:1975, which refers to older editions of IS 883 and IS 4983.",
            "Nail slip makes the post softer than this, and splices in web and flanges need their own nails, see mechanical/J-7401.",
        ),
        sources=(
            is7683("4.1, 5, 6", "Least thickness, loads and the bending formula."),
            is883("7.7", "Bending with compression."),
            TIMBER_STATICS,
        ),
        related=(
            "mechanical/J-9402",
            "mechanical/J-9404",
            "mechanical/J-6608",
            "mechanical/J-7401",
        ),
        formula=_formula,
    )
)
