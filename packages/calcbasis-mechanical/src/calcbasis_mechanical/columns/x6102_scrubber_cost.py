"""mechanical/X-6102 — cost of a packed scrubber."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, positive, value_error
from .x4106_film_unit_heights import EPA_ABSORBER

CALC_ID = "mechanical/X-6102"


FOOT = 0.3048


def _formula(v, ctx):
    sizes = v["diameter"], v["packed_height"]
    if (v["tower_surface"] is None) == (None in sizes) and (v["tower_surface"] is not None or None in sizes):
        raise value_error(
            CALC_ID, "give either the surface of the tower or its diameter and packed height.", "One of both is enough."
        )
    if v["tower_surface"] is not None:
        if sizes != (None, None):
            raise value_error(CALC_ID, "the surface and the size are both given.", "One of both is enough.")
        surface = v["tower_surface"] / FOOT**2
    else:
        wide = sizes[0] / FOOT
        surface = math.pi * wide * (1.40 * sizes[1] / FOOT + 1.02 * wide + 2.81 + 0.5 * wide)
    for a, b, what in (("gas_flow", "pressure_loss", "fan"), ("liquid_flow", "pump_pressure", "pump")):
        if (v[a] is None) != (v[b] is None):
            raise value_error(CALC_ID, f"the {what} needs both its flow and its pressure.", "Give both or none.")
    power = 0.0
    if v["gas_flow"] is not None:
        power += v["gas_flow"] / 3600.0 * v["pressure_loss"] / 1000.0 / v["drive_efficiency"]
    if v["liquid_flow"] is not None:
        power += v["liquid_flow"] / 3600.0 * v["pump_pressure"] / v["drive_efficiency"]
    tower = 115.0 * surface * v["material_factor"] * v["price_index"]
    equipment = tower + v["packing_cost"] + v["auxiliary_cost"]
    invest = 2.20 * 1.18 * equipment
    hours, rate = v["hours"], v["interest"] / 100.0
    labor = hours / 16.0 * (1.15 * v["operator_wage"] + 2.0 * v["maintenance_wage"])
    current = power * hours * v["power_price"]
    alkali = v["alkali_flow"] * hours * v["alkali_price"]
    water = v["blowdown"] * hours * (v["water_price"] + v["wastewater_price"])
    recovery = rate / -math.expm1(-v["life"] * math.log1p(rate)) if rate > 1e-9 else 1.0 / v["life"]
    direct = labor + current + alkali + water
    indirect = 0.60 * labor + (0.04 + recovery) * invest
    if not 69.0 <= surface <= 1507.0:
        ctx.warn("tower_size", "The tower lies outside of the offers behind the price line, 6.4 to 140 m² of surface.")
    return {
        "tower_surface_used": surface * FOOT**2,
        "tower_cost": tower,
        "equipment_cost": equipment,
        "purchased_cost": 1.18 * equipment,
        "investment": invest,
        "power": power,
        "labor_cost": labor,
        "power_cost": current,
        "alkali_cost": alkali,
        "water_cost": water,
        "direct_cost": direct,
        "indirect_cost": indirect,
        "annual_cost": direct + indirect,
        "recovery_factor": recovery,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Packed scrubber for acid gas: investment and yearly cost (EPA cost manual)",
        version="1.0.0",
        summary=(
            "Study estimate of what a packed tower for acid gas costs to buy, install and run, from its surface, "
            "packing, fan, pump, water, alkali and labour, after the cost manual of the EPA."
        ),
        keywords=(
            "packed tower scrubber cost",
            "absorber total annual cost",
            "EPA cost manual gas absorber",
            "acid gas scrubber cost estimate",
            "total capital investment scrubber",
            "洗涤塔 投资",
            "填料洗涤塔 造价",
            "洗涤塔 年运行费用",
            "酸性气体 洗涤 成本",
            "EPA 成本手册 吸收塔",
        ),
        inputs=(
            positive(
                "tower_surface",
                "Outer surface of the tower. Give it, or the diameter and the packed height.",
                "m**2",
                "S",
                required=False,
            ),
            positive("diameter", "Diameter of the tower.", "m", "D", required=False),
            positive("packed_height", "Height of the packing.", "m", "H_p", required=False),
            positive(
                "price_index",
                "Price level today over that of the third quarter of 1991, from a price index of chemical plants.",
                "1",
                "i_p",
                hard_max=100.0,
            ),
            positive(
                "material_factor",
                "Cost of the shell material over reinforced plastic: 1.10 to 1.75 for stainless steel 304, 0.80 to 1.10 for polypropylene, 0.50 to 0.90 for PVC.",
                "1",
                "f_M",
                hard_max=20.0,
                default=1.0,
                default_reason="glass fibre reinforced plastic",
            ),
            Param("packing_cost", "Cost of the packing today.", symbol="C_K", hard_min=0.0),
            Param("auxiliary_cost", "Cost of fan, motor and pumps today.", symbol="C_X", hard_min=0.0),
            positive(
                "hours",
                "Hours of operation in a year.",
                "h",
                "t_a",
                hard_max=8784.0,
                default=8000.0,
                default_reason="value of the example in the manual",
            ),
            Param("operator_wage", "Wage of an operator for an hour.", symbol="w_O", hard_min=0.0),
            Param("maintenance_wage", "Wage for maintenance for an hour.", symbol="w_M", hard_min=0.0),
            positive("gas_flow", "Gas flow at the fan.", "m**3/h", "Q_g", required=False),
            positive("pressure_loss", "Pressure loss that the fan must overcome.", "Pa", "Δp_g", required=False),
            positive("liquid_flow", "Liquid that the pump circulates.", "m**3/h", "Q_l", required=False),
            positive("pump_pressure", "Pressure rise of the pump.", "kPa", "Δp_l", required=False),
            inner_fraction(
                "drive_efficiency",
                "Efficiency of fan or pump with its motor.",
                "η",
                default=0.7,
                default_reason="value of the example in the manual",
            ),
            Param(
                "power_price",
                "Price of a kilowatt-hour.",
                symbol="c_e",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "blowdown",
                "Liquid that is drained and replaced by water.",
                unit="m**3/h",
                symbol="Q_b",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "water_price",
                "Price of a cubic metre of water.",
                symbol="c_w",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "wastewater_price",
                "Price for a cubic metre of waste water.",
                symbol="c_b",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "alkali_flow",
                "Alkali that is bought, as delivered.",
                unit="kg/h",
                symbol="m_a",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "alkali_price",
                "Price of a kilogram of it.",
                symbol="c_a",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "interest",
                "Interest rate.",
                unit="%",
                symbol="i",
                hard_min=0.0,
                hard_max=100.0,
                default=7.0,
                default_reason="value of the manual",
            ),
            positive(
                "life",
                "Life of the plant in years.",
                "1",
                "n",
                hard_max=100.0,
                default=15.0,
                default_reason="value of the manual",
            ),
        ),
        outputs=(
            Output("tower_surface_used", "Outer surface of the tower.", "m**2", "S_T"),
            Output("tower_cost", "Tower without packing.", "1", "C_T"),
            Output("equipment_cost", "Tower, packing and auxiliaries.", "1", "C_E"),
            Output("purchased_cost", "The same with instruments, taxes and freight.", "1", "C_P"),
            Output("investment", "Total capital investment.", "1", "C_I"),
            Output("power", "Electric power of fan and pump.", "kW", "P_e"),
            Output("labor_cost", "Operation and maintenance with material, per year.", "1", "C_L"),
            Output("power_cost", "Electricity per year.", "1", "C_S"),
            Output("alkali_cost", "Alkali per year.", "1", "C_A"),
            Output("water_cost", "Water and waste water per year.", "1", "C_W"),
            Output("direct_cost", "Direct cost per year.", "1", "C_D"),
            Output("indirect_cost", "Indirect cost per year, with the capital recovery.", "1", "C_N"),
            Output("annual_cost", "Total cost per year.", "1", "C_Y"),
            Output("recovery_factor", "Capital recovery factor.", "1", "f_R"),
        ),
        formulas=(
            "H_T = 1.40·H_p + 1.02·D + 2.81, S_T = π·D·(H_T + D/2), in ft and ft²",
            "C_T = 115·S_T·f_M·i_p, S_T in ft²",
            "C_E = C_T + C_K + C_X, C_P = 1.18·C_E, C_I = 2.20·C_P",
            "P_e = (Q_g·Δp_g/3600 + Q_l·Δp_l/3.6)/(1000·η)",
            "C_L = (t_a/16)·(1.15·w_O + 2·w_M)",
            "C_S = P_e·t_a·c_e, C_A = m_a·t_a·c_a, C_W = Q_b·t_a·(c_w + c_b)",
            "C_D = C_L + C_S + C_A + C_W",
            "f_R = i·(1 + i)^n/[(1 + i)^n − 1]",
            "C_N = 0.60·C_L + (0.04 + f_R)·C_I, C_Y = C_D + C_N",
        ),
        assumptions=(
            (
                "All prices are in one currency. The tower price of 1991 is in US dollars: the price index must also "
                "hold the exchange rate for another currency."
            ),
            (
                "Half an hour of operation and half an hour of maintenance per shift of 8 h, 15 % for supervision, "
                "material as much as the maintenance labour, 60 % overhead on both."
            ),
            "4 % of the investment per year for administration, property tax and insurance.",
        ),
        limitations=(
            (
                "A study estimate: the manual gives ± 30 % for new plants of 1991. An index over more than 30 years "
                "adds to this; ask for offers before you decide."
            ),
            "Site preparation and buildings, a refit in an old plant and ducts are not in it.",
            "The line for the tower comes from offers for 6.4 to 140 m² of surface.",
        ),
        sources=(EPA_ABSORBER,),
        related=(
            "mechanical/X-6101",
            "mechanical/X-4106",
            "mechanical/X-6104",
            "mechanical/S-4102",
        ),
        formula=_formula,
    )
)
