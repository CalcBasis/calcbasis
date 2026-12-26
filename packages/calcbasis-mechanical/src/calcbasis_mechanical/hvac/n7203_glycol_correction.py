"""mechanical/N-7203 — a glycol system against the same one on water."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-7203"


def _formula(v, ctx):
    density, heat = v["density"], v["specific_heat"]
    flow = 3600.0 * v["load"] / (density * heat * v["temperature_difference"])
    water_capacity = v["water_density"] * v["water_specific_heat"]
    water_flow = 3600.0 * v["load"] / (water_capacity * v["temperature_difference"])
    flow_factor = water_capacity / (density * heat)
    viscosity_ratio = v["viscosity"] / v["water_viscosity"]
    pressure_factor = (density / v["water_density"]) * viscosity_ratio**0.25 * flow_factor**1.75
    out = {
        "flow": flow,
        "mass_flow": flow * density,
        "water_flow": water_flow,
        "flow_factor": flow_factor,
        "pressure_factor": pressure_factor,
        "power_factor": pressure_factor * flow_factor,
    }
    if v["water_pressure_drop"] is not None:
        drop = pressure_factor * v["water_pressure_drop"]
        out["pressure_drop"] = drop
        out["pump_power"] = flow / 3600.0 * drop / v["pump_efficiency"]
    if v["conductivity"] is not None:
        out["transfer_factor"] = (
            (density / v["water_density"]) ** 0.8
            * (heat / v["water_specific_heat"]) ** 0.4
            * (v["conductivity"] / v["water_conductivity"]) ** 0.6
            * viscosity_ratio**-0.4
            * flow_factor**0.8
        )
    if viscosity_ratio > 10.0:
        ctx.warn(
            "thick_solution",
            "The solution is more than ten times as thick as water, where the turbulent forms may no longer hold.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Glycol in a water system: the flow, the pressure drop, the pump and the coil against the same system "
            "on water"
        ),
        version="1.0.0",
        summary=(
            "What changes when a water system is filled with a glycol solution: the flow that carries the same "
            "heat at the same temperature difference, the friction of the pipes with the density and the "
            "viscosity of the solution, the power the pump then needs, and the heat transfer that falls off with "
            "it."
        ),
        keywords=(
            "glycol correction",
            "antifreeze solution flow",
            "pressure drop of glycol",
            "pump power with glycol",
            "heat transfer of a glycol solution",
            "乙二醇溶液",
            "防冻液修正",
            "流量修正",
            "阻力修正",
            "换热修正",
        ),
        inputs=(
            Param("load", "Heat the system carries.", unit="kW", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "temperature_difference",
                "Difference between the supply and the return.",
                unit="K",
                symbol="Δt",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "density",
                "Density of the solution at the mean temperature.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=800.0,
                hard_max=1200.0,
            ),
            Param(
                "specific_heat",
                "Specific heat of the solution at the mean temperature.",
                unit="kJ/(kg*K)",
                symbol="c",
                hard_min=2.0,
                hard_max=4.5,
            ),
            Param(
                "viscosity",
                "Dynamic viscosity of the solution at the mean temperature.",
                unit="mPa*s",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "conductivity",
                "Thermal conductivity of the solution, to report how the heat transfer changes.",
                unit="W/(m*K)",
                symbol="λ",
                hard_min=0.1,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "water_density",
                "Density of the water the system was worked out with.",
                unit="kg/m**3",
                symbol="ρ_w",
                hard_min=900.0,
                hard_max=1100.0,
                default=1000.0,
                default_reason="water near room temperature",
            ),
            Param(
                "water_specific_heat",
                "Specific heat of that water.",
                unit="kJ/(kg*K)",
                symbol="c_w",
                hard_min=3.5,
                hard_max=4.5,
                default=4.1868,
                default_reason="water near room temperature",
            ),
            Param(
                "water_viscosity",
                "Dynamic viscosity of that water.",
                unit="mPa*s",
                symbol="μ_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
                default=1.0,
                default_reason="water near 20 °C",
            ),
            Param(
                "water_conductivity",
                "Thermal conductivity of that water.",
                unit="W/(m*K)",
                symbol="λ_w",
                hard_min=0.1,
                hard_max=1.0,
                default=0.6,
                default_reason="water near 20 °C",
            ),
            Param(
                "water_pressure_drop",
                "Pressure the system loses with water at its design flow, to report what it loses with the solution.",
                unit="kPa",
                symbol="ΔP_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2000.0,
                required=False,
            ),
            Param(
                "pump_efficiency",
                "Efficiency of the pump at its working point, to report its power.",
                symbol="η_p",
                hard_min=0.1,
                hard_max=1.0,
                default=0.7,
                default_reason="a usual end suction pump",
            ),
        ),
        outputs=(
            Output("flow", "Flow of the solution.", "m**3/h", "G"),
            Output("mass_flow", "Mass the pump moves.", "kg/h", "M"),
            Output("water_flow", "Flow the same duty needs with water.", "m**3/h", "G_w"),
            Output("flow_factor", "Flow of the solution over the flow of water.", "1", "k_G"),
            Output(
                "pressure_factor",
                "Pressure the system loses with the solution over what it loses with water.",
                "1",
                "k_P",
            ),
            Output("pressure_drop", "Pressure the system loses with the solution.", "kPa", "ΔP"),
            Output("power_factor", "Pump power with the solution over the power with water.", "1", "k_W"),
            Output("pump_power", "Power the pump takes with the solution.", "kW", "P"),
            Output(
                "transfer_factor",
                "Heat transfer inside the tubes with the solution over the one with water.",
                "1",
                "k_h",
            ),
        ),
        formulas=(
            "G = 3600·Q/(ρ·c·Δt)",
            "k_G = (ρ_w·c_w)/(ρ·c)",
            "k_P = (ρ/ρ_w)·(μ/μ_w)^0.25·k_G^1.75",
            "k_W = k_P·k_G",
            "k_h = (ρ/ρ_w)^0.8·(c/c_w)^0.4·(λ/λ_w)^0.6·(μ_w/μ)^0.4·k_G^0.8",
        ),
        assumptions=(
            (
                "The flow is turbulent in the pipes, so the friction follows the form of Blasius, where the pressure "
                "drop goes with the flow raised to 1.75 and the viscosity raised to 0.25."
            ),
            ("The heat transfer inside the tubes follows the form of Dittus and Boelter, with heating of the fluid."),
            ("The properties are taken at the mean temperature of the solution and do not change along the circuit."),
            "The same pipes and the same terminals are used, only the fluid changes.",
        ),
        limitations=(
            (
                "A glycol solution gets thick as it cools. Near 0 °C and below, the flow in small pipes can leave the "
                "turbulent range, and then neither the friction nor the heat transfer follows these forms."
            ),
            (
                "The factor for the heat transfer is for the film inside the tubes alone. What a whole coil gives off "
                "changes far less, because the air side carries much of the resistance."
            ),
            (
                "The properties have to come from the maker of the glycol for the mixture and the temperature of the "
                "job. The usual tables of ethylene and propylene glycol differ from each other."
            ),
            (
                "Glycol attacks some seals and zinc coatings, and it has to be kept inhibited. None of that is in the "
                "numbers."
            ),
        ),
        sources=(
            own(
                "Properties of a fluid in the usual turbulent forms",
                "The flow follows from the heat and the heat capacity of the stream; the friction follows the form of Blasius and the heat transfer the form of Dittus and Boelter, both of which are published correlations used here only as ratios.",
            ),
        ),
        related=(
            "mechanical/N-7201",
            "mechanical/N-7202",
            "mechanical/P-201",
            "mechanical/N-8302",
        ),
        formula=_formula,
    )
)
