"""mechanical/C-6402 — Hiley formula and final set of a driven pile (Hong Kong)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import hk_foundations, not_negative, positive

CALC_ID = "mechanical/C-6402"
SCOPE = "Follows the Code of Practice for Foundations 2017 of Hong Kong."


def _formula(v, ctx):
    hammer, pile = v["hammer_weight"], v["pile_weight"] + v["helmet_weight"]
    energy = v["efficiency"] * hammer * v["drop"] * 1000.0
    blow = energy * (hammer + v["restitution"] ** 2 * pile) / (hammer + pile)
    spring = 0.5 * (v["cushion_compression"] + v["pile_soil_compression"])
    safety = v["safety_factor"]
    if v["set_per_ten"] is None and v["wanted_load"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give set_per_ten, wanted_load or both.",
            hint="wanted_load gives the final set, set_per_ten the load of a pile that was driven.",
        )
    if v["efficiency"] > 0.7 and v["hammer"] == "drop":
        ctx.warn("high_efficiency", "For a drop hammer more than 0.7 needs proof by tests.")
    if v["cushion_compression"] < 5.0:
        ctx.warn("small_cushion", "The code takes at least 5 mm for a plastic cushion of up to 200 mm.")
    result = {"energy_after_impact": blow / 1000.0}
    if v["pile_length"] is not None:
        ratio = v["pile_soil_compression"] / v["pile_length"]
        result["compression_ratio"] = ratio
        if v["pile_type"] == "h_pile" and ratio > 1.15:
            ctx.warn(
                "discard",
                "The compression of pile and soil is more than 1.15 mm for each metre of pile. The code discards this set for H-piles.",
            )
    if v["wanted_load"] is not None:
        needed = 10.0 * (blow / (safety * v["wanted_load"]) - spring)
        upper = 100.0 if v["pile_type"] == "h_pile" else 50.0
        if needed < 25.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pile would need a set of {needed:.3g} mm in 10 blows, less than 25 mm.",
                hint="Take a heavier hammer or a higher drop.",
            )
        result = {"final_set": min(needed, 50.0), "calculated_set": needed, **result}
        if needed > upper:
            ctx.warn(
                "large_set",
                f"The calculated set is above {upper:g} mm in 10 blows. The hammer is too large for this load, or the load too small.",
            )
    if v["set_per_ten"] is not None:
        ultimate = blow / (v["set_per_ten"] / 10.0 + spring)
        result |= {"ultimate_load": ultimate, "allowable_load": ultimate / safety}
        if v["set_per_ten"] < 25.0:
            ctx.warn(
                "small_set",
                "The final set should not be less than 25 mm in 10 blows, unless the pile stands on bedrock.",
            )
        if v["wanted_load"] is not None:
            result["utilization"] = use = 100.0 * v["wanted_load"] / (ultimate / safety)
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Hiley formula and final set of a driven pile (Hong Kong)",
        version="1.0.0",
        summary="Ultimate and allowable load of a driven steel pile from the Hiley formula, and the final set that the pile has to reach, with the limits of the Hong Kong foundation code.",
        keywords=(
            "Hiley formula",
            "final set",
            "pile driving formula",
            "temporary compression",
            "Hong Kong",
            "drop hammer",
            "driven steel pile",
            "H-pile",
            "海利公式",
            "最终贯入度",
            "收锤标准",
            "打入桩",
            "香港地基守则",
            "贯入度",
        ),
        inputs=(
            Param(
                "pile_type",
                "Steel H-pile, or another steel pile.",
                kind="choice",
                choices=("h_pile", "other"),
                default="other",
                default_reason="the narrower limits for the set",
            ),
            Param(
                "hammer",
                "Drop hammer, or another one.",
                kind="choice",
                choices=("drop", "other"),
                default="drop",
                default_reason="it has a limit for the efficiency",
            ),
            positive("hammer_weight", "Weight of the hammer.", "kN", "W_h"),
            positive("drop", "Height of the drop.", "m", "h"),
            Param(
                "efficiency",
                "Efficiency of the hammer.",
                unit="1",
                symbol="E_h",
                default=0.7,
                default_reason="the most that the code allows for a drop hammer without tests",
                hard_min=0.05,
                hard_max=1.0,
            ),
            positive("pile_weight", "Weight of the pile.", "kN", "W_p"),
            not_negative("helmet_weight", "Weight of the helmet.", "kN", "W_r"),
            Param(
                "restitution",
                "Coefficient of restitution of the blow.",
                unit="1",
                symbol="e",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "cushion_compression",
                "Temporary compression of the cushion.",
                "mm",
                "c_c",
                default=5.0,
                default_reason="the least value of the code for a plastic cushion",
            ),
            not_negative(
                "pile_soil_compression",
                "Temporary compression of pile and soil, c_p + c_q, measured on the pile.",
                "mm",
                "c_pq",
            ),
            positive("set_per_ten", "Measured set in 10 blows.", "mm", "S", False),
            positive("wanted_load", "Allowable load that the pile shall reach.", "kN", "P_w", False),
            Param(
                "safety_factor",
                "Safety factor on the ultimate load.",
                unit="1",
                symbol="F",
                default=3.0,
                default_reason="Code of Practice for Foundations 2017, 5.3.2, when no lower factor is proved",
                hard_min=2.0,
            ),
            positive("pile_length", "Length of the pile, for the check of the compression.", "m", "L", False),
        ),
        outputs=(
            Output("final_set", "Final set to order: the largest movement in 10 blows.", "mm", "S_f"),
            Output("calculated_set", "Set in 10 blows that the formula gives.", "mm", "S_c"),
            Output("ultimate_load", "Ultimate load at the measured set.", "kN", "P_u"),
            Output("allowable_load", "Allowable load at the measured set.", "kN", "P_a"),
            Output("utilization", "Wanted load over the allowable load.", "percent", "η"),
            Output("compression_ratio", "Compression of pile and soil for each metre of pile.", "mm/m", "r_c"),
            Output("energy_after_impact", "Energy that drives the pile in one blow.", "kJ", "E_1"),
        ),
        formulas=(
            "P_u = E_1/(s + 0.5·(c_c + c_pq)), s = S/10",
            "E_1 = E_h·W_h·h·(W_h + e²·(W_p + W_r))/(W_h + W_p + W_r)",
            "P_a = P_u/F",
            "S_c = 10·(E_1/(F·P_w) − 0.5·(c_c + c_pq))",
            "S_f = min(S_c, 50 mm), S_c ≥ 25 mm",
            "r_c = c_pq/L",
            "η = P_w/P_a",
        ),
        assumptions=(
            "The blow is a push between two bodies with one coefficient of restitution.",
            "The set and the compression are means over the last ten blows.",
        ),
        limitations=(
            SCOPE,
            "The code gives the formula for steel piles. Long piles, soft soil and piles that gain or lose strength after driving need dynamic or static tests.",
            "On bedrock the final set is 10 mm in 10 blows instead (5.4.11).",
            "The compression of pile and soil depends on the load. Measure it on site, or repeat the calculation with new values.",
        ),
        sources=(hk_foundations("5.3.2 (1)", "Hiley formula, safety factor and limits of the final set."),),
        related=(
            "mechanical/C-6211",
            "mechanical/C-6210",
            "mechanical/C-6401",
            "mechanical/C-6502",
        ),
        formula=_formula,
    )
)
