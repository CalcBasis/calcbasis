"""mechanical/P-802 — heat loss and surface temperature of an insulated pipe (one or two layers)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p801_bare_pipe_heat_loss import (
    AIR_PRESSURE,
    AIR_PROPERTIES,
    AMBIENT_TEMPERATURE,
    CHURCHILL_BERNSTEIN,
    CHURCHILL_CHU,
    EMISSIVITY,
    MIXED,
    RADIATION,
    WIND_SPEED,
    check_rayleigh,
    surface_coefficients,
)

CALC_ID = "mechanical/P-802"

CYLINDER_CONDUCTION = Source(
    title="Steady radial conduction through cylindrical layers, R = ln(D_o/D_i)/(2·π·k) per unit length",
    license_status="public_domain",
    note="Fourier's law for a hollow cylinder. This is the same thermal model as in ISO 12241 and ASTM C680 for "
    "pipe insulation; those standards were not read and their surface coefficient equations are not the ones "
    "used here.",
)

PIPE_DIAMETER = Param(
    "outside_diameter",
    "Outside diameter of the pipe, which is the inside diameter of the insulation.",
    unit="mm",
    symbol="D",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_max=5000.0,
    range_reason="the cylinder correlations are for pipe-sized cylinders; check the unit.",
)
PIPE_TEMPERATURE = Param(
    "pipe_temperature",
    "Temperature of the pipe outer surface under the insulation. The pipe wall and the fluid film are taken to "
    "have no resistance, so this is the fluid temperature for liquids and condensing steam.",
    unit="degC",
    symbol="T_p",
    hard_min=-200.0,
    hard_max=700.0,
    range_reason="outside the range intended for the surface model.",
)
CONDUCTIVITY = Param(
    "insulation_conductivity",
    "Thermal conductivity of the insulation at its mean temperature (the average of pipe and surface "
    "temperature). It rises with temperature: mineral wool is about 0.04 W/(m·K) near ambient and about 0.07 "
    "at a mean of 200 °C. Use the maker's curve. No default.",
    unit="W/(m*K)",
    symbol="k",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_max=1.0,
    range_reason="insulation materials lie below about 0.2 W/(m·K); check the unit.",
)


def insulated_pipe(
    pipe_d: float,
    layers: list[tuple[float, float]],
    pipe_c: float,
    ambient_c: float,
    emissivity: float,
    wind: float,
    pressure_kpa: float,
    calc_id: str,
) -> dict:
    """Solve the surface temperature of an insulated pipe. Lengths in m; layers are (thickness, conductivity)."""
    resistances = []
    inner = pipe_d
    for thickness, conductivity in layers:
        outer = inner + 2.0 * thickness
        resistances.append(math.log(outer / inner) / (2.0 * math.pi * conductivity))
        inner = outer
    outer_d = inner
    resistance = sum(resistances)

    def surface(ts: float) -> dict:
        s = surface_coefficients(outer_d, ts, ambient_c, emissivity, wind, pressure_kpa)
        check_rayleigh(s["rayleigh"], calc_id)
        return s

    def balance(ts: float) -> float:
        return (pipe_c - ts) / resistance - surface(ts)["h"] * math.pi * outer_d * (ts - ambient_c)

    if resistance == 0.0:
        ts = pipe_c
    elif pipe_c == ambient_c:
        ts = ambient_c
    else:
        lo, hi = min(pipe_c, ambient_c), max(pipe_c, ambient_c)
        rising = balance(lo) < 0.0
        for _ in range(100):
            ts = 0.5 * (lo + hi)
            if (balance(ts) < 0.0) == rising:
                lo = ts
            else:
                hi = ts
        ts = 0.5 * (lo + hi)
    s = surface(ts)
    per_length = s["h"] * math.pi * outer_d * (ts - ambient_c)
    return {
        "surface_temperature": ts,
        "per_length": per_length,
        "outer_diameter": outer_d,
        "resistance": resistance,
        "resistances": resistances,
        "surface": s,
    }


def _formula(v, ctx):
    layers = [(v["insulation_thickness"] / 1e3, v["insulation_conductivity"])]
    t2, k2 = v["outer_layer_thickness"], v["outer_layer_conductivity"]
    if (t2 is None) != (k2 is None):
        raise CalcError(
            "missing_input",
            "A second layer needs both outer_layer_thickness and outer_layer_conductivity.",
            hint="Give both, or neither for a single layer.",
        )
    if t2 is not None:
        layers.append((t2 / 1e3, k2))
    r = insulated_pipe(
        v["outside_diameter"] / 1e3,
        layers,
        v["pipe_temperature"],
        v["ambient_temperature"],
        v["emissivity"],
        v["wind_speed"],
        v["air_pressure"],
        CALC_ID,
    )
    ts, q = r["surface_temperature"], r["per_length"]
    out = {
        "heat_loss_per_length": q,
        "surface_temperature": ts,
        "outer_diameter": r["outer_diameter"] * 1e3,
        "insulation_resistance": r["resistance"],
        "surface_coefficient": r["surface"]["h"],
        "heat_flux": q / (math.pi * r["outer_diameter"]),
        "mean_insulation_temperature": 0.5 * (v["pipe_temperature"] + ts),
    }
    if t2 is not None:
        out["interface_temperature"] = v["pipe_temperature"] - q * r["resistances"][0]
    if v["length"] is not None:
        out["heat_loss"] = q * v["length"] / 1e3
    if ts > 60.0:
        ctx.warn(
            "hot_surface",
            f"The outer surface is at {ts:.0f} °C. Surfaces above about 60 °C within reach are a burn hazard; "
            "P-803 gives the thickness for a surface temperature limit.",
        )
    if v["pipe_temperature"] < v["ambient_temperature"]:
        ctx.warn(
            "cold_line_condensation_not_checked",
            "The line is colder than the air. This calculation gives the heat gain and the surface temperature "
            "but does not compare the surface temperature with the dew point.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat loss and surface temperature of an insulated pipe",
        version="1.0.0",
        summary=(
            "Heat lost per metre by an insulated horizontal pipe and the temperature of its outer surface, for "
            "one or two layers of insulation. Conduction through the layers is balanced against natural "
            "convection, wind and radiation at the surface. Cold lines give a negative loss, that is a heat gain."
        ),
        keywords=(
            "insulated pipe heat loss",
            "pipe insulation",
            "insulation surface temperature",
            "cladding temperature",
            "lagging",
            "cold insulation heat gain",
            "保温管散热",
            "保温热损失",
            "保温外表面温度",
            "保冷",
        ),
        inputs=(
            PIPE_DIAMETER,
            PIPE_TEMPERATURE,
            Param(
                "insulation_thickness",
                "Thickness of the insulation layer next to the pipe.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            CONDUCTIVITY,
            AMBIENT_TEMPERATURE,
            EMISSIVITY,
            WIND_SPEED,
            AIR_PRESSURE,
            Param(
                "outer_layer_thickness",
                "Thickness of a second, outer insulation layer. Optional; give its conductivity too.",
                unit="mm",
                symbol="s_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outer_layer_conductivity",
                "Thermal conductivity of the outer layer at its mean temperature.",
                unit="W/(m*K)",
                symbol="k_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of pipe, to get the total loss. Optional.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("heat_loss_per_length", "Heat loss per metre of pipe; negative for a heat gain.", "W/m", "q_l"),
            Output("surface_temperature", "Temperature of the outer surface.", "degC", "T_s"),
            Output("heat_loss", "Total heat loss over the given length.", "kW", "Q"),
            Output("outer_diameter", "Diameter over the insulation.", "mm", "D_o"),
            Output("interface_temperature", "Temperature between the two layers.", "degC", "T_i"),
            Output("heat_flux", "Heat loss per unit of outer surface area.", "W/m**2", "q"),
            Output(
                "insulation_resistance",
                "Thermal resistance of the insulation per metre.",
                "m*K/W",
                "R",
                intermediate=True,
            ),
            Output(
                "surface_coefficient",
                "Combined convection and radiation coefficient at the surface.",
                "W/(m**2*K)",
                "h",
                intermediate=True,
            ),
            Output(
                "mean_insulation_temperature",
                "Average of pipe and surface temperature, at which the conductivity should be taken.",
                "degC",
                "T_m",
                intermediate=True,
            ),
        ),
        formulas=(
            "D_o = D + 2·(s + s_2)",
            "R = ln((D + 2·s)/D)/(2·π·k) + ln(D_o/(D + 2·s))/(2·π·k_2)",
            "q_l = (T_p − T_s)/R = π·D_o·h·(T_s − T_a)",
            "h = h_c + h_r, from the surface model of P-801 at T_s, solved by iteration",
            "T_i = T_p − q_l·ln((D + 2·s)/D)/(2·π·k)",
        ),
        assumptions=(
            "Steady state, single horizontal pipe in open air, uniform insulation in good condition.",
            "No resistance in the fluid film, the pipe wall or the cladding sheet.",
            "Each conductivity is a constant mean value for its layer.",
            "The surroundings seen by radiation are at the air temperature; no solar gain.",
        ),
        limitations=(
            "Supports, flanges, valves and wet or damaged insulation add loss that can exceed that of the "
            "straight pipe; allow for them separately.",
            "The conductivity is not adjusted for temperature: check the returned mean temperature against the "
            "value assumed and repeat if needed.",
            "On small pipes a thin layer of poor insulation can increase the loss (critical radius); compare with "
            "P-801.",
            "Does not check condensation on cold lines, freezing time, or heat tracing demand.",
        ),
        sources=(CYLINDER_CONDUCTION, CHURCHILL_CHU, CHURCHILL_BERNSTEIN, MIXED, AIR_PROPERTIES, RADIATION),
        related=("mechanical/P-801", "mechanical/P-803"),
        formula=_formula,
    )
)
