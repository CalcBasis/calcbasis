"""mechanical/H-9105 — liquid cold plate with channels."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import AHTT_FIN, positive, scope_error, temperature
from ._convection import AHTT_LAMINAR, AHTT_TURBULENT, FLUID, need_range, prandtl, reynolds
from ._heatsink import DUCT_ENTRY, LAMINAR, TURBULENT, fin_efficiency, rectangle

CALC_ID = "mechanical/H-9105"


def _formula(v, ctx):
    width, length, base = v["plate_width"] / 1000.0, v["plate_length"] / 1000.0, v["base_thickness"] / 1000.0
    w, height, count, passes = v["channel_width"] / 1000.0, v["channel_height"] / 1000.0, v["channels"], v["passes"]
    rib = width / count - w
    if rib <= 0.0:
        raise scope_error(CALC_ID, "the channels do not fit into the width.", "Use fewer or narrower channels.")
    if count % passes:
        raise scope_error(CALC_ID, "the channels do not divide evenly among the passes.", "Check channels and passes.")
    k, pr = v["conductivity"], prandtl(v)
    need_range(CALC_ID, "the Prandtl number", pr, 0.6, 1e5)
    volume = v["flow"] / 60000.0
    velocity = volume * passes / (count * w * height)
    dh = 2.0 * w * height / (w + height)
    re = reynolds({**v, "velocity": velocity}, dh)
    need_range(CALC_ID, "the Reynolds number", re, 1.0, 5e6)
    nu, f = rectangle(re, pr, w, height, length)
    h = nu * k / dh
    eta = fin_efficiency(h, v["plate_conductivity"], rib, height)
    stream = v["density"] * volume * v["specific_heat"]
    carried = h * count * length * (w + 2.0 * height * eta)
    metal = base / (v["plate_conductivity"] * width * length)
    resistance = metal + 1.0 / (stream * -math.expm1(-carried / stream))
    fall = (f * passes * length / dh + v["extra_loss"]) * v["density"] * velocity**2 / 2.0
    face = v["inlet_temperature"] + v["heat"] * resistance
    if LAMINAR < re < TURBULENT:
        ctx.warn("transition", "Between laminar and turbulent flow the values are uncertain by 20 % and more.")
    if passes > 1 and v["extra_loss"] <= 1.5:
        ctx.warn("turns", "The loss coefficient has no share for the turns between the passes: add it.")
    if velocity > 3.0:
        ctx.warn("fast_flow", "Above 3 m/s: check erosion of the metal and noise.")
    if v["heat"] / stream > 20.0:
        ctx.warn("warm_liquid", "The liquid warms up by more than 20 K: the face is far from even.")
    return {
        "resistance": resistance,
        "face_temperature": face,
        "outlet_temperature": v["inlet_temperature"] + v["heat"] / stream,
        "pressure_loss": fall / 1000.0,
        "pump_power": fall * volume,
        "velocity": velocity,
        "reynolds": re,
        "coefficient": h,
        "rib_efficiency": eta,
        "flow_part": 1.0 / (stream * resistance),
        "base_part": metal / resistance,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Liquid cold plate: thermal resistance, temperature and pressure loss",
        version="1.0.0",
        summary=(
            "Thermal resistance, surface temperature, outlet temperature and pressure loss of a metal plate with "
            "rectangular channels that a liquid cools: cold plates for power electronics, batteries and lasers, "
            "microchannel coolers."
        ),
        keywords=(
            "cold plate thermal resistance",
            "liquid cooling plate design",
            "cold plate pressure drop",
            "microchannel cooler",
            "water cooled heat sink",
            "battery cooling plate",
            "液冷板计算",
            "水冷板热阻",
            "冷板压降",
            "微通道冷板",
            "液冷散热器",
            "电池液冷板",
        ),
        inputs=(
            positive("plate_width", "Width of the cooled face, across the channels.", "mm", "B"),
            positive("plate_length", "Length of the cooled face, along the channels.", "mm", "L"),
            positive("base_thickness", "Thickness of metal between the cooled face and the channels.", "mm", "d"),
            Param(
                "channels",
                "Number of channels side by side below the face.",
                unit="1",
                symbol="n",
                hard_min=1,
                hard_max=1000,
                whole=True,
            ),
            Param(
                "passes",
                "Number of times the liquid crosses the plate: 1 for all channels in parallel.",
                unit="1",
                symbol="z",
                hard_min=1,
                hard_max=100,
                whole=True,
                default=1,
                default_reason="all channels in parallel",
            ),
            positive("channel_width", "Width of a channel, parallel to the face.", "mm", "w"),
            positive("channel_height", "Height of a channel, away from the face.", "mm", "H"),
            positive("plate_conductivity", "Conductivity of the metal.", "W/(m*K)", "k_s"),
            positive("heat", "Heat to give off.", "W", "P"),
            positive("flow", "Flow of the liquid through the plate.", "L/min", "V"),
            temperature("inlet_temperature", "Temperature of the liquid at the inlet.", "t_1"),
            *FLUID,
            Param(
                "extra_loss",
                "Loss coefficient of inlet, outlet and turns together, for the velocity in the channels.",
                unit="1",
                symbol="ζ",
                hard_min=0.0,
                default=1.5,
                default_reason="0.5 for a sharp inlet and 1.0 for the outlet, no turns",
            ),
        ),
        outputs=(
            Output("resistance", "Thermal resistance from the face to the liquid at the inlet.", "K/W", "R"),
            Output("face_temperature", "Temperature of the cooled face.", "degC", "t_s"),
            Output("outlet_temperature", "Temperature of the liquid at the outlet.", "degC", "t_2"),
            Output("pressure_loss", "Pressure loss of the channels with inlet, outlet and turns.", "kPa", "Δp"),
            Output("pump_power", "Flow times pressure loss.", "W", "P_p"),
            Output("velocity", "Velocity in the channels.", "m/s", "v"),
            Output("reynolds", "Reynolds number of a channel.", "1", "Re"),
            Output("coefficient", "Coefficient in the channels.", "W/(m**2*K)", "h"),
            Output("rib_efficiency", "Efficiency of the ribs between the channels.", "1", "η"),
            Output("flow_part", "Part of the resistance that is due to the warming of the liquid alone.", "1", "x_f"),
            Output("base_part", "Part that is due to the metal above the channels.", "1", "x_d"),
        ),
        formulas=(
            "v = V·z/(n·w·H), d_h = 2·w·H/(w + H), Re = ρ·v·d_h/μ",
            (
                "Laminar: Nu = [Nu_d³ + (1.615·(C/64·Re·Pr·d_h/L)^(1/3) − 0.7)³]^(1/3), f = C/Re; Nu_d = 2.976 "
                "(square) to 7.541 (flat), C = 56.9 to 96"
            ),
            (
                "Turbulent, Re ≥ 4000: Nu = (f/8)·(Re − 1000)·Pr/[1 + 12.7·(f/8)^0.5·(Pr^(2/3) − 1)], f = (1.82·lg Re "
                "− 1.64)^(−2); straight line between 2300 and 4000"
            ),
            "t_r = B/n − w, m = (2·h/(k_s·t_r))^0.5, η = tanh(m·H)/(m·H), G = h·n·L·(w + 2·H·η)",
            "R = d/(k_s·B·L) + 1/{W·[1 − exp(−G/W)]}, W = ρ·V·c, t_s = t_1 + P·R",
            "Δp = (f·z·L/d_h + ζ)·ρ·v²/2",
        ),
        assumptions=(
            "The heat covers the whole face and spreads so that the metal at the channels has one temperature.",
            "The flow divides evenly among the channels; the ribs take the whole width between them.",
            "The cover on the other side adds nothing.",
            "Fluid properties do not change along the way: take them at the mean liquid temperature.",
        ),
        limitations=(
            "Small sources: add the spreading resistance of mechanical/H-1405.",
            (
                "The velocity profile that still grows near the inlet adds a little heat transfer and pressure loss, "
                "which is left out."
            ),
            "Tubes pressed or glued into a plate have a joint that this leaves out.",
            "Hoses, couplings and manifolds often lose more pressure than the plate.",
        ),
        sources=(
            DUCT_ENTRY,
            AHTT_LAMINAR,
            AHTT_TURBULENT,
            AHTT_FIN,
        ),
        related=(
            "mechanical/H-9104",
            "mechanical/H-9102",
            "mechanical/H-1405",
            "mechanical/H-3104",
            "mechanical/H-3107",
        ),
        formula=_formula,
    )
)
