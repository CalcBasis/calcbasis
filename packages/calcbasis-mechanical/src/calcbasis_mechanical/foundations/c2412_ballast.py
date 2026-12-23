"""mechanical/C-2412 — Ballast against floating of a basement (JGJ 476)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import SCOPE, gb50007, jgj476, positive, zero

CALC_ID = "mechanical/C-2412"


def _formula(v, ctx):
    area, k, material = v["base_area"], v["required_safety"], v["ballast_unit_weight"]
    if v["soil_area"] > area:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: soil_area is larger than base_area.",
            hint="base_area includes the overhang of the base slab.",
        )
    uplift = v["water_unit_weight"] * area * v["water_head"]
    dry, wet = v["soil_above_water"], v["soil_below_water"]
    soil = v["soil_area"] * (v["soil_unit_weight"] * dry + v["saturated_unit_weight"] * wet)
    hold = v["structure_weight"] + soil + v["ballast_weight"] + v["anchor_resistance"]
    missing = max(k * uplift - hold, 0.0)
    safety = hold / uplift
    if safety < k * (1.0 - 1e-9):
        ctx.warn(
            "floats",
            f"The safety against floating is {safety:.3g}, below the required {k:g}: {missing:.4g} kN are missing.",
        )
    inside = v["ballast_area"] if v["ballast_area"] is not None else area - v["soil_area"]
    if inside <= 0.0:
        inside = area
    return {
        "safety": safety,
        "utilization": k / safety,
        "uplift": uplift,
        "holding_force": hold,
        "soil_weight": soil,
        "missing_weight": missing,
        "missing_thickness": missing / (material * inside),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ballast against floating of a basement (JGJ 476)",
        version="1.0.0",
        summary="Safety of a basement, tank or pit against floating with its own weight, soil on the roof or on a base overhang, ballast and anchors, and the ballast that is still missing, to JGJ 476-2019, 7.3.",
        keywords=(
            "buoyancy",
            "flotation",
            "ballast",
            "basement uplift",
            "overhanging base slab",
            "抗浮",
            "压重",
            "地下室上浮",
            "外挑底板",
            "覆土",
            "JGJ 476",
        ),
        inputs=(
            positive("structure_weight", "Weight of the structure with its base slab; no live load.", "kN", "G"),
            positive("base_area", "Area of the base slab with its overhang.", "m**2", "A"),
            positive(
                "water_head", "Height of the design water level above the underside of the base slab.", "m", "h_w"
            ),
            zero(
                "soil_area",
                "Area of the soil that rests on the roof or on the overhang.",
                "m**2",
                "A_s",
                "no soil on the structure",
            ),
            zero(
                "soil_above_water",
                "Height of this soil above the water level.",
                "m",
                "h_1",
                "no soil above the water level",
            ),
            zero(
                "soil_below_water",
                "Height of this soil below the water level.",
                "m",
                "h_2",
                "no soil below the water level",
            ),
            positive(
                "soil_unit_weight",
                "Unit weight of the moist soil.",
                "kN/m**3",
                "γ_s",
                False,
                default=18.0,
                default_reason="usual value for compacted fill",
            ),
            positive(
                "saturated_unit_weight",
                "Unit weight of the saturated soil.",
                "kN/m**3",
                "γ_sat",
                False,
                default=19.0,
                default_reason="usual value for compacted fill below water",
            ),
            zero("ballast_weight", "Ballast that is planned already.", "kN", "G_t", "no ballast yet"),
            zero("anchor_resistance", "Resistance of anchors or tension piles.", "kN", "R", "no anchors"),
            positive(
                "ballast_unit_weight",
                "Unit weight of the ballast.",
                "kN/m**3",
                "γ_b",
                False,
                default=23.0,
                default_reason="usual value for plain concrete",
            ),
            positive(
                "ballast_area",
                "Area on which more ballast can lie; base_area less soil_area if left out.",
                "m**2",
                "A_b",
                False,
            ),
            positive(
                "water_unit_weight",
                "Unit weight of the water.",
                "kN/m**3",
                "γ_w",
                False,
                default=10.0,
                default_reason="usual rounded value for fresh water",
            ),
            positive(
                "required_safety",
                "Required safety against floating.",
                "1",
                "K_s",
                False,
                default=1.05,
                default_reason="GB 50007-2011, 5.4.3, general case; JGJ 476-2019, 3.0.3, sets it by design class",
            ),
        ),
        outputs=(
            Output("safety", "Safety against floating.", "1", "K"),
            Output("utilization", "Required safety over present safety.", "1", "η"),
            Output("uplift", "Buoyancy.", "kN", "S"),
            Output("holding_force", "Sum of all that holds the structure down.", "kN", "W"),
            Output("soil_weight", "Weight of the soil on the structure.", "kN", "G_s"),
            Output("missing_weight", "Ballast that is still missing.", "kN", "ΔG"),
            Output("missing_thickness", "Thickness of this ballast.", "m", "t_b"),
        ),
        formulas=(
            "S = γ_w·A·h_w",
            "G_s = A_s·(γ_s·h_1 + γ_sat·h_2)",
            "W = G + G_s + G_t + R, K = W/S, η = K_s/K",
            "ΔG = K_s·S − W ≥ 0, t_b = ΔG/(γ_b·A_b)",
        ),
        assumptions=(
            "The water below the base stands as high as outside.",
            "Soil below the water level counts with its saturated weight, because the water above the overhang presses on it too and base_area includes the overhang.",
            "The base slab is stiff enough to spread the weight.",
        ),
        limitations=(
            SCOPE,
            "Check the time of construction too, when the soil and the upper floors are missing.",
            "Ballast inside the building raises the base or takes away room: extra digging raises the buoyancy.",
            "Friction on the walls is left out.",
        ),
        sources=(
            jgj476("6.3.3, 7.3.3 and 7.3.4", "Ballast, soil weights and anchors against floating."),
            gb50007("5.4.3", "Safety 1.05 against floating in the general case."),
        ),
        related=(
            "mechanical/L-1303",
            "mechanical/C-1005",
        ),
        formula=_formula,
    )
)
