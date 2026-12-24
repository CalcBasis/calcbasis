"""mechanical/C-9314 — Safe load and settlement of stone columns (IS 15284)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is15284_1, not_negative, positive

CALC_ID = "mechanical/C-9314"
SCOPE = "Follows IS 15284 (Part 1):2003. The standard asks for load tests on columns before and during the work."


def _formula(v, ctx):
    d, spacing = v["diameter"], v["spacing"]
    if spacing <= d:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the columns touch.", hint="The spacing is usually 2 to 3 diameters."
        )
    if not 2.0 * (1.0 - 1e-9) <= spacing / d <= 3.0 * (1.0 + 1e-9):
        ctx.warn("unusual_spacing", "The spacing is usually 2 to 3 diameters.")
    column = math.pi * d**2 / 4.0
    whole = (0.866 if v["pattern"] == "triangle" else 1.0) * spacing**2
    soil = whole - column
    k_col = math.tan(math.pi / 4.0 + math.radians(v["stone_friction"]) / 2.0) ** 2
    c_u, weight, friction = v["undrained_strength"], 2.0 * d * v["soil_unit_weight"], v["soil_friction"]
    if friction is not None:
        friction = math.radians(friction)
    if v["soil"] == "clay":
        k_0 = 0.6 if friction is None else 1.0 - math.sin(friction)
        radial = k_0 * weight + 4.0 * c_u
        safe = v["safe_bearing"] if v["safe_bearing"] is not None else c_u * v["bearing_factor"] / 2.5
        cavity = 1.0
    else:
        if friction is None or v["safe_bearing"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: mixed soil needs soil_friction and safe_bearing.",
                hint="safe_bearing with a factor of 2.5, for example from C-2203.",
            )
        k_p = math.tan(math.pi / 4.0 + friction / 2.0) ** 2
        k_0 = 1.0 - math.sin(friction)
        radial = weight * k_p + 2.0 * c_u * math.sqrt(k_p)
        safe = v["safe_bearing"]
        cavity = (1.0 + math.sin(friction)) / (1.0 - math.sin(friction))
    limit = radial * k_col
    bulging = limit * column / 2.0
    added = safe / 3.0 * (1.0 + 2.0 * k_0)
    surcharge = k_col * added * cavity * column / 2.0 if v["wide_load"] == "yes" else 0.0
    between = safe * soil
    total = bulging + surcharge + between
    share = column / whole
    n = v["stress_ratio"]
    if n < 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: stress_ratio is below 1.",
            hint="Stress on the column over stress on the soil, usually 2.5 to 5.",
        )
    factor = 1.0 / (1.0 + (n - 1.0) * share)
    result = {
        "safe_load": total,
        "bulging_load": bulging,
        "surcharge_load": surcharge,
        "soil_load": between,
        "safe_pressure": total / whole,
        "limit_stress": limit,
        "replacement_ratio": share,
        "settlement_factor": factor,
        "area_per_column": whole,
    }
    pressure = v["pressure"]
    if pressure is not None:
        use = result["utilization"] = 100.0 * pressure * whole / total
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "overloaded",
                f"The pressure is above the safe pressure of {total / whole:.4g} kPa. Place the columns closer.",
            )
        result |= {"soil_stress": factor * pressure, "column_stress": n * factor * pressure}
    if (v["volume_modulus"] is None) != (v["treated_thickness"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the settlement needs volume_modulus and treated_thickness.",
            hint="Or leave both out.",
        )
    if v["volume_modulus"] is not None:
        if pressure is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the settlement needs pressure.",
                hint="Mean pressure on the treated ground.",
            )
        plain = 1000.0 * v["volume_modulus"] * pressure * v["treated_thickness"]
        result |= {"untreated_settlement": plain, "treated_settlement": factor * plain}
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Safe load and settlement of stone columns (IS 15284)",
        version="1.0.0",
        summary="Safe load of a stone column with its share of the soil, from bulging, surcharge and the soil between, and the settlement of the treated ground by the reduced stress method, to IS 15284 (Part 1):2003, Annexes A and B.",
        keywords=(
            "stone column",
            "granular pile",
            "bulging",
            "ground improvement",
            "stress concentration ratio",
            "reduced stress method",
            "IS 15284",
            "settlement reduction",
            "碎石桩",
            "碎石桩承载力",
            "印度规范",
            "鼓胀破坏",
            "桩土应力比",
            "沉降折减系数",
            "软黏土地基",
        ),
        inputs=(
            Param(
                "soil",
                "clay: soil without friction in quick loading. mixed: soil with cohesion and friction.",
                kind="choice",
                choices=("clay", "mixed"),
            ),
            positive("diameter", "Diameter of the finished column.", "m", "D"),
            positive("spacing", "Distance between the columns.", "m", "S"),
            Param("pattern", "Pattern of the columns in plan.", kind="choice", choices=("triangle", "square")),
            not_negative(
                "undrained_strength", "Undrained strength of the clay, or cohesion of the mixed soil.", "kPa", "C_u"
            ),
            positive("soil_unit_weight", "Effective unit weight of the soil down to two diameters.", "kN/m**3", "γ"),
            positive("stone_friction", "Friction angle of the stone in the column, 38 to 42 degrees.", "deg", "φ_c"),
            positive(
                "soil_friction",
                "Friction angle of the soil. In clay the effective one for K_0; without it K_0 is 0.6.",
                "deg",
                "φ_g",
                False,
            ),
            positive(
                "safe_bearing",
                "Safe bearing capacity of the untreated soil with a factor of 2.5. In clay it may be left out.",
                "kPa",
                "q_g",
                False,
            ),
            positive(
                "bearing_factor",
                "Bearing factor N_c of clay for q_g.",
                "1",
                "N_c",
                default=5.14,
                default_reason="the value of IS 6403 for clay without friction",
            ),
            Param(
                "wide_load",
                "yes: tank, embankment or raft, so the soil between the columns is loaded too and holds them. no: leaves this part out.",
                kind="choice",
                choices=("yes", "no"),
            ),
            positive(
                "stress_ratio",
                "Stress on the column over stress on the soil, usually 2.5 to 5.",
                "1",
                "n",
                default=2.5,
                default_reason="the lower end of the usual range, on the safe side for the settlement",
            ),
            positive("pressure", "Mean pressure on the treated ground.", "kPa", "σ", False),
            positive("volume_modulus", "Modulus of volume decrease of the soil.", "1/kPa", "m_v", False),
            positive("treated_thickness", "Thickness of the treated soil.", "m", "H", False),
        ),
        outputs=(
            Output("safe_load", "Safe load of one column with its share of the soil.", "kN", "Q"),
            Output("bulging_load", "Part from the resistance against bulging.", "kN", "Q_1"),
            Output("surcharge_load", "Part from the load on the soil around.", "kN", "Q_2"),
            Output("soil_load", "Part that the soil between carries.", "kN", "Q_3"),
            Output("safe_pressure", "Safe mean pressure on the treated ground.", "kPa", "q_t"),
            Output("limit_stress", "Stress in the column at bulging.", "kPa", "σ_v"),
            Output("replacement_ratio", "Share of the area that the columns take.", "1", "a_s"),
            Output("settlement_factor", "Settlement with columns over settlement without.", "1", "μ_g"),
            Output("area_per_column", "Area that one column serves.", "m**2", "A"),
            Output("utilization", "Pressure over the safe pressure.", "percent", "η"),
            Output("soil_stress", "Stress on the soil between the columns.", "kPa", "σ_g"),
            Output("column_stress", "Stress on the columns.", "kPa", "σ_s"),
            Output("untreated_settlement", "Consolidation settlement without columns.", "mm", "S_0"),
            Output("treated_settlement", "Consolidation settlement with columns.", "mm", "S_t"),
        ),
        formulas=(
            "A = 0.866·S² triangle, S² square; A_s = π·D²/4, a_s = A_s/A",
            "K_c = tan²(45° + φ_c/2)",
            "clay: σ_v = (K_0·γ·2·D + 4·C_u)·K_c, K_0 = 0.6 or 1 − sin(φ_g)",
            "mixed: σ_v = (γ·2·D·k_p + 2·C_u·√(k_p))·K_c, k_p = tan²(45° + φ_g/2)",
            "Q_1 = σ_v·A_s/2",
            "q_g = C_u·N_c/2.5 in clay",
            "Q_2 = K_c·q_g/3·(1 + 2·K_0)·F_q·A_s/2, F_q = 1 in clay, (1 + sin(φ_g))/(1 − sin(φ_g)) in mixed soil",
            "Q_3 = q_g·(A − A_s), Q = Q_1 + Q_2 + Q_3, q_t = Q/A",
            "μ_g = 1/(1 + (n − 1)·a_s), σ_g = μ_g·σ, σ_s = n·μ_g·σ",
            "S_0 = m_v·σ·H, S_t = μ_g·S_0",
        ),
        assumptions=(
            "The column bulges in the upper two diameters.",
            "A factor of 2 on Q_1 and Q_2 and of 2.5 on the soil is inside.",
            "For mixed soil K_0 in Q_2 is 1 − sin(φ_g).",
        ),
        limitations=(
            SCOPE,
            "Q_2 is least at the edge of the loaded area. The standard asks for more columns there.",
            "Columns shorter than about four diameters can fail at the tip before they bulge; check them as piles.",
            "Very soft clay below 7 kPa and sensitive clay need special care.",
            "Add the settlement of the soil below the columns, for example from C-3101.",
        ),
        sources=(
            is15284_1(
                "Annexes A and B",
                "Load from bulging, surcharge and soil between the columns, and settlement by the reduced stress method.",
            ),
        ),
        related=(
            "mechanical/C-9302",
            "mechanical/C-9307",
            "mechanical/C-2203",
            "mechanical/C-3104",
        ),
        formula=_formula,
    )
)
