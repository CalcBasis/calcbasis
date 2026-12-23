"""mechanical/C-1101 — Void ratio, saturation and unit weights of a soil."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import gec6, positive

CALC_ID = "mechanical/C-1101"
WATER = 9.80665


def _formula(v, ctx):
    w, g = v["water_content"] / 100.0, v["specific_gravity"]
    dry = v["unit_weight"] / (1.0 + w)
    e = g * WATER / dry - 1.0
    if e <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the soil would be denser than its grains (void ratio {e:.3g}).",
            hint="Check the unit weight, the water content and the specific gravity.",
        )
    s = w * g / e
    if s > 1.03:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the water would fill {100.0 * s:.4g} % of the voids. More than 100 % is not possible.",
            hint="One of the three values is wrong. Saturated soil gives 100 %, give or take the error of the tests.",
        )
    if s > 1.0 + 1e-9:
        ctx.warn(
            "above_saturation",
            f"The saturation of {100.0 * s:.4g} % is just above 100 %, from the scatter of the tests.",
        )
    saturated = (g + e) * WATER / (1.0 + e)
    return {
        "void_ratio": e,
        "porosity": 100.0 * e / (1.0 + e),
        "saturation": 100.0 * s,
        "dry_unit_weight": dry,
        "saturated_unit_weight": saturated,
        "buoyant_unit_weight": saturated - WATER,
        "full_water_content": 100.0 * e / g,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Void ratio, saturation and unit weights of a soil",
        version="1.0.0",
        summary="Dry, saturated and buoyant unit weight, void ratio, porosity and degree of saturation from the unit weight, the water content and the specific gravity of the grains.",
        keywords=(
            "phase relations",
            "void ratio",
            "porosity",
            "degree of saturation",
            "dry unit weight",
            "buoyant unit weight",
            "土的三相",
            "孔隙比",
            "饱和度",
            "干重度",
            "浮重度",
        ),
        inputs=(
            positive("unit_weight", "Unit weight of the soil as it is, with its water.", "kN/m**3", "γ", hard_max=30.0),
            Param(
                "water_content",
                "Weight of the water over the weight of the dry grains.",
                unit="percent",
                symbol="w",
                hard_min=0.0,
            ),
            positive(
                "specific_gravity",
                "Weight of the grains over the weight of the same volume of water.",
                "1",
                "G_s",
                hard_max=8.0,
                soft_min=2.5,
                soft_max=2.9,
                range_reason="most mineral soils lie between 2.6 and 2.8",
            ),
        ),
        outputs=(
            Output("void_ratio", "Volume of the voids over the volume of the grains.", "1", "e"),
            Output("porosity", "Volume of the voids over the whole volume.", "percent", "n"),
            Output("saturation", "Part of the voids that is filled with water.", "percent", "S_r"),
            Output("dry_unit_weight", "Weight of the grains in a unit volume.", "kN/m**3", "γ_d"),
            Output("saturated_unit_weight", "Unit weight with all voids full of water.", "kN/m**3", "γ_sat"),
            Output("buoyant_unit_weight", "Unit weight below the water table, less buoyancy.", "kN/m**3", "γ'"),
            Output("full_water_content", "Water content with all voids full.", "percent", "w_sat"),
        ),
        formulas=(
            "γ_d = γ/(1 + w)",
            "e = G_s·γ_w/γ_d − 1, n = e/(1 + e)",
            "S_r = w·G_s/e",
            "γ_sat = (G_s + e)·γ_w/(1 + e)",
            "γ' = γ_sat − γ_w, w_sat = e/G_s",
        ),
        assumptions=(
            "The voids keep their volume when water fills them.",
            "Water weighs 9.80665 kN/m³.",
        ),
        limitations=(
            SCOPE,
            "Not for soil that swells or collapses when it gets wet, and not for frozen or salty ground.",
        ),
        sources=(gec6("Table 4-3, equations 4-6 to 4-20", "Weight and volume relations of soil."),),
        related=(
            "mechanical/C-1301",
            "mechanical/C-1102",
            "mechanical/C-1106",
        ),
        formula=_formula,
    )
)
