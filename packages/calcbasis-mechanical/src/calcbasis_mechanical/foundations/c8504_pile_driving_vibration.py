"""mechanical/C-8504 — Pile driving next to a building: vibration and settlement (Hong Kong, FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec12, hk_foundations, not_negative, positive

CALC_ID = "mechanical/C-8504"
SCOPE = "Follows the Hong Kong Code of Practice for Foundations 2017, 7.2.6, and FHWA GEC 12 (2016), 3.5. Measure during test driving."
# Table 7.3 in mm/s: robust and stable, sensitive or in bad condition
LIMIT = {"impact": {"robust": 15.0, "sensitive": 7.5}, "vibratory": {"robust": 7.5, "sensitive": 3.0}}
# Table 3-4: low, medium, high ground vibration
SINKING = {
    "very_loose": (0.02, 0.03, 0.04),
    "loose": (0.01, 0.02, 0.03),
    "medium": (0.005, 0.01, 0.02),
    "dense": (0.0, 0.005, 0.01),
    "very_dense": (0.0, 0.0, 0.005),
}


def _formula(v, ctx):
    far, deep = v["distance"], v["toe_depth"]
    slope = math.hypot(far, deep)
    factor = v["vibration_coefficient"]
    if factor is None:
        factor = 3.0 if v["on_bedrock"] == "yes" else 1.5
    root = math.sqrt(1000.0 * v["hammer_energy"])
    speed = factor * root / slope**1.3
    limit = v["allowed_velocity"] if v["allowed_velocity"] is not None else LIMIT[v["driving"]][v["building"]]
    reach = (factor * root / limit) ** (1.0 / 1.3)
    use = 100.0 * speed / limit
    result = {
        "velocity": speed,
        "limit": limit,
        "utilization": use,
        "slope_distance": slope,
        "safe_distance": math.sqrt(max(reach**2 - deep**2, 0.0)),
    }
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "vibration_too_large",
            f"The vibration is {use:.4g} % of the limit. Keep {result['safe_distance']:.4g} m away, or use a smaller hammer or a drilled hole.",
        )
    sand = v["sand"]
    if sand is not None:
        if v["pile_size"] is None or v["pile_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the settlement needs pile_size and pile_length.",
                hint="Leave sand out if the soil is not sand.",
            )
        size, length = v["pile_size"], v["pile_length"]
        share = SINKING[sand][("low", "medium", "high").index(v["vibration_level"])]
        result |= {
            "largest_settlement": 1000.0 * share * (length + 6.0 * size),
            "mean_settlement": 1000.0 * share * (length + 3.0 * size) / 3.0,
            "settlement_reach": 3.0 * size + length / 2.0,
        }
        if far < result["settlement_reach"] and share > 0.0:
            ctx.warn(
                "inside_settlement",
                f"The building stands inside the {result['settlement_reach']:.4g} m around the pile where the sand settles.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pile driving next to a building: vibration and settlement (Hong Kong, FHWA)",
        version="1.0.0",
        summary="Peak particle velocity of the ground from driving a pile, against the limits for buildings, the distance to keep, and the settlement of sand around the pile, to the Hong Kong Code of Practice for Foundations 2017, 7.2.6, and FHWA GEC 12, 3.5.",
        keywords=(
            "打桩 震坏 房子",
            "打桩会不会震坏旁边的房子",
            "driving piles damage the house next door",
            "pile driving vibration",
            "peak particle velocity",
            "ppv",
            "hammer energy",
            "damage to buildings",
            "safe distance",
            "settlement around a pile",
            "densification of sand",
            "打桩振动",
            "质点峰值振动速度",
            "锤击能量",
            "邻近建筑",
            "安全距离",
            "振动影响",
            "砂土震陷",
            "香港地基守则",
            "GEC 12",
        ),
        inputs=(
            positive("hammer_energy", "Nominal energy of one blow.", "kJ", "W_e"),
            not_negative("distance", "Distance from the pile to the building along the ground.", "m", "x"),
            positive(
                "toe_depth",
                "Depth of the pile tip at the time that is checked. The start of the driving, with a small depth, is the worst.",
                "m",
                "y",
            ),
            Param(
                "driving",
                "impact for a hammer: vibration that dies out between the blows. vibratory for a vibrating driver: steady vibration.",
                kind="choice",
                choices=("impact", "vibratory"),
                default="impact",
                default_reason="usual hammer",
            ),
            Param(
                "building",
                "State of the building.",
                kind="choice",
                choices=("robust", "sensitive"),
                default="sensitive",
                default_reason="lower limit, on the safe side",
            ),
            Param(
                "on_bedrock",
                "yes if the pile is driven to bedrock.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="larger vibration, on the safe side",
            ),
            Param(
                "vibration_coefficient",
                "Coefficient of the site from measurements. Without it 1.5 is used, and 3 on bedrock.",
                unit="1",
                symbol="k_p",
                hard_min=0.1,
                hard_max=10.0,
                required=False,
            ),
            positive(
                "allowed_velocity",
                "Own limit for the peak particle velocity, in place of the table.",
                "mm/s",
                "v_lim",
                False,
            ),
            Param(
                "sand",
                "Density of the sand around the pile, for the settlement. Leave it out for other soils.",
                kind="choice",
                choices=("very_loose", "loose", "medium", "dense", "very_dense"),
                required=False,
            ),
            Param(
                "vibration_level",
                "Vibration of the ground during driving, for the settlement.",
                kind="choice",
                choices=("low", "medium", "high"),
                default="high",
                default_reason="largest settlement, on the safe side",
            ),
            positive("pile_size", "Diameter or width of the pile.", "m", "b", False),
            positive("pile_length", "Length of the pile in the ground at the end.", "m", "D", False),
        ),
        outputs=(
            Output("velocity", "Peak particle velocity at the building.", "mm/s", "v_res"),
            Output("limit", "Limit for the building.", "mm/s", "v_lim"),
            Output("utilization", "Velocity over limit.", "percent", "η"),
            Output("slope_distance", "Distance from the pile tip to the building.", "m", "r"),
            Output("safe_distance", "Distance along the ground where the limit is kept at this depth.", "m", "x_s"),
            Output("largest_settlement", "Settlement of the sand at the pile.", "mm", "S_max"),
            Output("mean_settlement", "Mean settlement of the sand around the pile.", "mm", "S_avg"),
            Output("settlement_reach", "Radius of the settlement around the pile.", "m", "R_s"),
        ),
        formulas=(
            "r = √(x² + y²)",
            "v_res = k_p·√W_e/r^1.3, W_e in J, r in m, v_res in mm/s",
            "S_max = α·(D + 6·b)",
            "S_avg = α·(D + 3·b)/3",
            "R_s = 3·b + D/2",
        ),
        assumptions=(
            "α is the compression factor for sand from Table 3-4 of GEC 12 (Massarsch and Fellenius).",
            "The formula for the velocity comes from BS 5228-2 and is printed in the Hong Kong code.",
        ),
        limitations=(
            SCOPE,
            "The coefficient is a first guess. Check it with measurements during test driving.",
            "Historic buildings, railways, hospitals and old pipes have their own, lower limits.",
            "The code gives the formula for driven piles. It is not for dynamic compaction with a drop weight.",
            "A vibrating driver can meet the natural frequency of floors; the formula does not show that.",
        ),
        sources=(
            hk_foundations("7.2.6, Table 7.3", "Velocity and limits for buildings."),
            gec12("3.5.3, Equations 3-1 and 3-2, Table 3-4", "Settlement of sand around a driven pile."),
        ),
        related=(
            "mechanical/C-8501",
            "mechanical/C-6402",
            "mechanical/C-6811",
        ),
        formula=_formula,
    )
)
