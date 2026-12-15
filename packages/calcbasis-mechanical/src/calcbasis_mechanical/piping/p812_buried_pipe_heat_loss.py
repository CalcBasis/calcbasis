"""mechanical/P-812 — heat loss from a buried pipe."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p802_insulated_pipe_heat_loss import PIPE_DIAMETER, PIPE_TEMPERATURE

CALC_ID = "mechanical/P-812"

SHAPE_FACTOR = Source(
    title="Conduction from an isothermal cylinder buried in a semi-infinite medium",
    license_status="public_domain",
    note="The thermal resistance per unit length between a horizontal isothermal cylinder of diameter D with "
    "its axis at depth H and an isothermal plane surface is arccosh(2·H/D)/(2·π·k). This is the exact "
    "solution of the steady two-dimensional conduction problem and appears in heat transfer textbooks as a "
    "conduction shape factor; the values were compared with the ht library (MIT licence), function "
    "S_isothermal_pipe_to_plane.",
    url="https://github.com/CalebBell/ht",
)
SURFACE_FILM = Source(
    title="Surface film at the ground allowed for by an added depth",
    license_status="method_cited",
    note="A surface coefficient h at the ground is allowed for by burying the pipe deeper by k_soil/h, a soil "
    "layer with the same resistance as the film. This is the usual approximation in district-heating "
    "practice and, as far as recalled, in ISO 12241 and EN 13941; neither standard was read, so the form is "
    "from memory. The effect is small at normal depths.",
)


def _formula(v, ctx):
    d_pipe = v["outside_diameter"] * 1e-3
    s = (v["insulation_thickness"] or 0.0) * 1e-3
    k_ins = v["insulation_conductivity"]
    if s > 0.0 and k_ins is None:
        raise CalcError(
            "missing_input",
            "insulation_conductivity is needed when insulation_thickness is given.",
            hint="Give the conductivity of the insulation in W/(m·K).",
        )
    d_out = d_pipe + 2.0 * s
    depth = v["burial_depth"]
    if depth <= d_out / 2.0:
        raise CalcError(
            "out_of_scope",
            "The pipe axis must be deeper than the outer radius; the pipe is not fully buried.",
            hint="burial_depth is measured from the ground surface to the pipe centreline.",
        )
    k_soil = v["soil_conductivity"]
    h = v["surface_coefficient"]
    depth_eff = depth + (k_soil / h if h is not None else 0.0)
    r_soil = math.acosh(2.0 * depth_eff / d_out) / (2.0 * math.pi * k_soil)
    r_ins = math.log(d_out / d_pipe) / (2.0 * math.pi * k_ins) if s > 0.0 else 0.0
    dt = v["pipe_temperature"] - v["ground_surface_temperature"]
    q = dt / (r_soil + r_ins)
    cover = depth - d_out / 2.0
    if cover < d_out:
        ctx.warn(
            "shallow_burial",
            f"The cover of {cover:.2f} m is less than one outer diameter. The surface temperature above the "
            "pipe is then disturbed by the pipe itself and the result is approximate.",
        )
    out = {
        "heat_loss_per_length": q,
        "outer_surface_temperature": v["pipe_temperature"] - q * r_ins,
        "soil_resistance": r_soil,
        "insulation_resistance": r_ins,
    }
    if v["length"] is not None:
        out["total_heat_loss"] = q * v["length"] / 1e3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buried pipe heat loss",
        version="1.0.0",
        summary=(
            "Steady heat loss (or gain) per metre of a single buried pipe, bare or insulated, from the "
            "conduction resistance of the soil, arccosh(2·H/D)/(2·π·k), in series with the insulation. Also "
            "gives the temperature at the outside of the insulation."
        ),
        keywords=(
            "buried pipe heat loss",
            "underground pipe heat loss",
            "soil thermal resistance",
            "conduction shape factor buried cylinder",
            "district heating pipe loss",
            "埋地管散热",
            "埋地管道热损失",
            "土壤热阻",
        ),
        inputs=(
            Param(
                PIPE_DIAMETER.name,
                "Outside diameter of the pipe (inside diameter of the insulation, if any).",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            PIPE_TEMPERATURE,
            Param(
                "ground_surface_temperature",
                "Temperature of the ground surface, or of the air above it when surface_coefficient is given. "
                "For annual losses use the annual mean. No default.",
                unit="degC",
                symbol="T_g",
                hard_min=-60.0,
                hard_max=80.0,
            ),
            Param(
                "burial_depth",
                "Depth from the ground surface to the pipe centreline.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=20.0,
                range_reason="deeper than usual trench depths; check the unit.",
            ),
            Param(
                "soil_conductivity",
                "Thermal conductivity of the soil. It depends strongly on moisture: roughly 0.3 to 0.5 "
                "W/(m·K) for dry sand, 1 to 1.5 for moist soil and 2 or more for saturated soil (indicative "
                "figures from memory). No default.",
                unit="W/(m*K)",
                symbol="k_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.15,
                soft_max=4.0,
                range_reason="outside the range of natural soils; check the unit.",
            ),
            Param(
                "insulation_thickness",
                "Thickness of insulation on the pipe. Optional; leave out for a bare pipe.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "insulation_conductivity",
                "Thermal conductivity of the insulation in its buried condition (wet insulation conducts far "
                "more than dry). Needed with insulation_thickness.",
                unit="W/(m*K)",
                symbol="k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "surface_coefficient",
                "Heat transfer coefficient between the ground surface and the air. Optional; if given, "
                "ground_surface_temperature is the air temperature. Leave out to fix the surface temperature.",
                unit="W/(m**2*K)",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of buried pipe. Optional; gives the total heat loss.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("heat_loss_per_length", "Heat flow from the pipe per metre; negative for a cold pipe.", "W/m", "q"),
            Output(
                "outer_surface_temperature",
                "Temperature at the outside of the insulation (of the bare pipe if there is none), where it "
                "meets the soil.",
                "degC",
                "T_o",
            ),
            Output("total_heat_loss", "Heat flow over the given length.", "kW", "Q"),
            Output("soil_resistance", "Thermal resistance of the soil per metre.", "m*K/W", "R_s", intermediate=True),
            Output(
                "insulation_resistance",
                "Thermal resistance of the insulation per metre.",
                "m*K/W",
                "R_i",
                intermediate=True,
            ),
        ),
        formulas=(
            "R_s = arccosh(2·H_e/D_o)/(2·π·k_s), D_o = D + 2·s",
            "H_e = H + k_s/h (H_e = H without a surface coefficient)",
            "R_i = ln(D_o/D)/(2·π·k)",
            "q = (T_p − T_g)/(R_s + R_i)",
            "T_o = T_p − q·R_i, Q = q·L",
        ),
        assumptions=(
            "Steady state in uniform soil of constant conductivity; flat, isothermal ground surface.",
            "The outside of the insulation (or bare pipe) is at one temperature all round.",
            "The pipe wall, coating and inside film have no resistance, so the pipe is at the fluid temperature.",
            "A single pipe, with no other pipe or heat source nearby.",
        ),
        limitations=(
            "Two pipes in one trench (supply and return) heat each other; this single-pipe result overstates "
            "the loss of each.",
            "Soil takes weeks to months to reach steady state, and seasonal swings of the surface temperature "
            "reach pipe depth with a delay; use the result with a suitable mean surface temperature.",
            "Drying of the soil around a hot pipe, groundwater flow, frost and snow cover change the effective "
            "conductivity and are not modelled.",
            "Does not give the temperature drop of the fluid along the line; put the heat loss into mechanical/P-808.",
        ),
        sources=(SHAPE_FACTOR, SURFACE_FILM),
        related=("mechanical/P-802", "mechanical/P-808", "mechanical/P-719"),
        formula=_formula,
    )
)
