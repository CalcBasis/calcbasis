"""mechanical/C-6207 — Pile group in compression: efficiency and block failure (FHWA GEC 12)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec12, positive
from ._piles import FACTOR, FS, usable

CALC_ID = "mechanical/C-6207"
SCOPE = "Follows FHWA GEC 12 (2016). The AASHTO specifications decide for a project in the United States."
_SOFT = 95.76  # 2 ksf, kPa


def _formula(v, ctx):
    soil, count, single = v["soil"], v["pile_count"], v["pile_resistance"]
    ratio = v["spacing"] / v["pile_size"]
    if ratio < 2.5 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the piles stand {ratio:.3g} pile sizes apart, less than 2.5.",
            hint="AASHTO does not allow a smaller distance.",
        )
    if ratio < 3.0 * (1.0 - 1e-9) or (soil == "clay" and v["spacing"] < 0.9144 * (1.0 - 1e-9)):
        ctx.warn(
            "close_piles", "GEC 12 asks for three pile sizes between the centres, and in clay for 3 ft (0.914 m) too."
        )
    side, base = v.get("side_strength"), v.get("base_strength")
    efficiency = 1.0
    if soil == "clay" and side is not None and side < _SOFT * (1.0 - 1e-9) and v["cap_contact"] == "no":
        efficiency = min(0.65 + 0.35 * (ratio - 2.5) / 3.5, 1.0)
    piles = efficiency * count * single
    result = {}
    total = piles
    if soil != "sand":
        if None in (side, base, v.get("group_width"), v.get("group_length"), v.get("pile_length")):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the block needs side_strength, base_strength, group_width, group_length and pile_length.",
                hint="Only a group in sand without a weak layer below goes without the block.",
            )
        b, z = sorted((v["group_width"], v["group_length"]))
        d = v["pile_length"]
        nc = min(5.0 * (1.0 + d / (5.0 * b)) * (1.0 + b / (5.0 * z)), 9.0)
        block_side, block_base = 2.0 * d * (b + z) * side, b * z * base * nc
        block = block_side + block_base
        total = min(piles, block)
        result = {"block_resistance": block, "block_side": block_side, "block_base": block_base, "bearing_factor": nc}
        if block < piles:
            ctx.warn(
                "block_governs",
                "The whole block fails before the single piles do. Move the piles apart or make them longer.",
            )
    return {
        "group_resistance": total,
        **usable(v, total, ctx, CALC_ID),
        "sum_of_piles": piles,
        "efficiency": efficiency,
        **result,
        "spacing_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pile group in compression: efficiency and block failure (FHWA GEC 12)",
        version="1.0.0",
        summary="Resistance of a group of driven piles as the smaller of the sum of its piles with a group efficiency and the resistance of the whole block, to FHWA GEC 12, 7.2.2.",
        keywords=(
            "pile group",
            "group efficiency",
            "block failure",
            "driven piles",
            "clay",
            "punching",
            "group resistance",
            "群桩效率",
            "群桩效应",
            "整体破坏",
            "块体破坏",
            "打入桩",
            "桩距",
            "GEC 12",
        ),
        inputs=(
            Param(
                "soil",
                "Soil around the piles: clay, sand, or sand_over_clay for sand with a weak clay layer below the toes.",
                kind="choice",
                choices=("clay", "sand", "sand_over_clay"),
            ),
            positive("pile_resistance", "Nominal resistance of one pile.", "kN", "R_n"),
            Param("pile_count", "Number of piles.", symbol="n", whole=True, hard_min=2.0),
            positive("pile_size", "Diameter or side of a pile.", "m", "b"),
            positive("spacing", "Distance between the centres of the piles.", "m", "s"),
            Param(
                "cap_contact",
                "Does the cap press firmly on the ground? It matters in soft clay only.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the soil can settle away from the cap",
            ),
            positive(
                "side_strength",
                "Mean undrained strength along the piles; for sand_over_clay the mean unit shaft resistance of the sand.",
                "kPa",
                "s_u1",
                False,
            ),
            positive(
                "base_strength",
                "Mean undrained strength of the clay below the toes, down to twice the group width.",
                "kPa",
                "s_u2",
                False,
            ),
            positive("group_width", "Outer width of the group.", "m", "B", False),
            positive("group_length", "Outer length of the group.", "m", "Z", False),
            positive("pile_length", "Length of the piles in the soil.", "m", "D", False),
            FACTOR,
            FS,
            positive(
                "load", "Load on the group, factored for LRFD and unfactored with a safety factor.", "kN", "N", False
            ),
        ),
        outputs=(
            Output("group_resistance", "Nominal resistance of the group.", "kN", "R_g"),
            Output("usable_resistance", "Resistance with the resistance factor or the safety factor.", "kN", "R_a"),
            Output("utilization", "Load over the resistance that may be used.", "percent", "η"),
            Output("sum_of_piles", "Sum of the piles with the group efficiency.", "kN", "R_1"),
            Output("efficiency", "Group efficiency.", "1", "E_g"),
            Output("block_resistance", "Resistance of the whole block.", "kN", "R_ng"),
            Output("block_side", "Part of the block along its sides.", "kN", "R_bs"),
            Output("block_base", "Part of the block below its base.", "kN", "R_bb"),
            Output("bearing_factor", "Bearing capacity factor of the block.", "1", "N_c"),
            Output("spacing_ratio", "Distance over the size of a pile.", "1", "s/b"),
        ),
        formulas=(
            "R_g = min(R_1, R_ng), sand without a weak layer: R_g = R_1",
            "R_1 = E_g·n·R_n",
            "clay, s_u1 < 95.8 kPa, cap free: E_g = 0.65 + 0.35·(s/b − 2.5)/3.5 ≤ 1",
            "all other cases: E_g = 1",
            "R_ng = R_bs + R_bb, R_bs = 2·D·(B + Z)·s_u1, R_bb = B·Z·s_u2·N_c",
            "N_c = 5·(1 + D/(5·B))·(1 + B/(5·Z)) ≤ 9",
            "LRFD: R_a = φ·R_g; safety factor: R_a = R_g/F_S",
            "η = N/R_a",
        ),
        assumptions=(
            "The group is a rectangle, and B is its shorter side.",
            "The piles in sand were driven without water jets and without drilling ahead.",
        ),
        limitations=(
            SCOPE,
            "Within one or two months after driving, the water pressure in clay can lower the efficiency to 0.4 to 0.8.",
            "For full load soon after driving use the remoulded strength for s_u1.",
            "The settlement of the group is a separate check.",
        ),
        sources=(
            gec12("7.2.2.1 to 7.2.2.3, Eq. 7-36 and 7-37", "Efficiency in sand and clay, and failure of the block."),
        ),
        related=(
            "mechanical/C-6202",
            "mechanical/C-6203",
            "mechanical/C-6208",
            "mechanical/C-6001",
        ),
        formula=_formula,
    )
)
