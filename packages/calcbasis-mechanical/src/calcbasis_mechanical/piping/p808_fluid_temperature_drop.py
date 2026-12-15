"""mechanical/P-808 — temperature change of a flowing fluid along an insulated pipe."""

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
)
from .p802_insulated_pipe_heat_loss import CONDUCTIVITY, CYLINDER_CONDUCTION, PIPE_DIAMETER, insulated_pipe

CALC_ID = "mechanical/P-808"

ENERGY_BALANCE = Source(
    title="Energy balance on a fluid flowing in a pipe that exchanges heat with constant-temperature surroundings",
    license_status="public_domain",
    note="ṁ·c_p·dT = −U_l·(T − T_a)·dx integrates to T_out = T_a + (T_in − T_a)·exp(−U_l·L/(ṁ·c_p)), with U_l "
    "the heat loss per metre per kelvin of difference between fluid and air. The same expression is the basis "
    "of the temperature-change clause of ISO 12241, which was not read. Here U_l comes from the P-802 model, "
    "evaluated at the mean of inlet and outlet temperature and iterated.",
)

SPECIFIC_HEAT = Param(
    "specific_heat",
    "Specific heat capacity of the fluid at constant pressure (water about 4180 J/(kg·K), light oils about "
    "2000, air about 1005). No default.",
    unit="J/(kg*K)",
    symbol="c_p",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_min=100.0,
    soft_max=15000.0,
    range_reason="fluids lie between about 400 and 14 300 J/(kg·K) (hydrogen); check the unit.",
)


def _formula(v, ctx):
    t_in, ta = v["inlet_temperature"], v["ambient_temperature"]
    capacity = v["mass_flow"] * v["specific_heat"]
    length = v["length"]
    if t_in == ta:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the fluid enters at the air temperature, so there is no "
            "heat exchange and no temperature change. No result is returned.",
            hint="Check the inlet and ambient temperatures.",
        )
    d = v["outside_diameter"] / 1e3
    layers = [(v["insulation_thickness"] / 1e3, v["insulation_conductivity"])]

    def transmittance(fluid_c: float) -> float:
        r = insulated_pipe(d, layers, fluid_c, ta, v["emissivity"], v["wind_speed"], v["air_pressure"], CALC_ID)
        return r["per_length"] / (fluid_c - ta)

    u_inlet = transmittance(t_in)
    t_out = ta + (t_in - ta) * math.exp(-u_inlet * length / capacity)
    u = u_inlet
    for _ in range(100):
        mean = 0.5 * (t_in + t_out)
        if mean == ta:
            break
        u = transmittance(mean)
        new = ta + (t_in - ta) * math.exp(-u * length / capacity)
        if abs(new - t_out) <= 1e-12 * max(1.0, abs(new)):
            t_out = new
            break
        t_out = new
    change = t_in - t_out
    if abs(change) > 0.5 * abs(t_in - ta):
        ctx.warn(
            "large_temperature_change",
            f"The fluid loses {abs(change) / abs(t_in - ta):.0%} of its temperature difference to the air along "
            "the line. A single mean transmittance is a rough model over such a change; split the line into "
            "sections, and check viscosity, wax, hydrate or freezing limits at the outlet temperature.",
        )
    return {
        "outlet_temperature": t_out,
        "temperature_drop": change,
        "heat_loss": capacity * change / 1e3,
        "linear_transmittance": u,
        "inlet_heat_loss_per_length": u_inlet * (t_in - ta),
        "number_of_transfer_units": u * length / capacity,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Temperature drop of a fluid along an insulated pipe",
        version="1.0.0",
        summary=(
            "Outlet temperature of a single-phase fluid after flowing through a length of insulated pipe: "
            "T_out = T_a + (T_in − T_a)·exp(−U_l·L/(ṁ·c_p)), with the heat loss per metre and kelvin U_l taken "
            "from the insulated-pipe model of P-802. Works for hot lines (cooling) and cold lines (warming)."
        ),
        keywords=(
            "pipe temperature drop",
            "fluid cooling along pipeline",
            "temperature loss insulated pipe",
            "outlet temperature pipeline",
            "heat loss temperature change",
            "沿程温降",
            "管道温降",
            "流体出口温度",
        ),
        inputs=(
            PIPE_DIAMETER,
            Param(
                "insulation_thickness",
                "Thickness of the insulation.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            CONDUCTIVITY,
            Param(
                "inlet_temperature",
                "Fluid temperature at the start of the line.",
                unit="degC",
                symbol="T_in",
                hard_min=-200.0,
                hard_max=700.0,
            ),
            AMBIENT_TEMPERATURE,
            Param(
                "mass_flow",
                "Mass flow of the fluid.",
                unit="kg/s",
                symbol="ṁ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SPECIFIC_HEAT,
            Param("length", "Length of the line.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            EMISSIVITY,
            WIND_SPEED,
            AIR_PRESSURE,
        ),
        outputs=(
            Output("outlet_temperature", "Fluid temperature at the end of the line.", "degC", "T_out"),
            Output(
                "temperature_drop", "Inlet minus outlet temperature (negative for a cold line).", "delta_degC", "ΔT"
            ),
            Output("heat_loss", "Heat lost by the fluid over the line (negative for a heat gain).", "kW", "Q"),
            Output(
                "linear_transmittance",
                "Heat loss per metre per kelvin between fluid and air, at the mean fluid temperature.",
                "W/(m*K)",
                "U_l",
            ),
            Output("inlet_heat_loss_per_length", "Heat loss per metre at the inlet.", "W/m", "q_l", intermediate=True),
            Output("number_of_transfer_units", "U_l·L/(ṁ·c_p).", "1", "NTU", intermediate=True),
        ),
        formulas=(
            "T_out = T_a + (T_in − T_a)·exp(−U_l·L/(ṁ·c_p))",
            "U_l = q_l/(T − T_a) from the P-802 model at T = (T_in + T_out)/2",
            "Q = ṁ·c_p·(T_in − T_out)",
        ),
        assumptions=(
            "Single-phase fluid with constant specific heat; no condensation, flashing, freezing or reaction.",
            "The pipe wall and the fluid film have no thermal resistance, so the pipe surface is at the fluid "
            "temperature (as in P-802). This overstates the loss slightly for gases and viscous liquids.",
            "The insulation, air temperature and wind are the same along the whole line.",
            "Friction heating and the Joule-Thomson effect are neglected.",
        ),
        limitations=(
            "Supports, valves and flanges lose more heat than the plain run; add an allowance to the length "
            "or the transmittance.",
            "Not for saturated steam or other condensing vapours, where heat loss produces condensate at "
            "constant temperature, not a temperature drop.",
            "Buried lines and lines in water need a different outside resistance.",
        ),
        sources=(
            ENERGY_BALANCE,
            CYLINDER_CONDUCTION,
            CHURCHILL_CHU,
            CHURCHILL_BERNSTEIN,
            MIXED,
            AIR_PROPERTIES,
            RADIATION,
        ),
        related=("mechanical/P-802", "mechanical/P-801", "mechanical/P-813"),
        formula=_formula,
    )
)
