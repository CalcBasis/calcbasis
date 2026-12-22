"""mechanical/F-9310 — heat recovered from an air compressor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-9310"

ENERGY = Source(
    title="CalcBasis derivation: energy balance of a compressor cooled by water or air",
    license_status="own_derivation",
    note="Nearly all of the electric power leaves a compressor as heat; the share that can be used is an input.",
)


def _formula(v, ctx):
    heat = v["electric_power"] * v["recoverable_share"]
    yearly = heat * v["useful_hours"]
    out = {"heat_power": heat, "yearly_heat": yearly, "fuel_saved": yearly / v["boiler_efficiency"]}
    if v["fuel_price"] is not None:
        out["yearly_saving"] = out["fuel_saved"] * v["fuel_price"]
        if v["investment"] is not None:
            out["payback_time"] = v["investment"] / out["yearly_saving"]
    elif v["investment"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the payback time needs fuel_price.",
            hint="Give the price of a kilowatt hour of the fuel that is saved.",
        )
    if v["water_temperature_rise"] is not None:
        # kW / (kg/L x kJ/(kg·K) x K) = L/s
        out["water_flow"] = 60.0 * heat / (v["water_heat_capacity"] * v["water_temperature_rise"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat recovery from an air compressor: power, hot water and savings",
        version="1.0.0",
        summary=(
            "Heat that can be taken from an air compressor for hot water or space heating, the water flow it "
            "warms by a given temperature, the fuel it saves in a year and the payback time."
        ),
        keywords=(
            "compressor heat recovery",
            "waste heat compressor",
            "hot water from compressor",
            "heat recovery savings",
            "payback heat recovery",
            "空压机余热回收",
            "空压机热水",
            "余热利用",
            "余热回收 节省",
            "投资回收期",
        ),
        inputs=(
            positive("electric_power", "Electric power the compressor takes while it runs.", "kW", "P"),
            Param(
                "recoverable_share",
                "Share of this power that can be used as heat, from the maker of the heat recovery.",
                symbol="x_R",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("useful_hours", "Hours in a year in which the compressor runs and the heat is wanted.", "h", "t"),
            Param(
                "boiler_efficiency",
                "Efficiency of the heating that is replaced.",
                symbol="η_B",
                required=False,
                default=1.0,
                default_reason="electric heating",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.2,
            ),
            positive(
                "fuel_price",
                "Price of a kilowatt hour of that fuel, in your currency, as a plain number.",
                "1",
                "c_E",
                required=False,
            ),
            positive("investment", "Cost of the heat recovery, in the same currency.", "1", "K", required=False),
            positive("water_temperature_rise", "Warming of the water.", "delta_degC", "ΔT", required=False),
            positive(
                "water_heat_capacity",
                "Heat to warm a litre of water by one kelvin.",
                "kJ/(L*K)",
                "c_w",
                required=False,
                default=4.18,
                default_reason="water near room temperature",
            ),
        ),
        outputs=(
            Output("heat_power", "Heat that can be used.", "kW", "P_R"),
            Output("yearly_heat", "Heat used in a year.", "kWh", "E_R"),
            Output("fuel_saved", "Fuel saved in a year.", "kWh", "E_B"),
            Output("yearly_saving", "Money saved in a year, in your currency, as a plain number.", "1", "K_a"),
            Output("payback_time", "Payback time in years.", "1", "t_p"),
            Output("water_flow", "Water that is warmed.", "L/min", "Q_w"),
        ),
        formulas=(
            "P_R = x_R·P, E_R = P_R·t",
            "E_B = E_R/η_B, K_a = E_B·c_E",
            "t_p = K/K_a",
            "Q_w = P_R/(c_w·ΔT)",
        ),
        assumptions=(("The heat is really needed during the hours given."),),
        limitations=(
            (
                "Hot water above the oil temperature of the compressor is not possible; ask the maker for the "
                "highest temperature."
            ),
            ("Pumps, control and upkeep of the heat recovery cost something too and are left out."),
        ),
        sources=(ENERGY,),
        related=(
            "mechanical/F-9304",
            "mechanical/F-9307",
            "mechanical/F-9302",
            "mechanical/F-7206",
        ),
        formula=_formula,
    )
)
