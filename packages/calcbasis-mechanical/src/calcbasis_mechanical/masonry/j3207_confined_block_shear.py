"""mechanical/J-3207 — shear of a confined concrete block wall with core columns (JGJ 13)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CORE_CONCRETE, CORE_GRADE, jgj13, overloaded, wrong

CALC_ID = "mechanical/J-3207"


def _formula(v, ctx):
    count, area = v["cores"], 1000.0 * v["length"] * v["thickness"]
    if count > v["cavities"]:
        raise wrong(CALC_ID, "there are more grouted cavities than cavities.", "Check cores and cavities.")
    if count * v["core_area"] >= area:
        raise wrong(CALC_ID, "the cores are as large as the wall.", "Give the section of one cavity.")
    filling = count / v["cavities"]
    factor = 0.0 if filling < 0.15 else 1.0 if filling < 0.25 else 1.10 if filling < 0.5 else 1.15
    if count > 0 and factor == 0.0:
        ctx.warn("few_cores", "Less than 15 % of the cavities are grouted, and the core columns do not count.")
    core = 0.3 * CORE_CONCRETE[v["concrete"]] * v["core_area"] + 0.05 * v["bar_strength"] * v["core_bars"]
    masonry, cores = v["shear_strength"] * area / 1000.0, factor * count * core / 1000.0
    return {
        "capacity": masonry + cores,
        "utilization": overloaded(v, ctx, masonry + cores),
        "masonry_part": masonry,
        "core_part": cores,
        "core_factor": factor,
        "filling": filling,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear of a confined concrete block wall with core columns (JGJ 13)",
        version="1.0.0",
        summary="Shear force that a wall of hollow concrete blocks carries under static load with grouted and reinforced core columns.",
        keywords=(
            "confined masonry",
            "concrete block wall",
            "shear",
            "core column",
            "grouted cavities",
            "约束砌体",
            "混凝土砌块墙",
            "受剪承载力",
            "芯柱",
            "填孔率",
            "JGJ 13",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "force", "Design shear force in the wall.", unit="kN", symbol="V", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "shear_strength",
                "Design shear strength of the masonry (mechanical/J-1003).",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of the wall.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "cores", "Number of grouted cavities, with those in tie columns.", symbol="n", hard_min=0.0, whole=True
            ),
            Param("cavities", "Number of all cavities along the wall.", symbol="n_o", hard_min=1.0, whole=True),
            Param(
                "core_area",
                "Section of one grouted cavity.",
                unit="mm**2",
                symbol="A_c1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("core_bars", "Area of the bar in one grouted cavity.", unit="mm**2", symbol="A_s1", hard_min=0.0),
            CORE_GRADE,
            Param(
                "bar_strength",
                "Design strength of these bars.",
                unit="MPa",
                symbol="f_y",
                required=False,
                default=360.0,
                default_reason="HRB400 bars",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("capacity", "Shear force that the wall carries.", "kN", "V_u"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("masonry_part", "Part of the blockwork.", "kN", "V_m"),
            Output("core_part", "Part of the core columns.", "kN", "V_c"),
            Output("core_factor", "Factor for the core columns.", "1", "ζ_c"),
            Output("filling", "Grouted cavities over all cavities.", "1", "ρ_c"),
        ),
        formulas=(
            "V ≤ V_u = f_v·A + ζ_c·(0.3·f_t·A_c + 0.05·f_y·A_s)",
            "ζ_c = 0 (ρ_c < 0.15), 1.0 (< 0.25), 1.10 (< 0.5), 1.15 (≥ 0.5)",
            "ρ_c = n/n_o, A_c = n·A_c1, A_s = n·A_s1, A = l·h",
        ),
        assumptions=(
            "The core columns run through all storeys and end in tie beams.",
            "A tie column counts as cavities: give its concrete and bars through an equal number of cores.",
        ),
        limitations=(
            "Follows JGJ 13-2014 for static loads. For earthquakes use mechanical/J-4006.",
            "The standard adds no help from the vertical load and none from bars in the joints.",
            "For walls with all cavities grouted and reinforced both ways use mechanical/J-3304.",
        ),
        sources=(jgj13("4.2.4", "Equation 4.2.4 and Table 4.2.4."),),
        related=(
            "mechanical/J-1003",
            "mechanical/J-3206",
            "mechanical/J-3304",
            "mechanical/J-4006",
        ),
        formula=_formula,
    )
)
