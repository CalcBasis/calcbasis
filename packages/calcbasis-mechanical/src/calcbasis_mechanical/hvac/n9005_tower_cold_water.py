"""mechanical/N-9005 — cold water temperature of a cooling tower at other conditions."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    EGG_TOWER,
    NPTEL_EXAMPLES,
    NPTEL_TOWER,
    PSYCHROLIB,
    WATER_HEAT,
    bisect,
    one_of,
    saturation_from_enthalpy,
    scope_error,
    wet_bulb,
)
from ._tower import AIR, RATIO, characteristic, inlet_air

CALC_ID = "mechanical/N-9005"


def _formula(v, ctx):
    known = one_of(CALC_ID, v, ("cooling_range", "hot_water_temperature"))
    t1, w1, h1, pressure = inlet_air(CALC_ID, v, ctx)
    ratio, merkel = v["water_air_ratio"], v["merkel_number"]
    if v["design_ratio"] is not None:
        relative = round(ratio / v["design_ratio"], 9)
        merkel *= relative ** -v["exponent"]
        if not 0.5 <= relative <= 1.5:
            ctx.warn("ratio_range", "The ratio of water to air is far from the design: the power law is uncertain.")
    wet = saturation_from_enthalpy(h1, pressure)

    def excess(cold):
        hot = cold + v["cooling_range"] if known == "cooling_range" else v["hot_water_temperature"]
        return merkel - characteristic(hot, cold, h1, ratio, pressure)

    top = 90.0 - v["cooling_range"] if known == "cooling_range" else v["hot_water_temperature"]
    if top <= wet + 1e-6:
        raise scope_error(
            CALC_ID, "the warm water is not above the wet bulb temperature.", "The air could not cool it."
        )
    if known == "cooling_range" and excess(top) < 0.0:
        raise scope_error(
            CALC_ID, "the tower is too small for this load: the water would boil.", "Take more air or less load."
        )
    cold = bisect(excess, wet, top)
    hot = cold + v["cooling_range"] if known == "cooling_range" else v["hot_water_temperature"]
    h2 = h1 + ratio * WATER_HEAT * (hot - cold)
    bulb = wet_bulb(t1, w1, pressure)
    return {
        "cold_water_temperature": cold,
        "hot_water_result": hot,
        "range": hot - cold,
        "approach": cold - bulb,
        "merkel_number_result": merkel,
        "wet_bulb": bulb,
        "outlet_enthalpy": h2,
        "outlet_temperature": saturation_from_enthalpy(h2, pressure),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cooling tower at other weather, load or flow: cold water temperature",
        version="1.0.0",
        summary=(
            "Temperature of the cooled water of an existing tower when the wet bulb temperature, the heat load or "
            "the flow of water or air changes, from its tower characteristic."
        ),
        keywords=(
            "cooling tower performance",
            "cold water temperature prediction",
            "cooling tower off design",
            "wet bulb change cooling tower",
            "cooling tower fan speed",
            "tower characteristic curve",
            "冷却塔出水温度",
            "冷却塔变工况",
            "湿球温度变化",
            "冷却塔性能预测",
        ),
        inputs=(
            Param(
                "cooling_range",
                "Cooling range of the water, fixed by the heat load. Give this or the warm water temperature.",
                unit="delta_degC",
                symbol="R_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "hot_water_temperature",
                "Temperature of the warm water.",
                unit="degC",
                symbol="T_hg",
                hard_min=0.0,
                hard_max=90.0,
                required=False,
            ),
            *AIR,
            RATIO,
            Param(
                "merkel_number",
                "Tower characteristic KaV/L at the design ratio of water to air, see mechanical/N-9002.",
                unit="1",
                symbol="M_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "design_ratio",
                "Ratio of water to air that belongs to the characteristic. Leave it out if it is the same.",
                unit="1",
                symbol="λ_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "exponent",
                "Exponent n of the characteristic over the ratio of water to air.",
                unit="1",
                symbol="n_t",
                hard_min=0.0,
                hard_max=2.0,
                default=0.6,
                default_reason="holds for most towers according to EGG-GTH-5775",
            ),
        ),
        outputs=(
            Output("cold_water_temperature", "Temperature of the cooled water.", "degC", "T_c"),
            Output("hot_water_result", "Temperature of the warm water.", "degC", "T_h"),
            Output("range", "Cooling range.", "delta_degC", "R_w"),
            Output("approach", "Cold water above the wet bulb temperature.", "delta_degC", "A_w"),
            Output("merkel_number_result", "Tower characteristic at this ratio.", "1", "M_e"),
            Output("wet_bulb", "Wet bulb temperature of the entering air.", "degC", "t_wb"),
            Output("outlet_enthalpy", "Enthalpy of the leaving air per kg of dry air.", "kJ/kg", "h_2"),
            Output("outlet_temperature", "Temperature of the leaving air if it is saturated.", "degC", "t_2"),
        ),
        formulas=(
            "M_e = M_d·(λ/λ_d)^(−n_t)",
            "∫_{T_c}^{T_h} 4.186·dT/[h_s(T) − h_1 − 4.186·λ·(T − T_c)] = M_e",
            "T_h = T_c + R_g, or T_h = T_hg",
            "R_w = T_h − T_c, A_w = T_c − t_wb",
            "h_2 = h_1 + 4.186·λ·R_w",
        ),
        assumptions=(
            "Counterflow of water and air, with one state of each across the tower.",
            "The air at the surface of the water is saturated at the temperature of the water (Merkel).",
            "The evaporated water is left out of the balance; water has 4.186 kJ/(kg·K).",
            (
                "The characteristic depends only on the ratio of water to air, not on the weather or the temperature "
                "of the water."
            ),
        ),
        limitations=(
            ("The power law holds between half and one and a half times the design ratio; a warning is given outside."),
            "With a fan at a lower speed the flow of air falls about in proportion.",
            "Ice in the tower and uneven water are not covered.",
        ),
        sources=(
            EGG_TOWER,
            NPTEL_TOWER,
            NPTEL_EXAMPLES,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/N-9001",
            "mechanical/N-9002",
            "mechanical/N-9004",
        ),
        formula=_formula,
    )
)
