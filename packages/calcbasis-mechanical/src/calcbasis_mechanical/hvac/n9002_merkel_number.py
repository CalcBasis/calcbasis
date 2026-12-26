"""mechanical/N-9002 — tower characteristic after Merkel."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import (
    EGG_TOWER,
    NPTEL_EXAMPLES,
    NPTEL_TOWER,
    PSYCHROLIB,
    WATER_HEAT,
    saturated_enthalpy,
    saturation_from_enthalpy,
)
from ._tower import AIR, CHEBYSHEV, COLD, HOT, RATIO, characteristic, check_water, crossing, driving_force, inlet_air

CALC_ID = "mechanical/N-9002"


def _formula(v, ctx):
    hot, cold, ratio = v["hot_water_temperature"], v["cold_water_temperature"], v["water_air_ratio"]
    _, _, h1, pressure = inlet_air(CALC_ID, v, ctx)
    check_water(CALC_ID, hot, cold, h1, pressure)
    merkel = characteristic(hot, cold, h1, ratio, pressure)
    if merkel == math.inf:
        raise crossing(CALC_ID)
    span = hot - cold
    four = sum(
        1.0 / (saturated_enthalpy(cold + x * span, pressure) - h1 - ratio * WATER_HEAT * x * span) for x in CHEBYSHEV
    )
    h2 = h1 + ratio * WATER_HEAT * span
    return {
        "merkel_number": merkel,
        "merkel_four_point": WATER_HEAT * span / 4.0 * four,
        "transfer_units": ratio * merkel,
        "inlet_enthalpy": h1,
        "outlet_enthalpy": h2,
        "outlet_temperature": saturation_from_enthalpy(h2, pressure),
        "least_difference": min(driving_force(hot, cold, h1, ratio, pressure)),
        "mean_difference": WATER_HEAT * span / merkel,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Merkel number of a cooling tower (KaV/L)",
        version="1.0.0",
        summary=(
            "Tower characteristic KaV/L that a cooling task needs, by integration over the driving enthalpy "
            "difference and by the four-point rule, with the transfer units, the state of the leaving air and the "
            "smallest driving force."
        ),
        keywords=(
            "Merkel number",
            "Merkel equation",
            "KaV/L",
            "cooling tower characteristic",
            "number of transfer units cooling tower",
            "Chebyshev four point method",
            "counterflow cooling tower design",
            "梅克尔数",
            "麦克尔方程",
            "冷却数",
            "冷却塔特性数",
            "切比雪夫法",
        ),
        inputs=(
            HOT,
            COLD,
            *AIR,
            RATIO,
        ),
        outputs=(
            Output("merkel_number", "Tower characteristic KaV/L by integration.", "1", "M_e"),
            Output("merkel_four_point", "The same by the four-point rule.", "1", "M_4"),
            Output("transfer_units", "Overall number of enthalpy transfer units of the air.", "1", "N_OG"),
            Output("inlet_enthalpy", "Enthalpy of the entering air per kg of dry air.", "kJ/kg", "h_1"),
            Output("outlet_enthalpy", "Enthalpy of the leaving air per kg of dry air.", "kJ/kg", "h_2"),
            Output("outlet_temperature", "Temperature of the leaving air if it is saturated.", "degC", "t_2"),
            Output("least_difference", "Smallest driving enthalpy difference per kg of dry air.", "kJ/kg", "Δh_m"),
            Output("mean_difference", "Mean driving enthalpy difference per kg of dry air.", "kJ/kg", "Δh_a"),
        ),
        formulas=(
            "h_2 = h_1 + 4.186·λ·(T_h − T_c)",
            "h(T) = h_1 + 4.186·λ·(T − T_c)",
            "M_e = ∫_{T_c}^{T_h} 4.186·dT/[h_s(T) − h(T)]",
            "M_4 = 4.186·(T_h − T_c)/4·Σ 1/[h_s(T_j) − h(T_j)], T_j = T_c + (0.1, 0.4, 0.6, 0.9)·(T_h − T_c)",
            "N_OG = λ·M_e",
            "Δh_a = 4.186·(T_h − T_c)/M_e",
        ),
        assumptions=(
            "Counterflow of water and air, with one state of each across the tower.",
            "The air at the surface of the water is saturated at the temperature of the water (Merkel).",
            "The evaporated water is left out of the balance; water has 4.186 kJ/(kg·K).",
            "The integral is worked out by Simpson’s rule in 200 steps.",
        ),
        limitations=(
            "The four-point rule loses accuracy when the operating line comes close to the saturation curve.",
            (
                "Compare the number with the curve of the fill at the same ratio of water to air, and add a margin "
                "for uneven flow."
            ),
            "For crossflow towers the number is larger.",
        ),
        sources=(
            NPTEL_TOWER,
            NPTEL_EXAMPLES,
            EGG_TOWER,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/N-9001",
            "mechanical/N-9003",
            "mechanical/N-9004",
            "mechanical/N-9005",
        ),
        formula=_formula,
    )
)
