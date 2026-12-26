"""mechanical/N-8105 — surface of a shell and tube or finned evaporator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_EVAPORATOR, missing, scope_error

CALC_ID = "mechanical/N-8105"


def _formula(v, ctx):
    inlet, outlet, drop = v["fluid_inlet"], v["fluid_outlet"], v["fluid_drop"]
    if (outlet is None) == (drop is None):
        raise missing(CALC_ID, "the outlet of the fluid is not clear.", "Give fluid_outlet or fluid_drop, not both.")
    if outlet is None:
        outlet = inlet - drop
    if outlet >= inlet:
        raise scope_error(CALC_ID, "the fluid does not get colder.", "fluid_outlet must be below fluid_inlet.")
    boiling = v["evaporating_temperature"]
    if boiling >= outlet:
        raise scope_error(
            CALC_ID,
            "the evaporating temperature is not below the fluid that leaves.",
            "Lower evaporating_temperature or raise fluid_outlet.",
        )
    kind = v["fluid"]
    heat, density = v["specific_heat"], v["density"]
    if kind == "water":
        heat, density = 4.187, 1000.0
    elif kind == "air":
        heat, density = 1.006, density if density is not None else 1.2
    elif heat is None or density is None:
        raise missing(CALC_ID, "the brine is not described.", "Give specific_heat and density of the brine.")
    mean = (inlet - outlet) / math.log((inlet - boiling) / (outlet - boiling))
    area = 1000.0 * v["cooling_load"] / (v["overall_coefficient"] * mean)
    mass = v["cooling_load"] / (heat * (inlet - outlet))
    if kind == "water" and boiling < 0.0:
        ctx.warn("freezing", "Water with an evaporating temperature below 0 °C can freeze in the evaporator.")
    if outlet - boiling < 2.0:
        ctx.warn("small_approach", "Less than 2 K between the fluid and the refrigerant needs much surface.")
    return {
        "area": area,
        "mean_difference": mean,
        "mass_flow": mass,
        "volume_flow": 3600.0 * mass / density,
        "fluid_outlet": outlet,
        "approach": outlet - boiling,
        "inlet_difference": inlet - boiling,
        "heat_flux": 1000.0 * v["cooling_load"] / area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Evaporator: surface, flow of the fluid that is cooled and the mean temperature difference",
        version="1.0.0",
        summary=(
            "Surface of an evaporator that cools brine, water or air, from the capacity, the evaporating "
            "temperature and the overall heat transfer coefficient, with the flow of the fluid, the logarithmic "
            "mean temperature difference and the approach."
        ),
        keywords=(
            "evaporator area",
            "chiller evaporator",
            "brine cooler",
            "evaporator LMTD",
            "approach temperature evaporator",
            "dry expansion evaporator",
            "蒸发器面积",
            "蒸发器传热",
            "载冷剂流量",
            "蒸发温度",
            "冷水机组蒸发器",
            "对数平均温差",
        ),
        inputs=(
            Param(
                "cooling_load",
                "Capacity of the evaporator.",
                unit="kW",
                symbol="Q_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fluid",
                "water: water with 4.187 kJ/(kg·K) and 1000 kg/m³. brine: the specific heat and the density are given. air: dry air with 1.006 kJ/(kg·K) and the given density.",
                kind="choice",
                choices=("water", "brine", "air"),
                default="water",
                default_reason="a water chiller",
            ),
            Param(
                "fluid_inlet",
                "Temperature of the fluid that enters the evaporator.",
                unit="degC",
                symbol="t_bi",
                hard_min=-45.0,
                hard_max=60.0,
            ),
            Param(
                "fluid_outlet",
                "Temperature of the fluid that leaves.",
                unit="degC",
                symbol="t_bo",
                hard_min=-50.0,
                hard_max=55.0,
                required=False,
            ),
            Param(
                "fluid_drop",
                "Drop of the fluid temperature over the evaporator, if the outlet is not given.",
                unit="delta_degC",
                symbol="Δt_b",
                hard_min=0.5,
                hard_max=30.0,
                required=False,
            ),
            Param(
                "evaporating_temperature",
                "Evaporating temperature of the refrigerant.",
                unit="degC",
                symbol="t_e",
                hard_min=-60.0,
                hard_max=25.0,
            ),
            Param(
                "overall_coefficient",
                "Overall heat transfer coefficient on the surface to which the area belongs, with fouling.",
                unit="W/(m**2*K)",
                symbol="U_o",
                hard_min=1.0,
                hard_max=20000.0,
            ),
            Param(
                "specific_heat",
                "Specific heat of the brine or of the air.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.5,
                hard_max=5.0,
                required=False,
            ),
            Param(
                "density",
                "Density of the brine or of the air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2000.0,
                required=False,
            ),
        ),
        outputs=(
            Output("area", "Surface of the evaporator.", "m**2", "A_o"),
            Output("mean_difference", "Logarithmic mean temperature difference.", "delta_degC", "Δt_m"),
            Output("mass_flow", "Fluid that is cooled, by mass.", "kg/s", "m_b"),
            Output("volume_flow", "Fluid that is cooled, by volume.", "m**3/h", "V_b"),
            Output("fluid_outlet", "Temperature of the fluid that leaves.", "degC", "t_bo"),
            Output(
                "approach",
                "Difference between the fluid that leaves and the evaporating temperature.",
                "delta_degC",
                "Δt_2",
            ),
            Output("inlet_difference", "Difference at the inlet.", "delta_degC", "Δt_1"),
            Output("heat_flux", "Heat per square metre of the surface.", "W/m**2", "q_o"),
        ),
        formulas=(
            "Q_e = m_b·c_p·(t_bi − t_bo)",
            "Δt_m = (t_bi − t_bo)/ln[(t_bi − t_e)/(t_bo − t_e)]",
            "A_o = Q_e/(U_o·Δt_m)",
            "V_b = 3600·m_b/ρ",
            "q_o = Q_e/A_o",
            "Δt_1 = t_bi − t_e, Δt_2 = t_bo − t_e",
        ),
        assumptions=(
            (
                "The refrigerant evaporates at one temperature over the whole surface, so the superheat at the end is "
                "a small part of it."
            ),
            (
                "The fluid that is cooled gives up only sensible heat. A coil that also takes water out of air needs "
                "the enthalpy method of mechanical/N-5101."
            ),
            "Counterflow or the shell side of a shell and tube evaporator, for which the logarithmic mean holds.",
        ),
        limitations=(
            (
                "The overall coefficient rises with the heat flux in flow boiling and falls with oil in the "
                "refrigerant and with fouling. Take it from the maker or from a correlation of the source at about "
                "the flux that comes out here, and check the result again."
            ),
            (
                "Water must not freeze: with an evaporating temperature below 0 °C and water as the fluid the "
                "calculation warns."
            ),
            (
                "The approach decides the evaporating temperature and with it the power of the compressor. Below "
                "about 2 K the surface rises steeply."
            ),
            "The superheat of a dry expansion evaporator takes part of the surface and is not counted here.",
            "For the balance with compressor and condenser use mechanical/N-8009.",
        ),
        sources=(NPTEL_EVAPORATOR,),
        related=(
            "mechanical/N-8009",
            "mechanical/N-8103",
            "mechanical/N-5101",
        ),
        formula=_formula,
    )
)
