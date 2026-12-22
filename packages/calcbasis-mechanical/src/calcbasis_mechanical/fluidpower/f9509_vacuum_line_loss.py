"""mechanical/F-9509 — pressure loss in a rough vacuum line."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import GAS_CONSTANT, KELVIN, M_AIR
from ._lines import BLASIUS_LIMIT, IOWA_BLASIUS, LAMINAR_LIMIT, PURDUE_LOSSES, TURBULENT_LIMIT
from ._oil import ATMOSPHERE, positive
from .f9201_pneumatic_valve_flow import T_REF
from .f9512_altitude_pneumatics import ATMOSPHERE_1976

CALC_ID = "mechanical/F-9509"

VACUUM_LINE = Source(
    title="CalcBasis derivation: isothermal flow of thin air in a line",
    license_status="own_derivation",
    note="Ideal gas at constant temperature; the difference of the squared absolute pressures gives the flow. The change of "
    "the kinetic energy is left out.",
)
AIR_BETA, AIR_S = 1.458e-6, 110.4
"""Constants of equation 51 of the U.S. Standard Atmosphere 1976: kg/(s·m·K^0.5) and K."""


def _formula(v, ctx):
    patm, kelvin = v["atmospheric_pressure"], v["air_temperature"] + KELVIN
    vacuum = v["pump_vacuum"]
    if not 0.0 < vacuum < patm:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the vacuum must lie between zero and the atmospheric pressure. No result is returned.",
            hint="Give the vacuum in bar below the atmosphere.",
        )
    gas = GAS_CONSTANT / M_AIR
    bore, area = v["bore"] / 1000.0, math.pi * v["bore"] ** 2 / 4e6
    mass_flow = v["flow"] / 6e4 * 1e5 / (gas * T_REF)
    viscosity = AIR_BETA * kelvin**1.5 / (kelvin + AIR_S)
    reynolds = mass_flow * bore / (area * viscosity)
    if reynolds <= LAMINAR_LIMIT:
        factor = 64.0 / reynolds
    else:
        factor = 0.316 / reynolds**0.25
        if reynolds < TURBULENT_LIMIT:
            ctx.warn(
                "transition_flow",
                f"The Reynolds number {reynolds:.0f} lies between laminar and turbulent flow; the turbulent value is "
                "given, the real loss can be lower.",
            )
        elif reynolds > BLASIUS_LIMIT:
            ctx.warn(
                "above_blasius_range",
                f"The Reynolds number {reynolds:.0f} is above 100,000, where the friction factor used here gets too low.",
            )
    end = (patm - vacuum) * 1e5
    start2 = end**2 + factor * (v["length"] + v["fittings_length"]) / bore * (mass_flow / area) ** 2 * gas * kelvin
    start = math.sqrt(start2)
    if start >= patm * 1e5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: this line cannot carry the flow: no vacuum would be left at the cup. No result is returned.",
            hint="Take a larger bore, a shorter line or less flow.",
        )
    speed = mass_flow * gas * kelvin / (end * area)
    mach = speed / math.sqrt(1.4 * gas * kelvin)
    if mach > 0.3:
        ctx.warn(
            "air_too_fast",
            f"The air reaches {speed:.0f} m/s in front of the pump. At such speeds the real loss is higher than shown.",
        )
    left = patm - start / 1e5
    return {
        "cup_vacuum": left,
        "pressure_loss": vacuum - left,
        "vacuum_share": left / vacuum,
        "air_speed": speed,
        "reynolds_number": reynolds,
        "friction_factor": factor,
        "line_volume": 1000.0 * area * v["length"],
        "mach_number": mach,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vacuum line pressure loss: vacuum left at the suction cup",
        version="1.0.0",
        summary=(
            "Vacuum that is left at the suction cups behind a hose or pipe when air flows through it, for the "
            "rough vacuum of handling technology, with the speed of the air and the volume of the line."
        ),
        keywords=(
            "vacuum hose pressure loss",
            "vacuum line sizing",
            "vacuum left at suction cup",
            "vacuum pipe diameter",
            "rough vacuum flow",
            "真空管路压降",
            "真空软管压损",
            "真空管径",
            "吸盘处真空度",
            "粗真空管路",
        ),
        inputs=(
            positive("flow", "Flow as reference air (1 bar, 20 °C): leakage of all cups on this line.", "L/min", "Q_n"),
            positive("bore", "Bore of the line.", "mm", "d"),
            positive("length", "Length of the line.", "m", "L"),
            positive("pump_vacuum", "Vacuum at the pump or ejector, in bar below the atmosphere.", "bar", "p_P"),
            Param(
                "fittings_length",
                "Length of straight line that has the same loss as all fittings.",
                unit="m",
                symbol="L_f",
                required=False,
                default=0.0,
                default_reason="line without fittings",
                hard_min=0.0,
            ),
            Param(
                "air_temperature",
                "Temperature of the air.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_min=-100.0,
                hard_max=500.0,
                soft_min=-40.0,
                soft_max=120.0,
                range_reason="usual limits of vacuum hoses; check the unit",
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("cup_vacuum", "Vacuum at the far end, in bar below the atmosphere.", "bar", "p_C"),
            Output("pressure_loss", "Vacuum lost in the line.", "bar", "Δp"),
            Output(
                "vacuum_share", "Vacuum at the cup over that at the pump: the holding force falls alike.", "1", "x_p"
            ),
            Output("air_speed", "Speed of the air in front of the pump.", "m/s", "v"),
            Output("line_volume", "Volume of the line, which has to be evacuated too.", "L", "V_L"),
            Output("reynolds_number", "Reynolds number.", "1", "Re"),
            Output("friction_factor", "Darcy friction factor.", "1", "λ"),
            Output("mach_number", "Speed of the air over the speed of sound.", "1", "Ma", intermediate=True),
        ),
        formulas=(
            "ṁ = ρ_0·Q_n, ρ_0 = (1 bar)/(R·293.15 K)",
            "μ = 1.458·10⁻⁶·T^1.5/(T + 110.4) in Pa·s, T in K",
            "Re = 4·ṁ/(π·d·μ), λ = 64/Re or 0.316/Re^0.25 above 2300",
            "P_P = p_atm − p_P, P_C² = P_P² + λ·(L + L_f)/d·[4·ṁ/(π·d²)]²·R·T",
            "p_C = p_atm − P_C, Δp = p_P − p_C, x_p = p_C/p_P",
            "v = 4·ṁ·R·T/(π·d²·P_P), Ma = v/√(1.4·R·T)",
            "V_L = π·d²/4·L",
        ),
        assumptions=(
            ("Smooth hose or pipe, and the air has settled to the temperature of the room."),
            ("Rough vacuum, where the air still flows as a continuous gas."),
        ),
        limitations=(
            ("While the line is being evacuated the flow is much larger than the leakage: see mechanical/F-9504."),
            ("Corrugated hoses lose several times more."),
        ),
        sources=(
            VACUUM_LINE,
            PURDUE_LOSSES,
            IOWA_BLASIUS,
            ATMOSPHERE_1976,
        ),
        related=(
            "mechanical/F-9504",
            "mechanical/F-9505",
            "mechanical/F-9502",
            "mechanical/P-405",
        ),
        formula=_formula,
    )
)
