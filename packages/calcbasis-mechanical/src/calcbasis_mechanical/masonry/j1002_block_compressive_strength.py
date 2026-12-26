"""mechanical/J-1002 — compressive strength of concrete block masonry (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALIGNED_BLOCK,
    AREA,
    LIGHT_BLOCK,
    REINFORCED,
    SCOPE,
    STAGE,
    WORKMANSHIP,
    adjustment,
    gb50003,
    gb55007,
    jgj14,
    look_up,
    workmanship_factor,
    wrong,
)

CALC_ID = "mechanical/J-1002"


FORMS = {
    "aligned": {"wall": 1.0, "pier": 0.7, "double": 0.7, "t_section": 0.85},
    "light_multi_row": {"wall": 1.0, "double": 0.8},
}


def _formula(v, ctx):
    forms = FORMS[v["block"]]
    if v["form"] not in forms:
        raise wrong(
            CALC_ID,
            f"the code gives no factor for {v['form']} with {v['block']} blocks.",
            f"It has {', '.join(forms)}.",
        )
    table = look_up(CALC_ID, ALIGNED_BLOCK if v["block"] == "aligned" else LIGHT_BLOCK, v["block_grade"], v["mortar"])
    shape = forms[v["form"]]
    grade = workmanship_factor(CALC_ID, v, ctx)
    factor = adjustment(CALC_ID, v, 0.9)
    if v["mortar"] == "M5":
        ctx.warn("weak_mortar", "GB 55007, 3.3.1 asks for at least Mb7.5 in masonry of concrete blocks.")
    return {
        "strength": factor * grade * shape * table,
        "table_strength": table,
        "characteristic_strength": 1.6 * shape * table,
        "adjustment": factor,
        "material_factor": 1.6 / grade,
        "form_factor": shape,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compressive strength of concrete block masonry (GB 50003)",
        version="1.0.0",
        summary="Design and characteristic compressive strength of masonry of hollow concrete blocks and lightweight aggregate blocks, with the factors for piers, double leaves, T sections, small sections, cement mortar and the class of workmanship.",
        keywords=(
            "concrete block masonry",
            "hollow block",
            "lightweight aggregate block",
            "compressive strength",
            "small block",
            "砌块砌体",
            "混凝土小型空心砌块",
            "轻集料混凝土砌块",
            "抗压强度设计值",
            "单排孔",
            "多排孔",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "block",
                "aligned: blocks with one row of cavities, laid cavity over cavity, of normal or lightweight concrete. light_multi_row: lightweight aggregate blocks (scoria, pumice, ceramsite) with two or more rows of cavities.",
                kind="choice",
                choices=("aligned", "light_multi_row"),
            ),
            Param(
                "block_grade",
                "Strength grade of the blocks.",
                kind="choice",
                choices=("MU20", "MU15", "MU10", "MU7.5", "MU5", "MU3.5"),
            ),
            Param(
                "mortar",
                "Strength grade Mb of the mortar. fresh: mortar that has not hardened yet.",
                kind="choice",
                choices=("M20", "M15", "M10", "M7.5", "M5", "fresh"),
            ),
            Param(
                "form",
                "wall: single leaf. pier: free standing pier of aligned blocks. double: two leaves across the thickness. t_section: wall or pier of aligned blocks with a flange.",
                kind="choice",
                choices=("wall", "pier", "double", "t_section"),
                required=False,
                default="wall",
                default_reason="the plain wall",
            ),
            WORKMANSHIP,
            AREA,
            REINFORCED,
            STAGE,
        ),
        outputs=(
            Output("strength", "Design compressive strength with all factors.", "MPa", "f"),
            Output("table_strength", "Value of the table for class B.", "MPa", "f_B"),
            Output(
                "characteristic_strength",
                "Characteristic compressive strength, before the adjustment factor.",
                "MPa",
                "f_k",
            ),
            Output("adjustment", "Adjustment factor for section and stage.", "1", "γ_a"),
            Output("material_factor", "Partial factor of the material for the class of workmanship.", "1", "γ_f"),
            Output("form_factor", "Factor for piers, double leaves and T sections.", "1", "k_s"),
        ),
        formulas=(
            "f = γ_a·f_k/γ_f",
            "f_k = 1.6·k_s·f_B",
            "aligned: k_s = 0.7 for piers and double leaves, 0.85 for T sections. light_multi_row: k_s = 0.8 for double leaves",
            "γ_a = A + 0.7 for A < 0.3 m², reinforced: A + 0.8 for A < 0.2 m²; times 1.1 for the building stage",
        ),
        assumptions=(
            "The strength holds for the gross section, cavities included, at an age of 28 days.",
            "If several factors apply they are multiplied.",
        ),
        limitations=(
            SCOPE,
            "Blocks with one row of cavities must stand cavity over cavity. The code gives no values for blocks that are laid otherwise.",
            "JGJ/T 14 uses the same table for normal concrete blocks with two or more rows of cavities, and light blocks with up to 35 % of cavities.",
            "Grouted blocks are in mechanical/J-1003.",
        ),
        sources=(
            gb50003("3.2.1, 3.2.3", "Tables 3.2.1-4 and 3.2.1-5 with their notes, and the adjustment factors."),
            gb55007(
                "2.0.4, 2.0.7, 3.3.1, 3.4.1", "Partial factors, least mortar grade and adjustment factors in force."
            ),
            jgj14("3.2.1, 3.2.3", "Which blocks use which table; no class C for reinforced masonry."),
        ),
        related=(
            "mechanical/J-1003",
            "mechanical/J-1005",
            "mechanical/J-1006",
            "mechanical/J-2001",
        ),
        formula=_formula,
    )
)
