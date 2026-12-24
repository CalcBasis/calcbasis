"""mechanical/C-7209 — Ground anchor test: does the anchor pass? (FHWA)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec4, not_negative, positive, zero

CALC_ID = "mechanical/C-7209"
SCOPE = "Follows FHWA-IF-99-015 (GEC 4), 7.4.5, for permanent and temporary ground anchors."


def _formula(v, ctx):
    test, align = v["test_load"], v["alignment_load"]
    if align >= test:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the alignment load must be below the test load.",
            hint="It is only a few percent of the design load.",
        )
    apparent = v["tendon_area"] * v["elastic_modulus"] * v["elastic_movement"] / (test - align) * 1e-6
    least = v["jack_length"] + 0.8 * v["free_length"]
    long_enough = apparent >= least * (1.0 - 1e-9)
    result = {
        "apparent_free_length": apparent,
        "least_free_length": least,
        "length_utilization": 100.0 * least / apparent,
    }
    if v["bond_length"] is not None:
        most = v["jack_length"] + v["free_length"] + 0.5 * v["bond_length"]
        result["largest_free_length"] = most
        if apparent > most * (1.0 + 1e-9):
            ctx.warn(
                "long_free_length",
                "The apparent free length is above the old upper limit. In sound rock without a creep test this asks for a creep test.",
            )
    short, hour = v["creep_1_10"], v["creep_6_60"]
    if short is None and hour is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the creep movement is missing.",
            hint="Give creep_1_10, and creep_6_60 when the load was held for 60 minutes.",
        )
    enhanced = v["regrouted"] == "yes"
    if enhanced:
        if v["creep_1_60"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: an anchor that was grouted again needs creep_1_60.",
                hint="The load is held for 60 minutes; 1 mm is allowed between 1 and 60 minutes.",
            )
        creep, limit = v["creep_1_60"], 1.0
    elif hour is not None:
        creep, limit = hour, 2.0
        if short is not None and short <= 1.0 * (1.0 + 1e-9):
            creep, limit = short, 1.0
    else:
        creep, limit = short, 1.0
    steady = creep <= limit * (1.0 + 1e-9)
    result |= {"creep_utilization": 100.0 * creep / limit, "creep_used": creep, "allowed_creep": limit}
    if hour is not None:
        result["creep_rate"] = hour
    elif short is not None:
        result["creep_rate"] = short
    if not long_enough:
        ctx.warn(
            "free_length_short",
            "The free length is too short: the tendon rubs or passes load above the bond. Load it twice from the alignment load to the test load and measure again. Else lock it off at half of the largest test load at most, or replace it.",
        )
    if not steady:
        ctx.warn(
            "creeps_too_much",
            "The anchor creeps too much."
            + (
                " Hold the load for 60 minutes and compare the movement from 6 to 60 minutes with 2 mm."
                if hour is None and not enhanced
                else " Grout it again and test it, replace it, or lock it off at half of the load that it holds without movement."
            ),
        )
    passed = long_enough and steady
    result["passed"] = 1.0 if passed else 0.0
    if passed:
        if v["design_load"] is not None:
            result["load_factor_tested"] = test / v["design_load"]
            if test < 1.33 * v["design_load"] * (1.0 - 1e-9):
                ctx.warn("low_test_load", "The test load is below 1.33 times the design load.")
    elif not long_enough:
        result["reduced_load"] = 0.5 * test
    elif v["steady_load"] is not None:
        result["reduced_load"] = 0.5 * v["steady_load"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ground anchor test: does the anchor pass? (FHWA)",
        version="1.0.0",
        summary="Apparent free length of a stressed ground anchor from its elastic movement, creep movement and creep rate against their limits, and the load at which the anchor may be locked off, to FHWA GEC 4, 7.4.5.",
        keywords=(
            "锚杆试验合格",
            "锚杆试验结果合不合格",
            "anchor passed the test",
            "ground anchor",
            "anchor test",
            "proof test",
            "performance test",
            "creep test",
            "apparent free length",
            "lock-off load",
            "tieback",
            "FHWA GEC 4",
            "锚杆验收试验",
            "地锚",
            "蠕变",
            "视自由长度",
            "锁定荷载",
            "抗拔试验",
        ),
        inputs=(
            positive("test_load", "Largest load of the test.", "kN", "P_t"),
            positive("alignment_load", "Small load at the start that keeps the parts in line.", "kN", "P_a"),
            positive("tendon_area", "Area of the prestressing steel.", "mm**2", "A_t"),
            positive(
                "elastic_modulus",
                "Elastic modulus of the steel. For long tendons of many strands take 3 to 5 % off.",
                "MPa",
                "E_s",
            ),
            positive(
                "elastic_movement",
                "Elastic movement at the test load. In a proof test the total movement may stand in.",
                "mm",
                "δ_e",
            ),
            positive("free_length", "Design free (unbonded) length.", "m", "L_u"),
            zero(
                "jack_length",
                "Length of the tendon in the jack and behind the anchor head.",
                "m",
                "L_j",
                "the least length then counts only the free length; give the value of the jack",
            ),
            positive("bond_length", "Bond length, for the old upper limit.", "m", "L_b", False),
            not_negative("creep_1_10", "Movement between 1 and 10 minutes at the test load.", "mm", "δ_10", False),
            not_negative(
                "creep_6_60", "Movement between 6 and 60 minutes, when the load was held on.", "mm", "δ_60", False
            ),
            Param(
                "regrouted",
                "Was the anchor grouted again after it failed a creep test?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the usual test",
            ),
            not_negative("creep_1_60", "Movement between 1 and 60 minutes, after grouting again.", "mm", "δ_1h", False),
            positive("design_load", "Design load of the anchor.", "kN", "P_d", False),
            positive(
                "steady_load",
                "Load that the anchor holds without movement, when it creeps too much.",
                "kN",
                "P_s",
                False,
            ),
        ),
        outputs=(
            Output("passed", "1 when the anchor passes both checks, else 0.", "1", "k_ok"),
            Output("apparent_free_length", "Apparent free length.", "m", "L_a"),
            Output("least_free_length", "Least apparent free length.", "m", "L_min"),
            Output("length_utilization", "Least over apparent free length.", "percent", "η_L"),
            Output("largest_free_length", "Old upper limit of the apparent free length.", "m", "L_max"),
            Output("creep_utilization", "Creep movement over its limit.", "percent", "η_c"),
            Output("creep_used", "Creep movement that decides.", "mm", "δ_c"),
            Output("allowed_creep", "Limit of that movement.", "mm", "δ_a"),
            Output("creep_rate", "Creep in one tenfold of time.", "mm", "k_c"),
            Output("load_factor_tested", "Test load over the design load.", "1", "r_P"),
            Output("reduced_load", "Largest load to lock the anchor off when it fails.", "kN", "P_r"),
        ),
        formulas=(
            "L_a = A_t·E_s·δ_e/(P_t − P_a)",
            "L_min = L_j + 0.8·L_u, L_max = L_j + L_u + 0.5·L_b",
            "η_L = L_min/L_a, η_c = δ_c/δ_a",
            "δ_a = 1 mm from 1 to 10 min, 2 mm from 6 to 60 min, 1 mm from 1 to 60 min after grouting again",
            "k_c = δ_10 or δ_60, r_P = P_t/P_d",
            "P_r = 0.5·P_t for a short free length, 0.5·P_s for creep",
        ),
        assumptions=(
            "The movements are measured against a fixed point away from the anchor.",
            "Between 6 and 60 minutes and between 1 and 10 minutes time grows tenfold.",
        ),
        limitations=(
            SCOPE,
            "The decision follows the text of the manual; its decision tree in Figure 73 has the same steps.",
            "Long tests in clay have their own rule: at most 2 mm in the last tenfold of time for every load step.",
            "Epoxy-coated strands creep themselves. Take their creep off first.",
            "National codes such as GB 50086 or EN ISO 22477-5 have other limits.",
            "A check of the lock-off load after the test is still needed.",
        ),
        sources=(gec4("7.4.5", "Limits for creep and free length, and what to do with an anchor that fails."),),
        related=(
            "mechanical/C-7208",
            "mechanical/C-7203",
            "mechanical/C-7202",
        ),
        formula=_formula,
    )
)
