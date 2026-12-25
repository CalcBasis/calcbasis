"""mechanical/C-6508 — Pile capacity after scour, and the free length (FHWA)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec9, gec12, not_negative, positive, zero

CALC_ID = "mechanical/C-6508"
SCOPE = (
    "Follows FHWA GEC 12 (2016), 7.2.9, and GEC 9 (2018), 6.7.5. The scour depths come from a hydraulic study (HEC-18)."
)


def _formula(v, ctx):
    rows = v["layers"]
    general, local = v["general_scour"], v["local_scour"]
    gone = general + local
    length = sum(r["thickness"] for r in rows)
    if gone >= length:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the scour reaches the tip of the pile.", hint="Make the pile longer."
        )

    def strength(top: float, removed: float) -> tuple[float, float]:
        # side resistance below the depth top, with the weight of the soil above the depth removed taken away
        side = depth = weight = 0.0
        relief = 0.0
        level = 0.0
        for r in rows:
            relief += r["unit_weight"] * min(max(removed - level, 0.0), r["thickness"])
            level += r["thickness"]
        for r in rows:
            start, end = max(top, depth), depth + r["thickness"]
            if end > start:
                mean = weight + r["unit_weight"] * (0.5 * (start + end) - depth) - relief
                side += (end - start) * (r["beta"] * max(mean, 0.0) + r["constant_friction"])
            weight += r["unit_weight"] * r["thickness"]
            depth = end
        tip = v["tip_area"] * (v["tip_coefficient"] * (weight - relief) + v["constant_tip"])
        return v["perimeter"] * side, tip

    side_0, tip_0 = strength(0.0, 0.0)
    side_1, tip_1 = strength(gone, general)
    before, after = side_0 + tip_0, side_1 + tip_1
    if after <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the pile has no resistance.",
            hint="Give beta or constant_friction in the layers, or a tip resistance.",
        )
    result = {
        "resistance_after": after,
        "resistance_before": before,
        "side_after": side_1,
        "tip_after": tip_1,
        "lost_share": 100.0 * (1.0 - after / before),
        "free_length": gone + v["height_above_bed"],
        "embedment_after": length - gone,
    }
    factor, load = v["resistance_factor"], v["load"]
    if factor is not None:
        result["usable_resistance"] = factor * after
    if load is not None:
        if factor is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the load needs resistance_factor.",
                hint="The factor depends on how the resistance is proved.",
            )
        use = 100.0 * load / (factor * after)
        result["utilization"] = use
        result["driving_resistance"] = load / factor + before - after
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"After scour the load is {use:.4g} % of the usable resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pile capacity after scour, and the free length (FHWA)",
        version="1.0.0",
        summary="Resistance of a pile or shaft in a river bed before and after local and general scour, the resistance needed when it is driven, and the length without soil, to FHWA GEC 12, 7.2.9, and GEC 9, 6.7.5.",
        keywords=(
            "洪水冲刷 桥桩",
            "桥桩",
            "bridge pile after a flood",
            "scour",
            "bridge pile",
            "river bed",
            "local scour",
            "contraction scour",
            "degradation",
            "unsupported length",
            "pile capacity",
            "driving resistance",
            "冲刷",
            "局部冲刷",
            "一般冲刷",
            "河床",
            "桥梁桩基",
            "自由段长度",
            "冲刷后承载力",
            "桩长",
            "GEC 12",
        ),
        inputs=(
            Param(
                "layers",
                "Soil layers from the river bed down to the tip.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param("thickness", "Thickness.", unit="m", symbol="l_i", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "unit_weight",
                        "Effective unit weight, below the water.",
                        unit="kN/m**3",
                        symbol="γ_i'",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "beta",
                        "Side resistance over the vertical effective stress, for sand and gravel. 0 for clay with constant_friction.",
                        unit="1",
                        symbol="β_i",
                        hard_min=0.0,
                    ),
                    Param(
                        "constant_friction",
                        "Side resistance that does not depend on the stress, for clay and rock.",
                        unit="kPa",
                        symbol="f_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            positive("perimeter", "Perimeter of the pile.", "m", "U"),
            positive("tip_area", "Area of the tip.", "m**2", "A_t"),
            zero(
                "tip_coefficient",
                "Tip resistance over the vertical effective stress at the tip, for sand and gravel.",
                "1",
                "N_t",
                "no tip resistance, on the safe side",
            ),
            zero(
                "constant_tip",
                "Tip resistance that does not depend on the stress, for clay and rock.",
                "kPa",
                "q_t",
                "no tip resistance, on the safe side",
            ),
            not_negative(
                "general_scour",
                "Depth of bed that is lost over a wide area: degradation, contraction and general scour.",
                "m",
                "z_g",
            ),
            not_negative("local_scour", "Further depth of the hole around the pile.", "m", "z_l"),
            zero(
                "height_above_bed",
                "Height of the pile head above the river bed before scour.",
                "m",
                "h_0",
                "pile head at the bed",
            ),
            Param(
                "resistance_factor",
                "Resistance factor for the way the resistance is proved.",
                unit="1",
                symbol="φ",
                hard_min=0.05,
                hard_max=1.0,
                required=False,
            ),
            positive("load", "Factored load on the pile.", "kN", "Q", False),
        ),
        outputs=(
            Output("resistance_after", "Nominal resistance after scour.", "kN", "R_n"),
            Output("resistance_before", "Nominal resistance with the full river bed.", "kN", "R_0"),
            Output("side_after", "Side part after scour.", "kN", "R_s"),
            Output("tip_after", "Tip part after scour.", "kN", "R_t"),
            Output("lost_share", "Share of the resistance that is lost.", "percent", "r_l"),
            Output("free_length", "Length of the pile without soil.", "m", "l_u"),
            Output("embedment_after", "Length in the soil after scour.", "m", "l_e"),
            Output("usable_resistance", "Resistance after scour times the factor.", "kN", "φR_n"),
            Output("utilization", "Load over usable resistance.", "percent", "η"),
            Output(
                "driving_resistance",
                "Resistance to reach when the pile is driven, with the soil that scour takes away later.",
                "kN",
                "R_d",
            ),
        ),
        formulas=(
            "z_s = z_g + z_l",
            "σ_v'(z) = Σ γ_i'·l_i − Σ γ_g'·z_g",
            "R_s = U·∫ (β_i·σ_v' + f_i) dz from z_s to the tip",
            "R_t = A_t·(N_t·σ_v' + q_t)",
            "R_n = R_s + R_t",
            "R_d = Q/φ + R_0 − R_n",
            "l_u = z_s + h_0",
        ),
        assumptions=(
            "Local scour takes away the friction in the hole but leaves the stress below unchanged.",
            "General scour also takes away the weight of the lost soil. β and N_t stay the same.",
            "The heave of clay after the soil is gone, which lowers its strength, must be in the values of constant_friction.",
        ),
        limitations=(
            SCOPE,
            "Design for the scour of the design flood, and check again for the check flood as an extreme event.",
            "For sideways loads take the whole scour depth away (C-6607, C-6608) and use free_length for buckling.",
            "Water, ice and debris loads on the free length are extra.",
        ),
        sources=(
            gec12("7.2.9", "Resistance with local and general scour."),
            gec9("6.7.5", "Scour depth for lateral analysis."),
        ),
        related=(
            "mechanical/C-6205",
            "mechanical/C-6607",
            "mechanical/C-6608",
        ),
        formula=_formula,
    )
)
