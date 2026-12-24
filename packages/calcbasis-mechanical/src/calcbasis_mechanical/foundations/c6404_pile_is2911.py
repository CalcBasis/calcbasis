"""mechanical/C-6404 — Pile capacity by static formulas (IS 2911)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import capacity_factors, is6403
from ._gb import is2911, not_negative, positive, zero
from ._piles import UNIT_WEIGHT, overburden, profile, solid

CALC_ID = "mechanical/C-6404"
SCOPE = "Follows IS 2911 (Part 1/Sec 2):2010, Annex B, for bored cast in-situ piles."
# N_q read from Figure 1, for every degree from 25 to 45
_NQ = (
    10.0,
    11.7,
    13.4,
    15.4,
    18.0,
    21.0,
    24.7,
    29.1,
    34.8,
    41.6,
    50.0,
    60.0,
    72.4,
    87.3,
    106.0,
    129.0,
    158.0,
    192.0,
    234.0,
    284.0,
    345.0,
)
# adhesion factor read from Figure 2
_CU = (
    42.0,
    45.0,
    50.0,
    55.0,
    60.0,
    65.0,
    70.0,
    75.0,
    80.0,
    90.0,
    100.0,
    110.0,
    120.0,
    130.0,
    140.0,
    150.0,
    160.0,
    170.0,
    180.0,
    200.0,
)
_ALPHA = (
    1.0,
    0.942,
    0.856,
    0.793,
    0.735,
    0.678,
    0.633,
    0.591,
    0.555,
    0.491,
    0.441,
    0.398,
    0.363,
    0.336,
    0.314,
    0.298,
    0.286,
    0.278,
    0.273,
    0.272,
)


def _tip_factor(angle):
    if not 25.0 <= angle <= 45.0:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: Figure 1 gives N_q for 25° to 45° only.", hint="Give bearing_factor yourself."
        )
    i = min(int(angle - 25.0), 19)
    return _NQ[i] * (_NQ[i + 1] / _NQ[i]) ** (angle - 25.0 - i)


def _adhesion(strength):
    if strength > 200.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: Figure 2 ends at 200 kPa.", hint="Treat harder ground as weathered rock (B-8)."
        )
    if strength <= _CU[0]:
        return 1.0
    i = next(k for k, c in enumerate(_CU) if strength <= c * (1.0 + 1e-9))
    share = (strength - _CU[i - 1]) / (_CU[i] - _CU[i - 1])
    return _ALPHA[i - 1] + share * (_ALPHA[i] - _ALPHA[i - 1])


def _formula(v, ctx):
    d, rows = v["pile_size"], v["layers"]
    perimeter, area = solid(v["shape"], d)
    length = sum(r["thickness"] for r in rows)
    result = {}
    if v["method"] == "blow_count":
        if v.get("tip_blows") is None or v.get("shaft_blows") is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this method needs tip_blows and shaft_blows.",
                hint="Give the mean blow counts at the tip and along the shaft.",
            )
        inside = v["bearing_length"] if v.get("bearing_length") is not None else length
        if inside > length * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: bearing_length is longer than the pile.",
                hint="It is the part of the pile in the bearing layer.",
            )
        a, b = (10.0, 0.60) if v["fine_soil"] == "yes" else (13.0, 0.50)
        tip = min(a * inside / d, 130.0) * v["tip_blows"] * area
        shaft = v["shaft_blows"] * perimeter * length / b
    else:
        angle, cohesion = v["tip_angle"], v["tip_cohesion"]
        ratio = min(max(15.0 + (angle - 30.0) / 2.0, 15.0), 20.0)
        means, tip_stress = overburden(rows, 0.0, ratio * d)
        friction = adhesion = 0.0
        for r, stress in zip(rows, means, strict=True):
            strip = perimeter * r["thickness"]
            friction += strip * r["pressure_factor"] * stress * math.tan(math.radians(r["wall_angle"]))
            adhesion += strip * _adhesion(r["cohesion"]) * r["cohesion"]
        shaft = friction + adhesion
        tip = 9.0 * cohesion * area
        if angle > 0.0:
            nq = v["bearing_factor"] if v.get("bearing_factor") is not None else _tip_factor(angle)
            ng = 2.0 * (capacity_factors(angle)[1] + 1.0) * math.tan(math.radians(angle))
            tip += area * (0.5 * d * rows[-1]["unit_weight"] * ng + tip_stress * nq)
            result = {"n_q": nq, "n_gamma": ng}
        result |= {
            "friction_part": friction,
            "adhesion_part": adhesion,
            "tip_stress": tip_stress,
            "critical_depth": ratio * d,
        }
    total = shaft + tip
    if total <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: all strengths are zero.",
            hint="Give the strength of the soil along the shaft or at the tip.",
        )
    safety = v["safety_factor"]
    if safety < 2.5 * (1.0 - 1e-9):
        ctx.warn("low_safety_factor", "IS 2911 asks for at least 2.5 with static formulas (B-5).")
    safe = total / safety
    if v.get("load") is not None:
        use = 100.0 * v["load"] / safe
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the safe load.")
    return {"safe_load": safe, "ultimate_load": total, **result, "shaft_part": shaft, "tip_part": tip, "length": length}


register(
    Calculation(
        id=CALC_ID,
        name="Pile capacity by static formulas (IS 2911)",
        version="1.0.0",
        summary="Ultimate and safe load of a bored pile in sand, clay or layers of both, from the strength of the soil or from the blow count, to IS 2911 (Part 1/Sec 2):2010, Annex B.",
        keywords=(
            "IS 2911",
            "static formula",
            "bored pile",
            "granular soil",
            "cohesive soil",
            "adhesion factor",
            "Meyerhof",
            "SPT",
            "safe load",
            "印度规范",
            "按印度规范算桩",
            "桩的安全荷载",
            "桩的静力公式",
            "钻孔桩",
            "粒状土",
            "黏性土",
            "标准贯入",
        ),
        inputs=(
            Param(
                "method",
                "Formulas: strength (cohesion and angle of friction, B-1 and B-2), or blow_count (Meyerhof, B-4, for saturated sand).",
                kind="choice",
                choices=("strength", "blow_count"),
                default="strength",
                default_reason="the main method of Annex B",
            ),
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most bored piles are round",
            ),
            positive("pile_size", "Diameter of a round pile or side of a square pile.", "m", "D"),
            profile(
                UNIT_WEIGHT,
                not_negative("cohesion", "Mean undrained strength of clay. Zero for sand.", "kPa", "c_i"),
                not_negative(
                    "wall_angle",
                    "Angle of friction between soil and pile, up to the angle of the soil. Zero for clay.",
                    "deg",
                    "δ_i",
                    hard_max=45.0,
                ),
                not_negative("pressure_factor", "Earth pressure factor. Zero for clay.", "1", "K_i"),
            ),
            zero(
                "tip_angle",
                "Angle of friction of the soil at the tip. Zero for clay.",
                "deg",
                "φ",
                "the tip stands in clay",
                hard_max=45.0,
            ),
            zero(
                "tip_cohesion", "Undrained strength at the tip. Zero for sand.", "kPa", "c_p", "the tip stands in sand"
            ),
            positive("bearing_factor", "Factor N_q, when it does not come from Figure 1.", "1", "N_q0", False),
            positive("tip_blows", "Mean blow count N at the tip.", "1", "N", False),
            not_negative("shaft_blows", "Mean blow count N along the shaft.", "1", "N_s", False),
            positive(
                "bearing_length",
                "Length of the pile in the bearing layer. Without it the whole length.",
                "m",
                "L_b",
                False,
            ),
            Param(
                "fine_soil",
                "Blow counts from non-plastic silt or very fine sand?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="ordinary sand",
            ),
            positive(
                "safety_factor",
                "Safety factor.",
                "1",
                "F_s",
                default=2.5,
                default_reason="IS 2911 (Part 1/Sec 2), B-5, least value",
            ),
            positive("load", "Load on the pile, for a check.", "kN", "Q", False),
        ),
        outputs=(
            Output("safe_load", "Safe load of the pile.", "kN", "Q_a"),
            Output("ultimate_load", "Ultimate load of the pile.", "kN", "Q_u"),
            Output("utilization", "Load over the safe load.", "percent", "η"),
            Output("shaft_part", "Part of the shaft.", "kN", "Q_s"),
            Output("tip_part", "Part of the tip.", "kN", "Q_p"),
            Output("friction_part", "Friction of sand along the shaft.", "kN", "Q_f"),
            Output("adhesion_part", "Adhesion of clay along the shaft.", "kN", "Q_c"),
            Output("n_q", "Factor of the stress at the tip.", "1", "N_q"),
            Output("n_gamma", "Factor of the unit weight at the tip.", "1", "N_γ"),
            Output("tip_stress", "Effective vertical stress that counts at the tip.", "kPa", "P_D"),
            Output("critical_depth", "Depth below which the stress no longer grows.", "m", "z_c"),
            Output("length", "Length of the pile.", "m", "L"),
        ),
        formulas=(
            "Q_a = Q_u/F_s, Q_u = Q_p + Q_s",
            "sand at the tip: Q_p = A_p·(D·γ·N_γ/2 + P_D·N_q)",
            "clay at the tip: Q_p = 9·c_p·A_p",
            "Q_s = Q_f + Q_c, Q_f = u·Σ K_i·P_Di·tan(δ_i)·l_i, Q_c = u·Σ α_i·c_i·l_i",
            "z_c = 15·D for φ ≤ 30°, 20·D for φ ≥ 40°, linear between",
            "N_γ = 2·(N_q1 + 1)·tan(φ), N_q1 = e^(π·tan(φ))·tan²(45° + φ/2)",
            "blow count: Q_p = min(13·L_b/D, 130)·N·A_p, Q_s = N_s·u·L/0.50",
            "fine soil: Q_p = min(10·L_b/D, 130)·N·A_p, Q_s = N_s·u·L/0.60",
            "η = Q/Q_a",
        ),
        assumptions=(
            "N_q and α_i are read from Figures 1 and 2 of the code, with straight lines between the readings (N_q on a log scale). The reading error is about 2 %.",
            "The code caps the stress at the tip by the critical depth. Here the cap also holds for the shaft, on the safe side.",
            "Layers with both cohesion and friction get both parts (B-6).",
        ),
        limitations=(
            SCOPE,
            "The code gives K_i = 1 to 1.5 for driven piles in loose to dense sand. For bored piles it depends on the way they are made.",
            "A pile through clay should reach at least two diameters into the sand below.",
            "Hard and weathered rock (B-7, B-8) and cone tests (B-3) are not included.",
            "The least safety factor of 2.5 is for static formulas. Load tests decide.",
        ),
        sources=(
            is2911("Annex B, B-1 and B-2, Fig. 1 and 2", "Static formulas for sand and clay."),
            is2911("Annex B, B-4 to B-6", "Blow count, safety factor and layered soil."),
            is6403("Table 1", "Factor N_γ for general shear failure."),
        ),
        related=(
            "mechanical/C-6301",
            "mechanical/C-6302",
            "mechanical/C-6101",
            "mechanical/C-2304",
        ),
        formula=_formula,
    )
)
