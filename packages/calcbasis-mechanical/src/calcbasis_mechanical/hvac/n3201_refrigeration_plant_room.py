"""mechanical/N-3201 — ventilation of a refrigeration plant room."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736

CALC_ID = "mechanical/N-3201"


def _formula(v, ctx):
    plant, area = v["plant"], v["floor_area"]
    volume = area * v["room_height"]
    root = None if v["charge"] is None else math.sqrt(v["charge"])
    out, flows = {}, []
    if v["heat"] is not None:
        out["heat_flow"] = 3600.0 * v["heat"] / (1.01 * v["density"] * v["temperature_rise"])
        flows.append(out["heat_flow"])
    if plant == "fluorocarbon":
        flows.append(9.0 * area if flows else v["daily_changes"] * volume)
        least = 12.0 * volume
        if root is not None:
            out["charge_flow"], out["free_area"] = 247.8 * root, 0.138 * root
        else:
            ctx.warn("no_charge", "Without the charge of refrigerant only the 12 air changes are checked.")
    elif plant == "ammonia":
        flows.append(3.0 * volume)
        least = max(183.0 * area, 34000.0)
    else:
        gas = plant == "gas_absorption"
        flows.append((6.0 if gas else 3.0) * volume)
        least = (12.0 if gas else 6.0) * volume
    daily = max(flows)
    emergency = max(least, out.get("charge_flow", 0.0))
    if daily > emergency:
        ctx.warn("daily_larger", "The daily flow is larger than the emergency flow: the fans serve both.")
    return out | {
        "daily_flow": daily,
        "emergency_flow": emergency,
        "minimum_flow": least,
        "supply_flow": daily + v["combustion_air"],
        "emergency_changes": emergency / volume,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Refrigeration plant room: daily and emergency ventilation (GB 50736)",
        version="1.0.0",
        summary=(
            "Air flows of a machine room with chillers: daily ventilation from the heat or the air changes, "
            "emergency ventilation from the refrigerant charge, the air changes or the floor area for ammonia, "
            "and the free openings when the room is ventilated by itself."
        ),
        keywords=(
            "refrigeration machinery room ventilation",
            "chiller plant room ventilation",
            "refrigerant leak ventilation",
            "ammonia machine room ventilation",
            "制冷机房通风",
            "事故通风量",
            "氨机房通风",
            "氟利昂机房",
            "冷水机组机房",
            "制冷剂泄漏",
        ),
        inputs=(
            Param(
                "plant",
                "fluorocarbon: halogenated refrigerants. ammonia: ammonia plant. gas_absorption, oil_absorption: direct-fired lithium bromide chillers with gas or oil.",
                kind="choice",
                choices=("fluorocarbon", "ammonia", "gas_absorption", "oil_absorption"),
                default="fluorocarbon",
                default_reason="most chillers",
            ),
            Param(
                "floor_area",
                "Floor area of the room.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("room_height", "Height of the room.", unit="m", symbol="H_r", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "charge",
                "Refrigerant in the largest single system.",
                unit="kg",
                symbol="G",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "heat", "Heat that the machines give to the room.", unit="kW", symbol="Q", hard_min=0.0, required=False
            ),
            Param(
                "temperature_rise",
                "Permitted rise of the room above the air that enters.",
                unit="delta_degC",
                symbol="Δt",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
                soft_max=10.0,
                range_reason="at most 10 K in the explanation of the code",
                default=10.0,
                default_reason="limit in the explanation of the code",
            ),
            Param(
                "daily_changes",
                "Air changes for daily ventilation when the heat of the machines is not known.",
                unit="1/h",
                symbol="n_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=4.0,
                soft_max=6.0,
                range_reason="4 to 6 per hour in the code",
                default=6.0,
                default_reason="upper value of the code",
            ),
            Param(
                "combustion_air",
                "Air that burners take from the room.",
                unit="m**3/h",
                symbol="L_c",
                hard_min=0.0,
                default=0.0,
                default_reason="no burners",
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
        ),
        outputs=(
            Output("daily_flow", "Daily exhaust.", "m**3/h", "L_d"),
            Output("emergency_flow", "Exhaust in an accident.", "m**3/h", "L_s"),
            Output("charge_flow", "Flow by the charge of refrigerant.", "m**3/h", "L_g"),
            Output("minimum_flow", "Least emergency flow by air changes or floor area.", "m**3/h", "L_m"),
            Output("heat_flow", "Flow that carries off the heat.", "m**3/h", "L_q"),
            Output("supply_flow", "Supply air for daily operation: exhaust and combustion air.", "m**3/h", "L_z"),
            Output("free_area", "Free opening for ventilation without fans.", "m**2", "F_o"),
            Output("emergency_changes", "Air changes in an accident.", "1/h", "n_s"),
        ),
        formulas=(
            "L_q = 3600·Q/(1.01·ρ·Δt)",
            "L_d = max(9·A_f, L_q), L_d = n_d·V_r without Q (fluorocarbon)",
            "L_d ≥ 3·V_r (ammonia, oil), L_d ≥ 6·V_r (gas)",
            "L_g = 247.8·√G, F_o = 0.138·√G (fluorocarbon)",
            "L_m = 12·V_r (fluorocarbon, gas), L_m = 6·V_r (oil)",
            "L_m = max(183·A_f, 34 000 m³/h) (ammonia)",
            "L_s = max(L_m, L_g), n_s = L_s/V_r",
            "L_z = L_d + L_c, V_r = A_f·H_r",
        ),
        assumptions=("The equations with √G give m³/h and m² for G in kg.",),
        limitations=(
            "The code gives the equation with the charge in its explanation, as a rule of practice.",
            ("Modern refrigerants with low flammability, propane and carbon dioxide have safety rules of their own."),
            (
                "Ammonia: explosion-proof fans, inlets high up. Heavy refrigerants: inlets near the floor, upper edge "
                "at most 1.2 m above it."
            ),
        ),
        sources=(GB_50736,),
        related=(
            "mechanical/N-3113",
            "mechanical/N-3202",
        ),
        formula=_formula,
    )
)
