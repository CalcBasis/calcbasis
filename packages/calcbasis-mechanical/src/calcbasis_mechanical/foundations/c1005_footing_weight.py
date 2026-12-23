"""mechanical/C-1005 — weight of a footing with the soil on it, less buoyancy."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import SCOPE, gb50007, jgj6, positive, zero

CALC_ID = "mechanical/C-1005"


def _formula(v, ctx):
    area, depth, concrete, water = v["base_area"], v["depth"], v["concrete_volume"], v["water_height"]
    total = area * depth
    if concrete > total:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {concrete:g} m³ of concrete do not fit into {area:g} m² times {depth:g} m.",
            hint="Count only the concrete between the underside of the footing and ground level.",
        )
    if water > depth:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the water stands {water - depth:.4g} m above ground level.",
            hint="water_height is measured from the underside of the footing and ends at ground level here.",
        )
    footing = v["concrete_unit_weight"] * concrete
    soil = v["soil_unit_weight"] * (total - concrete)
    uplift = v["water_unit_weight"] * area * water
    weight = footing + soil - uplift
    if weight <= 0.0:
        ctx.warn("floats", "The buoyancy is larger than the weight: check the footing against floating.")
    return {
        "weight": weight,
        "pressure": weight / area,
        "mean_unit_weight": (footing + soil) / total,
        "concrete_weight": footing,
        "soil_weight": soil,
        "buoyancy": uplift,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Weight of a footing with the soil on it, less buoyancy (GB 50007)",
        version="1.0.0",
        summary=(
            "Weight G_k of a footing and of the soil above its base, with the buoyancy below the water table taken off, for "
            "the soil pressure to GB 50007-2011, 5.2.2."
        ),
        keywords=(
            "footing self weight",
            "backfill weight",
            "buoyancy footing",
            "groundwater",
            "基础自重",
            "覆土重",
            "浮力",
            "地下水",
            "GB 50007",
        ),
        inputs=(
            positive("base_area", "Area of the underside of the footing.", "m**2", "A"),
            positive("depth", "Depth from ground level to the underside of the footing.", "m", "d"),
            positive("concrete_volume", "Volume of the footing and of the pedestal below ground level.", "m**3", "V_c"),
            positive("soil_unit_weight", "Unit weight of the soil on the footing.", "kN/m**3", "γ_s"),
            positive(
                "concrete_unit_weight",
                "Unit weight of the reinforced concrete.",
                "kN/m**3",
                "γ_c",
                False,
                default=25.0,
                default_reason="usual value for reinforced concrete",
            ),
            zero(
                "water_height",
                "Height of the water table above the underside of the footing.",
                "m",
                "h_w",
                "dry ground",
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
        ),
        outputs=(
            Output("weight", "Weight of footing and soil, less buoyancy.", "kN", "G_k"),
            Output("pressure", "The same per area of the base.", "kPa", "g_k"),
            Output("mean_unit_weight", "Mean unit weight of concrete and soil together.", "kN/m**3", "γ_G"),
            Output("concrete_weight", "Weight of the concrete.", "kN", "G_c"),
            Output("soil_weight", "Weight of the soil.", "kN", "G_s"),
            Output("buoyancy", "Weight of the water that the base displaces.", "kN", "U"),
        ),
        formulas=(
            "G_c = γ_c·V_c, G_s = γ_s·(A·d − V_c)",
            "U = γ_w·A·h_w",
            "G_k = G_c + G_s − U, g_k = G_k/A, γ_G = (G_c + G_s)/(A·d)",
        ),
        assumptions=(
            "The soil stands straight up from the edges of the base; friction on its sides does not count.",
            "One unit weight holds for the whole soil. Where much of it lies below water, use a mean with the saturated value.",
        ),
        limitations=(SCOPE, "For the resistance against uplift use mechanical/C-2407 or mechanical/C-2412."),
        sources=(
            gb50007("5.2.2", "G_k is the weight of the footing and of the soil on it."),
            jgj6("5.3.2", "Buoyancy is taken off below the steady water table."),
        ),
        related=("mechanical/C-2001", "mechanical/C-2008", "mechanical/C-1006"),
        formula=_formula,
    )
)
