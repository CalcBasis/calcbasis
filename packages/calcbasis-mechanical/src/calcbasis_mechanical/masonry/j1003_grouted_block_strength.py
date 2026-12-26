"""mechanical/J-1003 — strength and stiffness of grouted concrete block masonry (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALIGNED_BLOCK,
    AREA,
    CONCRETE,
    GROUT,
    REINFORCED,
    SCOPE,
    STAGE,
    adjustment,
    gb50003,
    gb55007,
    jgj14,
    look_up,
    scope_error,
)

CALC_ID = "mechanical/J-1003"


def _formula(v, ctx):
    plain = look_up(CALC_ID, ALIGNED_BLOCK, v["block_grade"], v["mortar"])
    grade = float(v["grout"][2:])
    least = 1.5 * float(v["block_grade"][2:])
    if grade < least:
        raise scope_error(
            CALC_ID,
            f"grout {v['grout']} is weaker than 1.5 times the grade of the blocks ({least:g}).",
            "Use a stronger grout or weaker blocks.",
        )
    concrete = CONCRETE["C" + v["grout"][2:]][0]
    share = v["void_ratio"] * v["grouted_share"]
    full = plain + 0.6 * share * concrete
    strength = min(full, 2.0 * plain)
    if full > 2.0 * plain:
        ctx.warn(
            "strength_limited", "Twice the strength without grout governs. A stronger grout or more of it adds nothing."
        )
    if v["mortar"] == "M5":
        ctx.warn(
            "weak_mortar",
            "GB 55007, 3.3.1 asks for at least Mb7.5 in masonry of concrete blocks, Mb10 when reinforced.",
        )
    factor = adjustment(CALC_ID, v, 0.9)
    return {
        "strength": factor * strength,
        "shear_strength": factor * 0.20 * strength**0.55,
        "block_strength": plain,
        "grout_strength": concrete,
        "area_ratio": share,
        "unlimited_strength": full,
        "elastic_modulus": 2000.0 * strength,
        "shear_modulus": 800.0 * strength,
        "adjustment": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Strength and stiffness of grouted concrete block masonry (GB 50003)",
        version="1.0.0",
        summary="Compressive strength, shear strength, elastic modulus and shear modulus of hollow concrete block masonry whose cavities are filled with grout, from the grades of block, mortar and grout and the share of filled cavities.",
        keywords=(
            "grouted masonry",
            "reinforced block masonry",
            "grout",
            "concrete block",
            "shear strength",
            "elastic modulus",
            "灌孔砌体",
            "灌孔混凝土",
            "灌孔率",
            "抗剪强度",
            "弹性模量",
            "配筋砌块砌体",
            "Cb20",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "block_grade",
                "Strength grade of the blocks.",
                kind="choice",
                choices=("MU20", "MU15", "MU10", "MU7.5", "MU5"),
            ),
            Param(
                "mortar", "Strength grade Mb of the mortar.", kind="choice", choices=("M20", "M15", "M10", "M7.5", "M5")
            ),
            Param(
                "grout",
                "Strength grade of the grout. It has the strength of concrete of the same number.",
                kind="choice",
                choices=GROUT,
            ),
            Param(
                "void_ratio",
                "Share of the cavities in the gross area of the block, 0.46 to 0.49 for the usual block of 390 by 190 by 190 mm.",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.7,
            ),
            Param(
                "grouted_share",
                "Share of the cavities that are filled with grout, at least 0.33.",
                symbol="ρ",
                hard_min=0.33,
                hard_max=1.0,
                range_reason="GB 55007, 3.4.3 asks for at least 33 %",
            ),
            AREA,
            REINFORCED,
            STAGE,
        ),
        outputs=(
            Output(
                "strength",
                "Design compressive strength of the grouted masonry with the adjustment factor.",
                "MPa",
                "f_g",
            ),
            Output(
                "shear_strength",
                "Design shear strength of the grouted masonry with the adjustment factor.",
                "MPa",
                "f_vg",
            ),
            Output("block_strength", "Strength of the masonry without grout.", "MPa", "f"),
            Output("grout_strength", "Design compressive strength of the grout.", "MPa", "f_c"),
            Output("area_ratio", "Area of the grout over the gross area.", "1", "α"),
            Output(
                "unlimited_strength",
                "Compressive strength before the limit of twice the masonry without grout.",
                "MPa",
                "f_g0",
            ),
            Output("elastic_modulus", "Elastic modulus, from the strength without the adjustment factor.", "MPa", "E"),
            Output("shear_modulus", "Shear modulus.", "MPa", "G"),
            Output("adjustment", "Adjustment factor for section and stage.", "1", "γ_a"),
        ),
        formulas=(
            "f_g0 = f + 0.6·α·f_c, α = δ·ρ",
            "f_g = γ_a·min(f_g0, 2·f)",
            "f_vg = γ_a·0.20·(f_g/γ_a)^0.55",
            "E = 2000·f_g/γ_a, G = 0.4·E",
        ),
        assumptions=(
            "Workmanship class B, for which the tables hold.",
            "Blocks with one row of cavities, laid cavity over cavity.",
        ),
        limitations=(
            SCOPE,
            "Reinforcement is not counted; it belongs to the check of the reinforced wall.",
            "The factors for piers and double leaves of plain block masonry are not applied, since the code gives them for the table without grout.",
        ),
        sources=(
            gb50003(
                "3.2.1, 3.2.2, 3.2.5",
                "Eq. 3.2.1-1, 3.2.1-2 and 3.2.2, limit of twice the strength, and the elastic modulus of 2000·f_g.",
            ),
            gb55007(
                "3.3.2, 3.4.1, 3.4.3",
                "Least grade of the grout, adjustment factors, and least share of filled cavities.",
            ),
            jgj14("Appendix A", "Tables of f_g for a void ratio of 0.49, used to check the results."),
        ),
        related=(
            "mechanical/J-1002",
            "mechanical/J-1006",
            "mechanical/J-2001",
            "mechanical/J-2203",
        ),
        formula=_formula,
    )
)
