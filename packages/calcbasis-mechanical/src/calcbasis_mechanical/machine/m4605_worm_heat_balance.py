"""mechanical/M-4605 — oil temperature of a worm gearbox."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-4605"

BALANCE = Source(
    title="Heat balance of a gearbox",
    license_status="own_derivation",
    note="In steady running the lost power leaves through the housing, P_v = k·A·(θ − θ_0) + P_c. While the gearbox warms up the "
    "difference to the final temperature falls with exp(−t/τ), τ = C/(k·A).",
)


def _formula(v, ctx):
    k, area, air = v["heat_transfer_coefficient"], v["housing_area"], v["ambient_temperature"]
    given = exactly_one(CALC_ID, v, "input_power", "output_power")
    eta = v["efficiency"] / 100.0
    entering = v["input_power"] if given == "input_power" else v["output_power"] / eta
    loss = entering * (1.0 - eta)
    left = max(0.0, loss - v["cooling_power"])
    final = air + 1000.0 * left / (k * area)
    result = {"oil_temperature": final, "power_loss": loss, "input_power_result": entering}
    limit = v["maximum_temperature"]
    if limit is not None:
        if limit <= air:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the limit of {limit:g} °C is not above the ambient temperature of {air:g} °C.",
                hint="A gearbox gives off heat only to colder air. Raise the limit, or cool with a colder medium.",
            )
        housing = k * area * (limit - air) / 1000.0
        result["housing_heat"] = housing
        result["required_area"] = 1000.0 * max(0.0, loss - v["cooling_power"]) / (k * (limit - air))
        result["required_cooling"] = max(0.0, loss - housing)
        if eta < 1.0:
            result["thermal_power"] = (housing + v["cooling_power"]) / (1.0 - eta)
        if final > limit + 1e-9:
            ctx.warn(
                "too_hot",
                f"The oil settles at {final:.0f} °C, above the limit of {limit:g} °C. Add fins, a fan or a cooler, or raise the "
                "efficiency.",
            )
    capacity, hours = v["heat_capacity"], v["running_time"]
    if capacity is not None:
        tau = 1000.0 * capacity / (k * area) / 3600.0
        result["time_constant"] = tau
        if hours is not None:
            result["temperature_after_time"] = final - (final - air) * math.exp(-hours / tau)
    elif hours is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the temperature after a time needs the heat capacity.",
            hint="Give heat_capacity: mass times specific heat of housing, gears and oil. Or leave running_time out.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Worm gearbox oil temperature (heat balance)",
        version="1.0.0",
        summary=(
            "Steady oil temperature of a worm or other gearbox from its losses and its housing surface, with the surface, the cooling "
            "or the power that keeps a limit, and the time to get warm."
        ),
        keywords=(
            "worm gearbox heat balance",
            "gearbox oil temperature",
            "thermal power of a gearbox",
            "gearbox cooling",
            "housing surface",
            "thermal rating",
            "蜗杆传动热平衡",
            "减速器油温",
            "散热面积",
            "箱体散热",
            "热功率",
        ),
        inputs=(
            positive(
                "input_power", "Power at the input shaft. Give this or the output power.", "kW", "P_1", required=False
            ),
            positive("output_power", "Power at the output shaft.", "kW", "P_2", required=False),
            Param(
                "efficiency",
                "Efficiency of the whole gearbox, with bearings, seals and oil; mechanical/M-4602 gives that of the mesh.",
                unit="percent",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            positive("housing_area", "Surface of the housing that gives off heat.", "m**2", "A"),
            positive(
                "heat_transfer_coefficient",
                "Heat transfer from the oil through the housing to the air. It depends on air movement and housing; take it from the "
                "maker or from a test run.",
                "W/(m**2*K)",
                "k",
            ),
            Param(
                "ambient_temperature",
                "Temperature of the air.",
                unit="degC",
                symbol="θ_0",
                default=20.0,
                default_reason="room temperature",
            ),
            Param(
                "maximum_temperature", "Highest oil temperature wanted.", unit="degC", symbol="θ_max", required=False
            ),
            Param(
                "cooling_power",
                "Heat that a cooler or cooling coil takes away.",
                unit="kW",
                symbol="P_c",
                default=0.0,
                default_reason="no cooler",
                hard_min=0.0,
            ),
            positive(
                "heat_capacity",
                "Heat capacity of housing, gears and oil, mass times specific heat, for the time.",
                "kJ/K",
                "C",
                required=False,
            ),
            positive("running_time", "Time after a cold start.", "h", "t", required=False),
        ),
        outputs=(
            Output("oil_temperature", "Oil temperature after a long time.", "degC", "θ"),
            Output("power_loss", "Power lost in the gearbox.", "kW", "P_v"),
            Output("input_power_result", "Power at the input shaft.", "kW", "P_1"),
            Output("required_area", "Housing surface that keeps the limit.", "m**2", "A_req"),
            Output("required_cooling", "Cooling power that keeps the limit.", "kW", "P_k"),
            Output("thermal_power", "Input power at which the oil just reaches the limit.", "kW", "P_th"),
            Output("housing_heat", "Heat the housing gives off at the limit.", "kW", "P_A"),
            Output("time_constant", "Time to reach 63 % of the rise.", "h", "τ"),
            Output("temperature_after_time", "Oil temperature after the running time.", "degC", "θ_t"),
        ),
        formulas=(
            "P_v = P_1·(1 − η), P_1 = P_2/η",
            "θ = θ_0 + (P_v − P_c)/(k·A)",
            "A_req = (P_v − P_c)/(k·(θ_max − θ_0)), P_k = P_v − k·A·(θ_max − θ_0)",
            "P_th = (k·A·(θ_max − θ_0) + P_c)/(1 − η)",
            "θ_t = θ − (θ − θ_0)·exp(−t/τ), τ = C/(k·A)",
        ),
        assumptions=(
            "The oil has the same temperature everywhere and the efficiency does not change with it.",
            "A cooler never cools below the air temperature: it only takes the heat there is.",
        ),
        limitations=(
            "Radiation from the sun, heat from the motor and conduction into the base plate are not separate terms.",
            "The temperature in the mesh is higher than that of the oil.",
        ),
        sources=(BALANCE,),
        related=("mechanical/M-4602", "mechanical/M-4601", "mechanical/F-7105"),
        formula=_formula,
    )
)
