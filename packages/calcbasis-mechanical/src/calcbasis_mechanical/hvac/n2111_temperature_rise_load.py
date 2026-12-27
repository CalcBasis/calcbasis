"""mechanical/N-2111 — cooling load the fans, the pumps and the ducts add."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MEASURES_RISE

CALC_ID = "mechanical/N-2111"


def _formula(v, ctx):
    correction = 1.0 if v["motor"] == "in_air" else v["motor_efficiency"]
    rise = 0.0008 * v["fan_pressure"] * correction / (v["fan_efficiency"] * v["motor_efficiency"])
    air = v["density"] * v["specific_heat"] * v["air_flow"] / 3600.0
    fan_load = air * rise
    out = {"fan_temperature_rise": rise, "fan_load": fan_load}
    if v["supply_difference"] is not None:
        out["fan_share"] = rise / v["supply_difference"]
    total = fan_load
    if v["water_flow"] is not None and v["pump_head"] is not None:
        pump_rise = 9.80665 * v["pump_head"] / (4186.8 * v["pump_efficiency"])  # J/kg over J/(kg·K)
        pump_load = 1000.0 * 4.1868 * v["water_flow"] * pump_rise / 3600.0
        out["pump_temperature_rise"] = pump_rise
        out["pump_load"] = pump_load
        total += pump_load
    if v["duct_length"] is not None:
        length = v["duct_length"]
        rate = 0.10 if length > 20.0 else 0.05 if length >= 10.0 else 0.0
        out["leakage_rate"] = rate
        if v["base_load"] is not None:
            out["leakage_load"] = rate * v["base_load"]
            total += rate * v["base_load"]
        elif rate > 0.0:
            ctx.warn("no_base_load", "Give the load of the unit to turn the leakage rate into a load.")
    out["total_addition"] = total
    if v["base_load"] is not None:
        out["total_load"] = v["base_load"] + total
        out["addition_share"] = total / v["base_load"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling load that the fan, the pump and a leaking duct add to the cold source",
        version="1.0.1",
        summary=(
            "Additions that clause 5.2 of the technical measures puts on the load of the cold source: the "
            "temperature a fan adds to the air it moves and the load that follows, the temperature a pump adds to "
            "the water it moves, and the loss of a supply duct that leaks, with the share each of them is of the "
            "load."
        ),
        keywords=(
            "fan temperature rise",
            "pump temperature rise",
            "duct leakage cooling load",
            "additions to the load of the chiller",
            "heat the fan motor adds",
            "风机温升",
            "水泵温升",
            "风管漏风",
            "冷源附加冷负荷",
            "输送能耗附加",
        ),
        inputs=(
            Param("air_flow", "Air the fan moves.", unit="m**3/h", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "fan_pressure",
                "Total pressure the fan makes.",
                unit="Pa",
                symbol="H",
                hard_min=10.0,
                hard_max=10000.0,
                default=800.0,
                default_reason="a usual air handling unit",
            ),
            Param(
                "fan_efficiency",
                "Efficiency of the fan at its working point.",
                symbol="η_1",
                hard_min=0.1,
                hard_max=1.0,
                default=0.6,
                default_reason="a usual centrifugal fan",
            ),
            Param(
                "motor_efficiency",
                "Efficiency of the motor.",
                symbol="η_2",
                hard_min=0.1,
                hard_max=1.0,
                default=0.85,
                default_reason="the value the clause works its table out with",
            ),
            Param(
                "motor",
                "in_air: the motor sits in the air stream, so all of its loss ends up in the air. out_of_air: it sits outside, and only the shaft power does.",
                kind="choice",
                choices=("in_air", "out_of_air"),
                default="out_of_air",
                default_reason="the usual arrangement of an air handling unit",
            ),
            Param(
                "supply_difference",
                "Difference between the room and the supply air, to report what share of it the fan takes up.",
                unit="K",
                symbol="Δt_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
                required=False,
            ),
            Param(
                "water_flow",
                "Water the pump moves, for the rise the pump adds.",
                unit="m**3/h",
                symbol="G",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "pump_head", "Head of the pump.", unit="m", symbol="H_p", hard_min=0.0, hard_max=200.0, required=False
            ),
            Param(
                "pump_efficiency",
                "Efficiency of the pump at its working point.",
                symbol="η_p",
                hard_min=0.1,
                hard_max=1.0,
                default=0.7,
                default_reason="a usual end suction pump",
            ),
            Param(
                "duct_length",
                "Length of the supply duct that runs outside the conditioned space, for the leakage of clause 5.2.7: 10 % over 20 m, 5 % from 10 to 20 m, nothing below 10 m.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_max=1000.0,
                required=False,
            ),
            Param(
                "base_load",
                "Load of the air handling unit, for the leakage and for the shares.",
                unit="kW",
                symbol="Q_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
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
            Param(
                "specific_heat",
                "Specific heat of the air at constant pressure.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.9,
                hard_max=1.2,
                default=1.005,
                default_reason="dry air near room temperature",
            ),
        ),
        outputs=(
            Output("fan_temperature_rise", "Temperature the fan adds to the air.", "K", "Δt_f"),
            Output("fan_load", "Cooling load of that rise.", "kW", "Q_f"),
            Output("fan_share", "That rise over the supply difference.", "1", "x_f"),
            Output("pump_temperature_rise", "Temperature the pump adds to the water.", "K", "Δt_p"),
            Output("pump_load", "Cooling load of that rise.", "kW", "Q_p"),
            Output("leakage_rate", "Addition for a leaking supply duct.", "1", "β_l"),
            Output("leakage_load", "Cooling load of that leakage.", "kW", "Q_l"),
            Output("total_addition", "The three additions together.", "kW", "Q_a"),
            Output("total_load", "Load of the cold source: the load of the unit with the additions.", "kW", "Q"),
            Output("addition_share", "The additions over the load of the unit.", "1", "β"),
        ),
        formulas=(
            "Δt_f = 0.0008·H·η/(η_1·η_2)",
            "η = 1 when the motor sits in the air stream, η = η_2 when it does not",
            "Q_f = ρ·c_p·L·Δt_f/3600",
            "Δt_p = g·H_p/(c_w·η_p)",
            "Q_p = ρ_w·c_w·G·Δt_p/3600",
            "β_l = 0.10 over 20 m, 0.05 from 10 to 20 m, 0 below",
            "Q = Q_0 + Q_f + Q_p + Q_l",
        ),
        assumptions=(
            "All of the work the fan does on the air ends up as heat in it, which formula 5.2.5 assumes.",
            ("All of the work the pump does on the water ends up as heat in it, and the motor sits outside the water."),
            "Water has 1000 kg/m³ and 4.1868 kJ/(kg·K).",
            (
                "The rise of the fan is worked out with the pressure and the efficiencies at the working point, not "
                "at the rated one."
            ),
        ),
        limitations=(
            (
                "The rises of the fan and of the pump are the work that becomes heat. What the casings pick up from "
                "the room around them is not in them, as the note of table 5.2.5 says."
            ),
            (
                "The clause gives the rise of ducts, of pipes and of tanks in tables of estimated values, which are "
                "not in this calculation. Where a duct runs through a warm space, work its gain out from the layers, "
                "for example with mechanical/H-3108."
            ),
            (
                "The leakage rates are for supply ducts. The clause does not count them where both the supply and the "
                "return run inside the conditioned space, and it does not put them in the pressure drop of the duct."
            ),
            (
                "The page of the technical measures leaves the efficiency of the fan out of the list of symbols of "
                "formula 5.2.5; it is read here as the efficiency of the fan at its working point, which is what the "
                "two forms of the formula need."
            ),
        ),
        sources=(MEASURES_RISE,),
        related=(
            "mechanical/Q-1105",
            "mechanical/N-2101",
            "mechanical/N-5109",
            "mechanical/H-3108",
        ),
        formula=_formula,
    )
)
