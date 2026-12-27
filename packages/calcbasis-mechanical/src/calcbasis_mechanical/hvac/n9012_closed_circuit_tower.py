"""mechanical/N-9012 — closed circuit cooling tower."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    PRESSURE,
    air_pressure,
    bisect,
    own,
    saturated_enthalpy,
    saturation_from_enthalpy,
    scope_error,
)

CALC_ID = "mechanical/N-9012"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    inlet, wet = v["fluid_inlet"], v["wet_bulb"]
    capacity = v["fluid_flow"] * v["fluid_heat"]
    air_flow = v["air_flow"]
    coil, film = v["coil_conductance"], v["film_conductance"]
    steps = int(v["steps"])
    if inlet <= wet:
        raise scope_error(
            CALC_ID,
            "the fluid that enters is not above the wet bulb temperature of the air.",
            "An evaporative cooler brings a fluid down towards the wet bulb temperature, never below it.",
        )
    inlet_enthalpy = saturated_enthalpy(wet, pressure)
    fluid = [inlet] * (steps + 1)
    air = [inlet_enthalpy] * (steps + 1)
    films = [wet] * steps

    def balance(temperature: float, enthalpy_value: float) -> float:
        # written so that the function rises with the temperature, which is what the bisection asks for
        return bisect(
            lambda t: film * (saturated_enthalpy(t, pressure) - enthalpy_value) - coil * (temperature - t),
            wet - 20.0,
            temperature,
        )

    # each step works with the mean of its two ends, so the error falls with the square of the step
    cooling = coil / steps / capacity
    warming = film / steps / air_flow
    for _sweep in range(400):
        largest = 0.0
        for step in range(steps):
            index = steps - step - 1
            surface = balance(0.5 * (fluid[step] + fluid[step + 1]), 0.5 * (air[index] + air[index + 1]))
            films[step] = surface
            below = ((1.0 - 0.5 * cooling) * fluid[step] + cooling * surface) / (1.0 + 0.5 * cooling)
            largest = max(largest, abs(below - fluid[step + 1]))
            fluid[step + 1] = below
        for index in range(steps):
            driving = saturated_enthalpy(films[steps - index - 1], pressure)
            above = ((1.0 - 0.5 * warming) * air[index] + warming * driving) / (1.0 + 0.5 * warming)
            largest = max(largest, abs(above - air[index + 1]))
            air[index + 1] = above
        if largest < 1e-9:
            break
    outlet = fluid[steps]
    duty = capacity * (inlet - outlet)
    if outlet < wet:
        ctx.warn(
            "below_the_wet_bulb",
            "The model brings the fluid under the wet bulb temperature, which no evaporative cooler does. "
            "Check the two conductances, which are too large for this flow of air.",
        )
    return {
        "fluid_outlet": outlet,
        "cooling_range": inlet - outlet,
        "approach": outlet - wet,
        "heat_duty": duty,
        "outlet_enthalpy": air[steps],
        "outlet_wet_bulb": saturation_from_enthalpy(air[steps], pressure),
        "film_top": balance(fluid[0], air[steps]),
        "film_bottom": balance(fluid[steps], air[0]),
        "evaporation": duty / 2450.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Closed circuit cooling tower: the fluid in the coil, the film on it and the air around it",
        version="1.0.1",
        summary=(
            "Fluid a closed circuit cooling tower gives back, where the fluid runs inside a coil that is sprayed "
            "with water and the air takes the heat away by evaporating part of that spray. The two steps are "
            "worked out one after the other down the tower: the coil passes heat into the film of water on it, "
            "and the film passes it into the air through the enthalpy difference of Merkel, with the temperature "
            "of the film settling where the two are equal."
        ),
        keywords=(
            "closed circuit cooling tower",
            "evaporative fluid cooler",
            "spray water film temperature",
            "coil of an evaporative cooler",
            "closed tower outlet temperature",
            "闭式冷却塔",
            "蒸发式冷却器",
            "喷淋水膜温度",
            "盘管蒸发冷却",
            "闭式塔出水温度",
        ),
        inputs=(
            Param(
                "fluid_inlet",
                "Temperature of the fluid that enters the coil.",
                unit="degC",
                symbol="t_1",
                hard_min=0.0,
                hard_max=95.0,
            ),
            Param(
                "wet_bulb",
                "Wet bulb temperature of the air that enters the tower.",
                unit="degC",
                symbol="t_wb",
                hard_min=-10.0,
                hard_max=45.0,
            ),
            Param(
                "fluid_flow",
                "Mass flow of the fluid through the coil.",
                unit="kg/s",
                symbol="m_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5000.0,
            ),
            Param(
                "fluid_heat",
                "Specific heat of that fluid.",
                unit="kJ/(kg*K)",
                symbol="c_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
                default=4.187,
                default_reason="water",
            ),
            Param(
                "air_flow",
                "Mass flow of dry air through the tower.",
                unit="kg/s",
                symbol="m_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5000.0,
            ),
            Param(
                "coil_conductance",
                "Heat the coil passes for each degree between the fluid and the film on it, UA of the coil.",
                unit="kW/K",
                symbol="UA",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e5,
            ),
            Param(
                "film_conductance",
                "Mass the film passes to the air for each kJ/kg of enthalpy difference, KaV of the Merkel model.",
                unit="kg/s",
                symbol="K_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e5,
            ),
            Param(
                "steps",
                "Steps the tower is cut into along its height.",
                unit="1",
                symbol="n",
                hard_min=4.0,
                hard_max=200.0,
                default=40.0,
                default_reason="enough for a result good to a hundredth of a degree",
                whole=True,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("fluid_outlet", "Temperature of the fluid that leaves the coil.", "degC", "t_2"),
            Output("cooling_range", "Temperature the fluid drops by.", "K", "ΔT"),
            Output("approach", "Outlet fluid above the wet bulb temperature.", "K", "δT"),
            Output("heat_duty", "Heat the tower takes away.", "kW", "Q"),
            Output("outlet_enthalpy", "Enthalpy of the air that leaves.", "kJ/kg", "h_2"),
            Output("outlet_wet_bulb", "Wet bulb temperature of that air, taken as saturated.", "degC", "t_a2"),
            Output("film_top", "Temperature of the water film at the end where the fluid enters.", "degC", "t_s1"),
            Output("film_bottom", "Temperature of the film at the end where the fluid leaves.", "degC", "t_s2"),
            Output("evaporation", "Water that evaporates, taken at 2 450 kJ for each kg.", "kg/s", "m_e"),
        ),
        formulas=(
            "coil: dQ = UA·(t_f − t_s)/n, with t_f and h_a the means of the two ends of the step",
            "film to air: dQ = K_a·(h_s(t_s) − h_a)/n",
            "the film settles where the two are equal, which fixes t_s in each step",
            "fluid: dt_f = dQ/(m_f·c_f), air: dh_a = dQ/m_a",
            "Q = m_f·c_f·(t_1 − t_2), m_e ≈ Q/2450",
        ),
        assumptions=(
            "The fluid flows down the tower against the air, which is how these coils are built.",
            (
                "The film on the coil is thin, so it holds no heat of its own and what the coil gives it goes "
                "straight into the air."
            ),
            "The air side follows Merkel, with the enthalpy of saturated air at the film temperature driving it.",
            (
                "The spray water goes round and round and ends up at the temperature the balance gives, so it carries "
                "no heat away itself."
            ),
        ),
        limitations=(
            (
                "This is a two resistance model of our own, not the method of a standard. The maker of the tower "
                "gives the figures its machine really reaches."
            ),
            (
                "The two conductances have to come from a test of that coil and that spray. They move with the flow "
                "of the fluid, of the spray and of the air."
            ),
            (
                "The water that evaporates is left out of the air side balance, as Merkel does, and the figure "
                "reported for it is a rough one from a latent heat of 2 450 kJ/kg."
            ),
            (
                "A coil that is not fully wetted passes far less heat than this gives, and dry patches are what "
                "spoils these towers in practice."
            ),
            (
                "Where the fluid is close to freezing, or where the spray is turned off and the coil runs dry, this "
                "does not hold."
            ),
        ),
        sources=(
            own(
                "Two resistance model of a closed circuit cooling tower",
                "The coil passing heat into the water film and the film passing it into the air by the Merkel enthalpy difference, step by step down the tower.",
            ),
        ),
        related=(
            "mechanical/N-9010",
            "mechanical/N-9005",
            "mechanical/N-9002",
            "mechanical/N-8505",
        ),
        formula=_formula,
    )
)
