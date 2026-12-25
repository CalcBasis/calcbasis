"""mechanical/H-9102 — plate fin heat sink with a fan."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import AHTT_FIN, positive, scope_error, temperature
from ._convection import AHTT_TURBULENT, US_ATMOSPHERE, air, need_range
from ._heatsink import CHANNEL, LAMINAR, TURBULENT, channel_nusselt, fin_efficiency, gap_of

CALC_ID = "mechanical/H-9102"


def _formula(v, ctx):
    gap, fins, length, height = gap_of(CALC_ID, v), v["fins"], v["length"] / 1000.0, v["fin_height"] / 1000.0
    inlet, pressure = v["air_temperature"] + 273.15, v["pressure"] * 1000.0
    need_range(CALC_ID, "the air temperature in °C", v["air_temperature"], -50.0, 200.0)
    need_range(CALC_ID, "the pressure in kPa", v["pressure"], 20.0, 500.0)
    first = air(inlet, pressure)
    stream = first["density"] * v["air_flow"] / 3600.0 * first["specific_heat"]
    warming = v["heat"] / stream
    if warming > 200.0:
        raise scope_error(CALC_ID, f"the air would warm up by {warming:.4g} K.", "Raise the air flow.")
    gas = air(inlet + warming / 2.0, pressure)
    velocity = v["air_flow"] / 3600.0 / ((fins - 1) * gap * height) * first["density"] / gas["density"]
    if velocity > 60.0:
        raise scope_error(CALC_ID, f"{velocity:.4g} m/s between the fins is above 60 m/s.", "Check flow and fins.")
    re = 2.0 * gap * velocity / gas["kinematic"]
    nu, loss = channel_nusselt(re, gas["prandtl"], gap, length)
    h = nu * gas["conductivity"] / gap
    eta = fin_efficiency(h, v["conductivity"], v["fin_thickness"] / 1000.0, height)
    carried = h * (fins - 1) * (2.0 * height * eta + gap) * length
    resistance = 1.0 / (stream * -math.expm1(-carried / stream))
    fall = (loss + v["extra_loss"]) * gas["density"] * velocity**2 / 2.0
    base = v["air_temperature"] + v["heat"] * resistance
    if LAMINAR < re < TURBULENT:
        ctx.warn("transition", "Between laminar and turbulent flow the values are uncertain by 20 % and more.")
    if height < 4.0 * gap:
        ctx.warn("low_fins", "Fins lower than four gaps: the ends of the channel slow the air, which is left out.")
    if base > 150.0:
        ctx.warn("hot_base", "The base is above 150 °C: more air or more fin area is needed.")
    return {
        "resistance": resistance,
        "base": base,
        "air_outlet": v["air_temperature"] + warming,
        "pressure_loss": fall,
        "air_power": fall * v["air_flow"] / 3600.0,
        "fin_gap": gap * 1000.0,
        "velocity": velocity,
        "reynolds": re,
        "coefficient": h,
        "fin_efficiency": eta,
        "flow_part": 1.0 / (stream * resistance),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Plate fin heat sink with a fan: resistance, temperature and pressure loss",
        version="1.0.0",
        summary=(
            "Thermal resistance of a plate fin heat sink through which a fan blows a known flow of air, the "
            "temperature of its base, the warming of the air and the pressure loss that the fan has to overcome."
        ),
        keywords=(
            "forced convection heat sink",
            "heat sink with fan",
            "heat sink pressure drop",
            "heat sink airflow resistance",
            "plate fin heat sink forced air",
            "CPU cooler calculation",
            "强制风冷散热器",
            "散热器风阻",
            "风冷散热器热阻",
            "散热器风扇选型",
            "散热片压降",
            "强迫风冷计算",
        ),
        inputs=(
            positive("width", "Width of the base, across the fins.", "mm", "B"),
            positive("length", "Length of the fins, along the flow.", "mm", "L"),
            positive("fin_height", "Height of the fins above the base.", "mm", "H"),
            positive("fin_thickness", "Thickness of the fins.", "mm", "t"),
            Param("fins", "Number of fins.", unit="1", symbol="n", hard_min=2, hard_max=500, whole=True),
            positive("conductivity", "Conductivity of the fins.", "W/(m*K)", "k"),
            positive("air_flow", "Air that passes between the fins, at the inlet.", "m**3/h", "V"),
            positive("heat", "Heat to give off.", "W", "P"),
            temperature("air_temperature", "Temperature of the air at the inlet.", "t_a"),
            Param(
                "extra_loss",
                "Loss coefficient of inlet and outlet, for the velocity between the fins.",
                unit="1",
                symbol="ζ",
                hard_min=0.0,
                default=1.5,
                default_reason="0.5 for a sharp inlet and 1.0 for the outlet",
            ),
            positive(
                "pressure",
                "Air pressure.",
                "kPa",
                "p",
                default=101.325,
                default_reason="standard atmosphere at sea level",
            ),
        ),
        outputs=(
            Output("resistance", "Thermal resistance from the base to the air at the inlet.", "K/W", "R"),
            Output("base", "Temperature of the base.", "degC", "t_s"),
            Output("air_outlet", "Mean temperature of the air at the outlet.", "degC", "t_o"),
            Output("pressure_loss", "Pressure loss of the air.", "Pa", "Δp"),
            Output("air_power", "Power the air needs: flow times pressure loss.", "W", "P_a"),
            Output("fin_gap", "Gap between the fins.", "mm", "s"),
            Output("velocity", "Velocity between the fins.", "m/s", "v"),
            Output("reynolds", "Reynolds number of twice the gap.", "1", "Re"),
            Output("coefficient", "Mean coefficient between the fins.", "W/(m**2*K)", "h"),
            Output("fin_efficiency", "Efficiency of the fins.", "1", "η"),
            Output("flow_part", "Part of the resistance that is due to the warming of the air alone.", "1", "x_f"),
        ),
        formulas=(
            "s = (B − n·t)/(n − 1), v = V/((n − 1)·s·H), Re = 2·s·v/ν",
            (
                "Laminar: h·s/k_a = (N_1^4.3 + 3.7705^4.3)^(1/4.3), N_1 = 0.664·Pr^(1/3)·[(1 + 5.6·x^0.5)/x]^0.5, x = "
                "L·ν/(s²·v)"
            ),
            (
                "Turbulent, Re ≥ 4000: h·2·s/k_a = (f/8)·(Re − 1000)·Pr/[1 + 12.7·(f/8)^0.5·(Pr^(2/3) − 1)], f = "
                "(1.82·lg Re − 1.64)^(−2); straight line between 2300 and 4000"
            ),
            (
                "Δp = (λ + ζ)·ρ·v²/2, λ = 24·x + [(6.5·x^0.5)^(−2.1) + 0.671^(−2.1)]^(−1/2.1) (laminar), f·L/(2·s) "
                "(turbulent)"
            ),
            "η = tanh(m·H)/(m·H), m = (2·h/(k·t))^0.5, G = h·(n − 1)·(2·H·η + s)·L",
            "R = 1/{W·[1 − exp(−G/W)]}, W = ρ·V·c, t_s = t_a + P·R",
        ),
        assumptions=(
            "All of the air passes between the fins: a shroud or duct closes the top.",
            "The base has one temperature: add mechanical/H-1405 for a small source on it.",
            "The air has the properties at the mean of its inlet and outlet temperature, smooth fins.",
        ),
        limitations=(
            (
                "Without a shroud a large part of the air goes over the fins, often more than half with narrow gaps: "
                "air_flow is the part between the fins."
            ),
            "A fan close to the fins blows unevenly and with swirl: the coefficient rises, the loss too.",
            "Dust narrows the gap: leave a margin below gaps of 2 mm.",
            "The working point lies where the curve of the fan meets the pressure loss.",
        ),
        sources=(
            CHANNEL,
            AHTT_TURBULENT,
            AHTT_FIN,
            US_ATMOSPHERE,
        ),
        related=(
            "mechanical/H-9101",
            "mechanical/H-9104",
            "mechanical/H-1405",
            "mechanical/H-3104",
            "mechanical/H-9106",
        ),
        formula=_formula,
    )
)
