"""mechanical/F-7003 — dwell time and release of air in a reservoir."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import DENSITY, VISCOSITY, positive

CALC_ID = "mechanical/F-7003"

G = 9.80665

STOKES = Source(
    title="CalcBasis derivation: rise of small bubbles by Stokes' law and dwell time in the tank",
    license_status="own_derivation",
    note="Buoyancy of the bubble equals the drag 3·π·μ·d·w of a small sphere in slow flow.",
)


def _formula(v, ctx):
    rho, mu, flow = v["density"], v["dynamic_viscosity"] / 1000.0, v["return_flow"]
    level = v["oil_level"] / 1000.0
    dwell = 60.0 * v["oil_volume"] * v["useful_share"] / flow
    d = v["bubble_diameter"] / 1000.0
    rise = rho * G * d**2 / (18.0 * mu)
    needed = level / dwell
    reynolds = rho * rise * d / mu
    if reynolds > 1.0:
        ctx.warn(
            "bubble_too_large",
            f"The Reynolds number of the bubble is {reynolds:.3g}: above 1 it rises more slowly than shown.",
        )
    out = {
        "dwell_time": dwell,
        "bubble_rise_speed": rise,
        "rise_time": level / rise,
        "smallest_bubble": 1000.0 * math.sqrt(18.0 * mu * needed / (rho * G)),
        "tank_changes": 60.0 * flow / v["oil_volume"],
        "bubble_reynolds": reynolds,
    }
    out["time_reserve"] = dwell / out["rise_time"]
    out["volume_needed"] = v["oil_volume"] / out["time_reserve"]
    if out["time_reserve"] < 1.0:
        ctx.warn("air_stays_in", "Bubbles of this size do not reach the surface before the oil is sucked in again.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reservoir dwell time and release of air bubbles",
        version="1.0.0",
        summary=(
            "How long the oil stays in the tank, whether air bubbles of a given size reach the surface in that "
            "time, the smallest bubble that is still released and the oil volume that would be needed."
        ),
        keywords=(
            "reservoir residence time",
            "dwell time tank",
            "air release oil",
            "bubble rise time oil",
            "deaeration reservoir",
            "油箱停留时间",
            "油液除气",
            "气泡上浮",
            "油箱循环次数",
            "油里有气泡",
        ),
        inputs=(
            positive("oil_volume", "Oil in the tank.", "L", "V"),
            positive("return_flow", "Flow through the tank.", "L/min", "Q"),
            positive("oil_level", "Depth of the oil that a bubble has to rise through.", "mm", "h"),
            DENSITY,
            VISCOSITY,
            positive(
                "bubble_diameter",
                "Diameter of the bubbles.",
                "mm",
                "d",
                required=False,
                default=0.5,
                default_reason="small bubbles you can still see",
            ),
            Param(
                "useful_share",
                "Share of the oil that takes part in the flow; below 1 without baffles.",
                symbol="x_V",
                required=False,
                default=1.0,
                default_reason="tank with good baffles",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("dwell_time", "Time the oil stays in the tank.", "s", "t"),
            Output("rise_time", "Time a bubble needs to the surface.", "s", "t_B"),
            Output("time_reserve", "Dwell time over rise time; above 1 the bubbles get out.", "1", "S_t"),
            Output("smallest_bubble", "Smallest bubble that gets out.", "mm", "d_min"),
            Output(
                "volume_needed", "Oil volume at which the given bubbles just get out, at the same level.", "L", "V_n"
            ),
            Output("tank_changes", "How often the oil passes the tank.", "1/h", "z_h"),
            Output("bubble_rise_speed", "Speed of the bubble.", "m/s", "w", intermediate=True),
            Output("bubble_reynolds", "Reynolds number of the bubble.", "1", "Re", intermediate=True),
        ),
        formulas=(
            "t = x_V·V/Q, z_h = Q/V",
            "w = ρ·g·d²/(18·μ), Re = ρ·w·d/μ",
            "t_B = h/w, S_t = t/t_B",
            "d_min = √[18·μ·h/(ρ·g·t)]",
            "V_n = V/S_t",
        ),
        assumptions=(
            ("Small, round bubbles that act like solid balls; they rise straight up through oil that flows sideways."),
            ("The mass of the air is left out."),
        ),
        limitations=(
            (
                "Swirl and a return above the oil level bring new air in: let the return end below the level and "
                "use baffles."
            ),
            ("Dissolved air does not leave this way; it comes out when the pressure falls."),
        ),
        sources=(STOKES,),
        related=(
            "mechanical/F-7002",
            "mechanical/F-1204",
            "mechanical/F-5003",
            "mechanical/F-7101",
        ),
        formula=_formula,
    )
)
