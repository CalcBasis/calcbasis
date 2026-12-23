"""mechanical/G-7134 — deflection of a sheathed cold-formed steel shear wall, AISI S400-20 E1.4.1.4 and E2.4.1.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, G_STEEL, s400

CALC_ID = "mechanical/G-7134"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
WOOD = {"plywood": (1.85, 2.35), "osb_or_canadian_softwood_plywood": (1.05, 1.91)}  # ρ, β in N/mm^1.5


def _formula(v, ctx):
    h, b, t = v["wall_height"] * 1e3, v["wall_length"] * 1e3, v["sheathing_thickness"]
    unit = v["shear_force"] * 1e3 / b
    steel = v["sheathing"] == "steel_sheet"
    needed = "sheet_yield" if steel else "shear_modulus"
    if v[needed] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {needed} is needed for this sheathing. No result is returned.",
            hint="Enter the yield stress of a steel sheet, or the shear modulus of a wood panel from its product standard.",
        )
    if steel:
        rho, beta = 0.075 * t / 0.457, 1.01 * t / 0.457
        modulus, w4 = v["shear_modulus"] or G_STEEL, math.sqrt(227.5 / v["sheet_yield"])
    else:
        (rho, beta), modulus, w4 = WOOD[v["sheathing"]], v["shear_modulus"], 1.0
    w1, w2, w3 = v["fastener_spacing"] / 152.4, 0.838 / v["stud_thickness"], math.sqrt(h / b / 2.0)
    bending = 2.0 * unit * h**3 / (3.0 * E_STEEL * v["chord_area"] * b)
    shear = w1 * w2 * unit * h / (rho * modulus * t)
    slip = w1**1.25 * w2 * w3 * w4 * (unit / beta) ** 2
    uplift = h / b * v["anchor_deformation"]
    total = bending + shear + slip + uplift
    if v["nominal_unit_strength"] is not None and unit > v["nominal_unit_strength"]:
        ctx.warn("above_nominal", "The shear is above the nominal strength. The equation does not hold there.")
    if h / b > 4.0:
        ctx.warn("slender_wall", "The wall is more than four times as high as long, outside the walls of the standard.")
    out = {
        "deflection": total,
        "drift_ratio": total / h,
        "unit_shear": unit,
        "bending_part": bending,
        "shear_part": shear,
        "nonlinear_part": slip,
        "anchorage_part": uplift,
    }
    if v["amplification"] is not None:
        out["amplified_deflection"] = v["amplification"] * total
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel shear wall with wood panels or steel sheet: deflection (AISI S400)",
        version="1.0.0",
        summary=(
            "Lateral deflection at the top of a blocked shear wall of cold-formed steel studs, with its four parts: chords, "
            "sheathing, fastener slip and hold-downs."
        ),
        keywords=(
            "cold-formed steel shear wall deflection",
            "shear wall drift light frame wood structural panel steel studs",
            "AISI S400 E1.4.1.4 design deflection",
            "hold-down deformation shear wall drift",
            "冷弯薄壁型钢 剪力墙 侧移",
            "轻钢龙骨 剪力墙 OSB 胶合板 位移",
            "AISI S400 剪力墙 变形计算",
        ),
        inputs=(
            Param(
                "sheathing",
                "Steel sheet, plywood other than Canadian softwood plywood, or OSB and Canadian softwood plywood.",
                kind="choice",
                choices=("steel_sheet", *WOOD),
            ),
            Param("shear_force", "Lateral force on the wall.", unit="kN", symbol="V", **_POS),
            Param("wall_height", "Height of the wall.", unit="m", symbol="h", **_POS),
            Param("wall_length", "Length of the wall.", unit="m", symbol="b", **_POS),
            Param("chord_area", "Gross area of one chord (end stud).", unit="mm^2", symbol="A_c", **_POS),
            Param("stud_thickness", "Designation thickness of the studs.", unit="mm", symbol="t_st", **_POS),
            Param("sheathing_thickness", "Nominal thickness of the panel.", unit="mm", symbol="t_s", **_POS),
            Param("fastener_spacing", "Greatest fastener spacing at the panel edges.", unit="mm", symbol="s", **_POS),
            Param(
                "anchor_deformation",
                "Vertical deformation of the hold-down and anchorage at this load.",
                unit="mm",
                symbol="δ_a",
                hard_min=0.0,
            ),
            Param(
                "shear_modulus",
                "Shear modulus of the sheathing. Needed for wood panels; 78 000 MPa when left out for steel.",
                unit="MPa",
                symbol="G",
                required=False,
                **_POS,
            ),
            Param("sheet_yield", "Yield stress of the steel sheet.", unit="MPa", symbol="F_y", required=False, **_POS),
            Param(
                "nominal_unit_strength",
                "Nominal shear strength per length, to check that the equation holds.",
                unit="kN/m",
                symbol="v_n",
                required=False,
                **_POS,
            ),
            Param(
                "amplification",
                "Deflection amplification factor of the building code, over the importance factor.",
                unit="1",
                symbol="C_d",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("deflection", "Lateral deflection at the top.", "mm", "δ"),
            Output("drift_ratio", "Deflection over height.", "1", "δ/h"),
            Output("amplified_deflection", "Deflection times the amplification factor.", "mm", "δ_x"),
            Output("unit_shear", "Shear per length.", "kN/m", "v", intermediate=True),
            Output("bending_part", "Part from the chords.", "mm", "δ_1", intermediate=True),
            Output("shear_part", "Part from shear in the sheathing.", "mm", "δ_2", intermediate=True),
            Output("nonlinear_part", "Part from slip and other nonlinear effects.", "mm", "δ_3", intermediate=True),
            Output("anchorage_part", "Part from the hold-down.", "mm", "δ_4", intermediate=True),
        ),
        formulas=(
            "δ = δ_1 + δ_2 + δ_3 + δ_4, v = V/b",
            "δ_1 = 2·v·h³/(3·E·A_c·b)",
            "δ_2 = ω_1·ω_2·v·h/(ρ·G·t_s)",
            "δ_3 = ω_1^1.25·ω_2·ω_3·ω_4·(v/β)²",
            "δ_4 = (h/b)·δ_a",
            "ω_1 = s/152.4, ω_2 = 0.838/t_st, ω_3 = √((h/b)/2)",
            "Steel: ω_4 = √(227.5/F_y), β = 1.01·t_s/0.457, ρ = 0.075·t_s/0.457",
            "Wood: ω_4 = 1; plywood β = 2.35, ρ = 1.85; OSB and CSP β = 1.91, ρ = 1.05",
        ),
        assumptions=(
            "E = 203 000 MPa. Lengths in mm, v in N/mm and β in N/mm^1.5 give δ in mm.",
            "The factors ω, β and ρ come from tests on single walls (Type I), as the commentary to the standard states.",
        ),
        limitations=(
            "Blocked walls without openings, and shear up to the nominal strength.",
            "Not for walls with openings (Type II), gypsum board or strap bracing.",
            "The hold-down deformation is an input from its product report.",
        ),
        sources=(s400("E1.4.1.4, E2.4.1.4"),),
        related=("mechanical/G-7133", "mechanical/G-7135", "mechanical/G-7114"),
        formula=_formula,
    )
)
