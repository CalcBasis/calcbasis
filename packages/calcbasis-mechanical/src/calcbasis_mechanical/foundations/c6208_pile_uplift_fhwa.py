"""mechanical/C-6208 — Uplift of driven piles and pile groups (FHWA GEC 12)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec12, positive, zero

CALC_ID = "mechanical/C-6208"
SCOPE = "Follows FHWA GEC 12 (2016). The AASHTO specifications decide for a project in the United States."
_FACTORS = {"alpha_method": 0.25, "nordlund": 0.35, "dynamic_test": 0.50, "load_test": 0.60}
_GROUP = 0.50


def _formula(v, ctx):
    factor = v["uplift_factor"] if v.get("uplift_factor") is not None else _FACTORS[v["basis"]]
    count = v["pile_count"]
    piles = factor * count * v["shaft_resistance"]
    total, result = piles, {}
    if count > 1:
        if None in (v.get("group_width"), v.get("group_length"), v.get("pile_length"), v.get("unit_weight")):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a group needs group_width, group_length, pile_length and unit_weight.",
                hint="The block of soil between the piles is a second limit.",
            )
        b, z, d = v["group_width"], v["group_length"], v["pile_length"]
        if v["soil"] == "clay":
            if v.get("side_strength") is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a group in clay needs side_strength.",
                    hint="Give the mean undrained strength along the sides of the group.",
                )
            volume, side = b * z * d, 2.0 * d * (b + z) * v["side_strength"]
        else:  # the block widens upward by 1 in 4 on each side
            volume, side = b * z * d + (b + z) * d**2 / 4.0 + d**3 / 12.0, 0.0
        weight = v["unit_weight"] * volume + v["cap_weight"]
        block = side + weight
        total = min(piles, _GROUP * block)
        result = {"block_factored": _GROUP * block, "block_resistance": block, "block_weight": weight}
    if v.get("load") is not None:
        use = 100.0 * v["load"] / total
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The uplift load is {use:.4g} % of the factored resistance.")
    return {"factored_resistance": total, "sum_of_piles": piles, "used_factor": factor, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Uplift of driven piles and pile groups (FHWA GEC 12)",
        version="1.0.0",
        summary="Factored uplift resistance of a driven pile and of a group, as the smaller of the sum of its piles and of the soil block that they lift, to FHWA GEC 12, 7.2.3.",
        keywords=(
            "uplift",
            "tension pile",
            "pile group",
            "pullout",
            "axial tension",
            "resistance factor",
            "soil block",
            "抗拔",
            "桩的抗拔承载力",
            "群桩抗拔",
            "上拔力",
            "打入桩",
            "GEC 12",
        ),
        inputs=(
            positive("shaft_resistance", "Nominal shaft resistance of one pile in compression.", "kN", "R_s"),
            Param(
                "basis",
                "Where the shaft resistance comes from: alpha_method (clay), nordlund (sand), dynamic_test with signal matching, or load_test in tension.",
                kind="choice",
                choices=("alpha_method", "nordlund", "dynamic_test", "load_test"),
            ),
            positive(
                "uplift_factor",
                "Resistance factor for uplift, when the project sets its own.",
                "1",
                "φ_u",
                False,
                hard_max=1.0,
            ),
            Param(
                "pile_count",
                "Number of piles in the group.",
                symbol="n",
                whole=True,
                default=1.0,
                default_reason="a single pile",
                hard_min=1.0,
            ),
            Param(
                "soil",
                "Soil around the group.",
                kind="choice",
                choices=("clay", "sand"),
                default="clay",
                default_reason="it only matters for a group",
            ),
            positive("group_width", "Outer width of the group.", "m", "B", False),
            positive("group_length", "Outer length of the group.", "m", "Z", False),
            positive("pile_length", "Length of the piles in the soil.", "m", "D", False),
            positive(
                "unit_weight",
                "Mean unit weight of the block of soil and piles, the buoyant one below the water table.",
                "kN/m**3",
                "γ",
                False,
            ),
            positive(
                "side_strength", "Clay: mean undrained strength along the sides of the group.", "kPa", "s_u", False
            ),
            zero(
                "cap_weight",
                "Weight of the cap, less the uplift of ground water.",
                "kN",
                "W_c",
                "the cap is left out, on the safe side",
            ),
            positive("load", "Factored uplift load on the pile or on the group.", "kN", "N_t", False),
        ),
        outputs=(
            Output("factored_resistance", "Factored uplift resistance of the pile or of the group.", "kN", "R_r"),
            Output("utilization", "Load over the factored resistance.", "percent", "η"),
            Output("sum_of_piles", "Factored resistance of all piles together.", "kN", "R_1"),
            Output("block_factored", "Factored resistance of the block.", "kN", "R_2"),
            Output("block_resistance", "Nominal resistance of the block.", "kN", "R_ug"),
            Output("block_weight", "Weight of the block of soil, piles and cap.", "kN", "W_g"),
            Output("used_factor", "Resistance factor of the piles for uplift.", "1", "φ_up"),
        ),
        formulas=(
            "R_r = min(R_1, R_2), single pile: R_r = R_1",
            "R_1 = φ_up·n·R_s, R_2 = 0.50·R_ug",
            "φ_up: α method 0.25, Nordlund 0.35, dynamic test 0.50, load test 0.60",
            "clay: R_ug = 2·D·(B + Z)·s_u + W_g, W_g = γ·B·Z·D + W_c",
            "sand: R_ug = W_g, W_g = γ·(B·Z·D + (B + Z)·D²/4 + D³/12) + W_c",
            "η = N_t/R_r",
        ),
        assumptions=(
            "The load is lasting or slow, and its factors are already in N_t.",
            "In sand the block widens from the toes upward by 1 m in 4 m on each side. Piles in the block weigh as much as the soil.",
        ),
        limitations=(
            SCOPE,
            "Loads that go up and down can lower the friction for good. The factors do not cover this.",
            "The connection to the cap and the steel or bars in the pile need their own check.",
            "With uplift_factor the choice in basis has no effect.",
        ),
        sources=(
            gec12("7.2.3.1, Eq. 7-38", "Uplift of a single pile and its resistance factors."),
            gec12("7.2.3.2, Eq. 7-39 to 7-41", "Uplift of a group in sand and clay."),
        ),
        related=(
            "mechanical/C-6207",
            "mechanical/C-6202",
            "mechanical/C-6503",
            "mechanical/C-6507",
        ),
        formula=_formula,
    )
)
