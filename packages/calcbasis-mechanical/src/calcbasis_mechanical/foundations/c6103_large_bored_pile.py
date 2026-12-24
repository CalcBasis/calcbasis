"""mechanical/C-6103 — Capacity of large bored piles and belled piles (JGJ 94, JGJ/T 225)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, gb55003, jgj94, jgj225, positive, zero
from ._piles import SAFETY, SCOPE, SOIL_VALUES, TESTS, layers

CALC_ID = "mechanical/C-6103"
_POWER = {"clay_silt": (0.2, 0.25), "sand_gravel": (1.0 / 3.0, 1.0 / 3.0)}  # side, tip


def _formula(v, ctx):
    d = v["shaft_diameter"]
    bell = v["bell_diameter"] if v.get("bell_diameter") is not None else d
    if d < 0.8 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a shaft of {d:g} m is not a large pile.",
            hint="Use C-6101 for piles below 0.8 m.",
        )
    if bell < d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bell is smaller than the shaft.",
            hint="Leave bell_diameter out for a pile without a bell.",
        )
    belled = bell > d * (1.0 + 1e-9)
    if bell > 3.0 * d * (1.0 + 1e-9):
        ctx.warn("bell_too_wide", "The bell is wider than three times the shaft (JGJ 94-2008, 4.1.3).")
    own_tables = v["method"] == "jgjt225"
    if own_tables and not belled:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: JGJ/T 225 is for piles with a bell.",
            hint="Choose method jgj94 for a straight pile.",
        )
    rows = v["layers"]
    shaft = sum(r["thickness"] for r in rows)
    counted = max(shaft - 2.0 * d, 0.0) if belled else shaft
    if own_tables and shaft + v["bell_height"] <= 6.0 * (1.0 + 1e-9):
        counted = 0.0
        ctx.warn(
            "short_pile",
            "The pile is not longer than 6 m, so its side resistance is not counted (JGJ/T 225-2010, 6.2.3).",
        )
    left, side = counted, 0.0
    for r in rows:
        part = min(r["thickness"], left)
        left -= part
        factor = 1.0 if own_tables else (0.8 / d) ** _POWER["sand_gravel" if r["granular"] else "clay_silt"][0]
        side += math.pi * d * part * r["side_resistance"] * factor
    tip_factor = 1.0 if own_tables else (0.8 / bell) ** _POWER[v["tip_soil"]][1]
    area = math.pi * bell**2 / 4.0
    tip = tip_factor * v["tip_resistance"] * area
    total = side + tip
    result = {}
    if own_tables:
        capacity = total
    else:
        capacity = total / v["safety_factor"]
        result["ultimate_capacity"] = total
    if v.get("load") is not None:
        use = 100.0 * v["load"] / capacity
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the characteristic capacity.")
    return {
        "capacity": capacity,
        **result,
        "side_part": side,
        "tip_part": tip,
        "tip_share": 100.0 * tip / total,
        "tip_factor": tip_factor,
        "clay_side_factor": 1.0 if own_tables else (0.8 / d) ** 0.2,
        "sand_side_factor": 1.0 if own_tables else (0.8 / d) ** (1.0 / 3.0),
        "counted_length": counted,
        "tip_area": area,
        "bell_ratio": bell / d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Capacity of large bored piles and belled piles (JGJ 94, JGJ/T 225)",
        version="1.0.0",
        summary="Capacity of a bored pile of 0.8 m or more, with or without a bell, with the size factors of JGJ 94-2008, 5.3.6, or with the characteristic values of JGJ/T 225-2010, 6.2.3.",
        keywords=(
            "large diameter pile",
            "belled pile",
            "underreamed pile",
            "size effect",
            "bored pile capacity",
            "大直径桩",
            "扩底桩",
            "尺寸效应系数",
            "人工挖孔桩",
            "扩底直径",
            "JGJ 94",
            "JGJ/T 225",
        ),
        inputs=(
            Param(
                "method",
                "jgj94: ultimate resistances with size factors. jgjt225: characteristic resistances of JGJ/T 225 for the real bell diameter, without size factors.",
                kind="choice",
                choices=("jgj94", "jgjt225"),
                default="jgj94",
                default_reason="it covers piles with and without a bell",
            ),
            positive("shaft_diameter", "Diameter of the shaft.", "m", "d"),
            positive("bell_diameter", "Diameter of the bell. Leave it out for a straight pile.", "m", "D", False),
            layers(
                "Side resistance of this layer: ultimate for jgj94, characteristic for jgjt225.",
                Param(
                    "granular",
                    "Kind of soil, for the size factor: 1 for sand and gravel, 0 for clay and silt.",
                    symbol="g_i",
                    whole=True,
                    default=1.0,
                    default_reason="sand and gravel give the smaller factor",
                    hard_min=0.0,
                    hard_max=1.0,
                ),
                reach="along the shaft, from the head down to the start of the bell",
            ),
            positive(
                "tip_resistance",
                "Tip resistance. For jgj94 the ultimate value of a pile of 0.8 m, for jgjt225 the characteristic value for this bell.",
                "kPa",
                "q_p",
            ),
            Param(
                "tip_soil",
                "Kind of soil at the tip, for the size factor.",
                kind="choice",
                choices=("clay_silt", "sand_gravel"),
            ),
            zero(
                "bell_height",
                "Height of the bell. Only used to find piles that are not longer than 6 m in jgjt225.",
                "m",
                "h_c",
                "the length of the shaft counts alone",
            ),
            SAFETY,
            positive("load", "Characteristic load on the pile, for a check.", "kN", "N_k", False),
        ),
        outputs=(
            Output("capacity", "Characteristic capacity.", "kN", "R_a"),
            Output("ultimate_capacity", "Ultimate capacity (jgj94).", "kN", "Q_uk"),
            Output("utilization", "Load over the characteristic capacity.", "percent", "η"),
            Output("side_part", "Part of the shaft.", "kN", "Q_s"),
            Output("tip_part", "Part of the tip.", "kN", "Q_p"),
            Output("tip_share", "Part of the tip in the whole capacity.", "percent", "α_p"),
            Output("tip_factor", "Size factor of the tip.", "1", "ψ_p"),
            Output("clay_side_factor", "Size factor of the shaft in clay and silt.", "1", "ψ_c"),
            Output("sand_side_factor", "Size factor of the shaft in sand and gravel.", "1", "ψ_s"),
            Output("counted_length", "Length of the shaft that counts for the side resistance.", "m", "l_s"),
            Output("tip_area", "Area of the tip.", "m**2", "A_p"),
            Output("bell_ratio", "Diameter of the bell over the shaft.", "1", "D/d"),
        ),
        formulas=(
            "Q_s = π·d·Σ ψ_si·q_si·l_i, Q_p = ψ_p·q_p·A_p, A_p = π·D²/4",
            "clay, silt: ψ_c = (0.8/d)^(1/5), ψ_p = (0.8/D)^(1/4)",
            "sand, gravel: ψ_s = (0.8/d)^(1/3), ψ_p = (0.8/D)^(1/3)",
            "jgj94: Q_uk = Q_s + Q_p, R_a = Q_uk/K",
            "jgjt225: all ψ = 1, R_a = Q_s + Q_p",
            "with a bell the last 2·d of the shaft do not count, l_s = Σ l_i − 2·d",
        ),
        assumptions=(
            "Diameters are in metres in the size factors.",
            "The bell stands on the bearing layer with its full area.",
        ),
        limitations=(
            SCOPE,
            SOIL_VALUES,
            TESTS,
            "Below the bell the soil must stay good for some depth. A weak layer there needs its own check.",
            "For a dug pile with a rammed concrete lining the code takes the outer diameter of the lining for the perimeter. This is not included.",
            "In soft or fresh soil, in soil that can liquefy and in fill, set side_resistance to zero, as JGJ/T 225 asks.",
        ),
        sources=(
            jgj94("5.3.6, Table 5.3.6-2, 4.1.3", "Size factors; no friction on 2·d above a bell; largest bell."),
            jgj225("6.2.3 with commentary", "Characteristic capacity of belled piles; short piles."),
            gb55003("5.2.4, 5.2.5", "Characteristic capacity; load tests."),
            gb50007("8.5.3", "A bell of at most three shaft diameters."),
        ),
        related=(
            "mechanical/C-6101",
            "mechanical/C-6105",
            "mechanical/C-6002",
            "mechanical/C-6004",
        ),
        formula=_formula,
    )
)
