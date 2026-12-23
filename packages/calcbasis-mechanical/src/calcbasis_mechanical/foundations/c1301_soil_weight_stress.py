"""mechanical/C-1301 — Stress in the ground from the weight of the soil."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import gb50007, positive, zero

CALC_ID = "mechanical/C-1301"
WATER = 9.80665


def _formula(v, ctx):
    rows = v["layers"]
    bottom = sum(row["thickness"] for row in rows)
    depth = bottom if v["depth"] is None else v["depth"]
    if depth > bottom * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the layers end at {bottom:g} m, above the depth of {depth:g} m.",
            hint="Add layers down to the depth in question.",
        )
    if any(row["saturated_unit_weight"] <= WATER for row in rows):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: saturated soil must be heavier than water.",
            hint="saturated_unit_weight is the full weight with water, about 17 to 22 kN/m³, not the weight less buoyancy.",
        )
    table = depth if v["water_depth"] is None else min(v["water_depth"], depth)
    dry = wet = z = 0.0
    for row in rows:
        end = min(z + row["thickness"], depth)
        if end <= z:
            break
        middle = min(max(table, z), end)
        dry += row["unit_weight"] * (middle - z)
        wet += row["saturated_unit_weight"] * (end - middle)
        z = end
    water = WATER * (depth - table)
    total = v["surcharge"] + dry + wet
    return {
        "effective_stress": total - water,
        "total_stress": total,
        "water_pressure": water,
        "used_depth": depth,
        "mean_unit_weight": (dry + wet - water) / depth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stress in the ground from the weight of the soil",
        version="1.0.0",
        summary="Total stress, water pressure and effective stress at a depth below layered ground with a water table, from the weights of the layers.",
        keywords=(
            "overburden pressure",
            "effective stress",
            "pore water pressure",
            "total stress",
            "geostatic stress",
            "自重应力",
            "有效应力",
            "孔隙水压力",
            "上覆压力",
        ),
        inputs=(
            Param(
                "layers",
                "Soil layers from the ground surface down.",
                kind="table",
                max_rows=50,
                fields=(
                    positive("thickness", "Thickness of the layer.", "m", "h_i"),
                    positive(
                        "unit_weight", "Weight of the soil above the water table.", "kN/m**3", "γ_i", hard_max=30.0
                    ),
                    positive(
                        "saturated_unit_weight",
                        "Weight of the soil below the water table, water included.",
                        "kN/m**3",
                        "γ_sat",
                        hard_max=30.0,
                    ),
                ),
            ),
            positive(
                "depth",
                "Depth of the point below the ground. Without it, the bottom of the last layer.",
                "m",
                "z",
                False,
            ),
            Param(
                "water_depth",
                "Depth of the water table below the ground. Without it, the ground is dry.",
                unit="m",
                symbol="z_w",
                required=False,
                hard_min=0.0,
            ),
            zero("surcharge", "Even load on a large area of the ground.", "kPa", "q", "no load on the ground"),
        ),
        outputs=(
            Output("effective_stress", "Stress between the soil grains.", "kPa", "σ'_z"),
            Output("total_stress", "Stress from soil, water and surcharge.", "kPa", "σ_z"),
            Output("water_pressure", "Water pressure.", "kPa", "u"),
            Output("used_depth", "Depth of the result.", "m", "z_u"),
            Output(
                "mean_unit_weight",
                "Mean effective weight of the soil above the depth, γ_m of GB 50007.",
                "kN/m**3",
                "γ_m",
            ),
        ),
        formulas=(
            "σ_z = q + Σ γ_i·h_i, with γ_sat below the water table",
            "u = γ_w·(z − z_w), 0 above the water table",
            "σ'_z = σ_z − u",
            "γ_m = (σ'_z − q)/z",
        ),
        assumptions=(
            "The water stands still, at one table for all layers.",
            "The ground and the layers are level, and the surcharge covers a wide area.",
        ),
        limitations=(
            SCOPE,
            "Not for water that flows up or down, for perched water or for a clay layer that still settles under its own weight.",
            "Suction above the water table is left out.",
        ),
        sources=(
            gb50007(
                "5.2.4 and 5.2.7", "Weights below the water table count less buoyancy; mean weight above the base."
            ),
        ),
        related=(
            "mechanical/C-3001",
            "mechanical/C-3105",
            "mechanical/C-2101",
            "mechanical/C-1303",
        ),
        formula=_formula,
    )
)
