"""mechanical/N-7208 — a heat meter and the flow it is chosen for."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-7208"


def _formula(v, ctx):
    supply, back = v["supply_temperature"], v["return_temperature"]
    difference = supply - back
    if difference == 0.0:
        raise CalcError(
            "out_of_scope",
            "The two temperatures are the same, so the meter reads no heat.",
            hint="Give a return temperature that differs from the supply temperature.",
        )
    difference = abs(difference)
    capacity = v["density"] * v["specific_heat"]
    flow = 3600.0 * v["load"] / (capacity * difference)
    permanent = v["permanent_flow"]
    smallest = permanent / v["dynamic_range"]
    ratio = flow / permanent
    if ratio > 1.0:
        ctx.warn(
            "meter_small",
            "The design flow is over the permanent flow of the meter, so it runs past the flow it is named for.",
        )
    elif ratio < 0.2:
        ctx.warn(
            "meter_large",
            "The design flow is under a fifth of the permanent flow, so the meter spends the year in the poor part of its range.",
        )
    if difference < 5.0:
        ctx.warn(
            "small_difference",
            "The difference of the temperatures is under 5 K, where the error of the pair of sensors weighs heavily.",
        )
    out = {
        "design_flow": flow,
        "flow_ratio": ratio,
        "pressure_drop": v["meter_pressure_drop"] * ratio**2,
        "minimum_flow": smallest,
        "minimum_load": capacity * smallest * difference / 3600.0,
        "load_turndown": flow / smallest,
        "temperature_difference": difference,
        "mass_flow": flow * v["density"],
    }
    if v["hours"] is not None:
        out["metered_heat"] = v["load"] * v["hours"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat meter: the heat it reads, the flow it is chosen for and what it can still measure",
        version="1.0.0",
        summary=(
            "Heat meter on a heating or cooling circuit: the heat that the flow and the two temperatures make, "
            "the flow at the design load against the permanent flow of the meter, the pressure the meter takes at "
            "that flow, and the smallest flow and load it can still read."
        ),
        keywords=(
            "heat meter",
            "energy meter sizing",
            "permanent flow of a meter",
            "minimum flow of a heat meter",
            "metered heat",
            "热量表",
            "计量热量",
            "公称流量",
            "最小流量",
            "热计量",
        ),
        inputs=(
            Param(
                "load",
                "Heat the circuit carries at the design condition.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "supply_temperature", "Temperature going out.", unit="degC", symbol="t_g", hard_min=0.0, hard_max=150.0
            ),
            Param(
                "return_temperature",
                "Temperature coming back.",
                unit="degC",
                symbol="t_h",
                hard_min=0.0,
                hard_max=145.0,
            ),
            Param(
                "permanent_flow",
                "Permanent flow of the meter, the flow it is named for.",
                unit="m**3/h",
                symbol="q_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5000.0,
            ),
            Param(
                "meter_pressure_drop",
                "Pressure the meter takes at its permanent flow, from the product.",
                unit="kPa",
                symbol="ΔP_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
                default=25.0,
                default_reason="the most that EN 1434 allows at the permanent flow",
            ),
            Param(
                "dynamic_range",
                "Permanent flow over the smallest flow the meter still reads, from the product.",
                unit="1",
                symbol="r_d",
                hard_min=10.0,
                hard_max=1000.0,
                default=100.0,
                default_reason="a usual meter of class 2",
            ),
            Param(
                "density",
                "Density of the water at the mean temperature.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=800.0,
                hard_max=1100.0,
                default=1000.0,
                default_reason="water near room temperature",
            ),
            Param(
                "specific_heat",
                "Specific heat of the water at the mean temperature.",
                unit="kJ/(kg*K)",
                symbol="c",
                hard_min=3.5,
                hard_max=4.5,
                default=4.1868,
                default_reason="water near room temperature",
            ),
            Param(
                "hours",
                "Hours the circuit runs at this load, to report the heat it meters.",
                unit="h",
                symbol="τ",
                hard_min=0.0,
                hard_max=8760.0,
                required=False,
            ),
        ),
        outputs=(
            Output("design_flow", "Flow at the design load.", "m**3/h", "q"),
            Output("flow_ratio", "Design flow over the permanent flow of the meter.", "1", "x_q"),
            Output("pressure_drop", "Pressure the meter takes at the design flow.", "kPa", "ΔP"),
            Output("minimum_flow", "Smallest flow the meter still reads.", "m**3/h", "q_i"),
            Output("minimum_load", "Load at which the flow reaches that smallest flow.", "kW", "Q_i"),
            Output("load_turndown", "Design load over that smallest load.", "1", "r_q"),
            Output("temperature_difference", "Difference between the two temperatures.", "K", "Δt"),
            Output("metered_heat", "Heat the meter counts over the hours.", "kW*h", "E"),
            Output("mass_flow", "Mass that goes through.", "kg/h", "M"),
        ),
        formulas=(
            "q = 3600·Q/(ρ·c·Δt)",
            "ΔP = ΔP_p·(q/q_p)²",
            "q_i = q_p/r_d",
            "Q_i = ρ·c·q_i·Δt/3600",
            "E = Q·τ",
        ),
        assumptions=(
            (
                "The heat is the flow times the density, the specific heat and the difference of the two "
                "temperatures, all taken at the mean temperature of the water."
            ),
            "The pressure the meter takes grows with the square of the flow.",
            "The difference of the temperatures stays the same as the load falls, so the flow follows the load.",
        ),
        limitations=(
            (
                "A real meter works out the heat from the enthalpy of the water at the two temperatures, taken at the "
                "place the flow is measured. Over a difference of a few tens of kelvin that comes to the same thing "
                "within a fraction of a percent; over a wide range of temperature or pressure it does not."
            ),
            (
                "The error of the meter grows as the flow falls towards its smallest. Choosing a meter whose "
                "permanent flow is far over the design flow leaves most of the year in the poor part of its range."
            ),
            (
                "Where the difference of the temperatures falls at part load, as it does in many systems, the flow "
                "falls less than the load and the meter stays in a better part of its range than this says."
            ),
            (
                "The pressure at the permanent flow comes from the product. The 25 kPa used when none is given is the "
                "most that EN 1434 allows, not what a given meter takes."
            ),
        ),
        sources=(
            own(
                "Heat of a stream of water and the square law of a meter",
                "The heat is the flow times the heat capacity and the difference of the temperatures, and the pressure a meter takes grows with the square of the flow. No empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/N-7201",
            "mechanical/N-7202",
            "mechanical/N-7108",
            "mechanical/N-7207",
        ),
        formula=_formula,
    )
)
