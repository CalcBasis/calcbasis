"""mechanical/F-7204 — size of a water-cooled oil cooler."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._heat import HEAT_CAPACITY, HEAT_DENSITY
from ._oil import positive

COOLER_BALANCE = Source(
    title="CalcBasis derivation: heat balance of oil and water with the logarithmic mean temperature difference",
    license_status="own_derivation",
    note="Both streams keep their heat capacity and the heat transfer coefficient is the same all along the surface; the "
    "mean of the temperature difference is then the logarithmic one.",
)

CALC_ID = "mechanical/F-7204"


def _formula(v, ctx):
    heat = v["heat"]
    oil_rate = v["density"] * v["specific_heat"] * v["oil_flow"] / 6.0e7
    water_rate = v["water_density"] * v["water_specific_heat"] * v["water_flow"] / 6.0e7
    oil_in, water_in = v["oil_inlet_temperature"], v["water_inlet_temperature"]
    oil_out, water_out = oil_in - heat / oil_rate, water_in + heat / water_rate
    if v["arrangement"] == "counterflow":
        ends = oil_in - water_out, oil_out - water_in
    else:
        ends = oil_in - water_in, oil_out - water_out
    if min(ends) <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no cooler of any size can take away this heat: the oil would leave at {oil_out:.1f} °C and the "
            f"water at {water_out:.1f} °C. No result is returned.",
            hint="Let more water or more oil flow, take colder water, or allow warmer oil.",
        )
    big, small = max(ends), min(ends)
    mean = big if big - small < 1e-6 * big else (big - small) / math.log(big / small)
    mean *= v["correction_factor"]
    area = 1000.0 * heat / (v["heat_transfer_coefficient"] * mean)
    if water_out > 50.0:
        ctx.warn("water_gets_hot", "The water leaves at more than 50 °C, where hard water can form scale.")
    return {
        "area": area * (1.0 + v["reserve"]),
        "oil_outlet_temperature": oil_out,
        "water_outlet_temperature": water_out,
        "mean_temperature_difference": mean,
        "needed_conductance": heat / mean,
        "specific_cooling": heat / (oil_in - water_in),
        "effectiveness": heat / (min(oil_rate, water_rate) * (oil_in - water_in)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Water-cooled oil cooler: surface, outlet temperatures and mean temperature difference",
        version="1.0.0",
        summary=(
            "Surface a water-cooled plate or tube cooler for hydraulic oil needs, from the heat, the flows and "
            "inlet temperatures of oil and water and the heat transfer coefficient, with both outlet temperatures "
            "and the logarithmic mean temperature difference."
        ),
        keywords=(
            "water cooled oil cooler size",
            "hydraulic oil cooler LMTD",
            "plate cooler hydraulic oil",
            "shell and tube oil cooler area",
            "cooling water flow oil cooler",
            "水冷却器 选型",
            "油水冷却器 面积",
            "板式冷却器 液压油",
            "水冷 换热面积 液压站",
            "对数平均温差 油冷却器",
        ),
        inputs=(
            positive("heat", "Heat the cooler has to take away.", "kW", "P"),
            positive("oil_flow", "Oil flow through the cooler.", "L/min", "Q_o"),
            Param(
                "oil_inlet_temperature",
                "Temperature of the oil at the inlet.",
                unit="degC",
                symbol="T_1",
                hard_min=-60.0,
                hard_max=300.0,
            ),
            positive("water_flow", "Flow of the cooling water.", "L/min", "Q_w"),
            Param(
                "water_inlet_temperature",
                "Temperature of the water at the inlet.",
                unit="degC",
                symbol="t_1",
                hard_min=-60.0,
                hard_max=100.0,
            ),
            positive(
                "heat_transfer_coefficient",
                "Heat transfer coefficient from oil to water, from the maker.",
                "W/(m**2*K)",
                "k",
                soft_min=50.0,
                soft_max=2000.0,
                range_reason="oil coolers lie between some hundred W/(m²·K) and the order of a thousand",
            ),
            Param(
                "arrangement",
                "Direction of the two flows.",
                kind="choice",
                choices=("counterflow", "parallel_flow"),
                required=False,
                default="counterflow",
                default_reason="usual connection of a cooler",
            ),
            Param(
                "correction_factor",
                "Factor F on the mean difference for several passes or cross flow.",
                symbol="F",
                required=False,
                default=1.0,
                default_reason="pure counterflow or parallel flow",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "reserve",
                "Extra surface for fouling, as a share.",
                symbol="x_r",
                required=False,
                default=0.0,
                default_reason="no reserve asked for",
                hard_min=0.0,
                hard_max=5.0,
            ),
            HEAT_DENSITY,
            HEAT_CAPACITY,
            positive(
                "water_density",
                "Density of the cooling water.",
                "kg/m**3",
                "ρ_w",
                required=False,
                default=1000.0,
                default_reason="water without glycol",
            ),
            positive(
                "water_specific_heat",
                "Specific heat capacity of the cooling water.",
                "J/(kg*K)",
                "c_w",
                required=False,
                default=4180.0,
                default_reason="water without glycol",
            ),
        ),
        outputs=(
            Output("area", "Surface needed, with the reserve.", "m**2", "A"),
            Output("oil_outlet_temperature", "Temperature of the oil at the outlet.", "degC", "T_2"),
            Output("water_outlet_temperature", "Temperature of the water at the outlet.", "degC", "t_2"),
            Output(
                "mean_temperature_difference", "Mean temperature difference with the factor F.", "delta_degC", "ΔT_m"
            ),
            Output("needed_conductance", "Heat transfer coefficient times surface that is needed.", "kW/K", "kA"),
            Output("specific_cooling", "Heat over the difference of the two inlet temperatures.", "kW/K", "P_s"),
            Output("effectiveness", "Heat over the most that these flows could exchange.", "1", "ε"),
        ),
        formulas=(
            "C_o = ρ·c·Q_o, C_w = ρ_w·c_w·Q_w",
            "T_2 = T_1 − P/C_o, t_2 = t_1 + P/C_w",
            "counterflow: δ_1 = T_1 − t_2, δ_2 = T_2 − t_1",
            "parallel flow: δ_1 = T_1 − t_1, δ_2 = T_2 − t_2",
            "ΔT_m = F·(δ_1 − δ_2)/ln(δ_1/δ_2)",
            "A = P·(1 + x_r)/(k·ΔT_m), kA = P/ΔT_m",
            "P_s = P/(T_1 − t_1), ε = P/[min(C_o, C_w)·(T_1 − t_1)]",
        ),
        assumptions=(("No heat is lost to the surroundings, and the fluids keep their properties along the cooler."),),
        limitations=(
            (
                "The heat transfer coefficient falls a lot with thick oil and slow flow: take it from the maker "
                "for the working point."
            ),
            ("Look at the pressure drop on the oil side too, see mechanical/F-4005."),
            ("The exchanger calculations of the pressure vessel group work out the coefficient itself."),
        ),
        sources=(COOLER_BALANCE,),
        related=(
            "mechanical/F-7105",
            "mechanical/F-7202",
            "mechanical/F-4005",
        ),
        formula=_formula,
    )
)
