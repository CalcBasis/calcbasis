"""mechanical/F-8203 — pressure peak when a valve closes on a moving load."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import MECHANICS, pressure
from ._dynamics import MASS, volume
from ._oil import oil_modulus, positive

CALC_ID = "mechanical/F-8203"


def _formula(v, ctx):
    # SI: K in Pa, V in m³, A in m²
    k, vol = v["bulk_modulus"] * 1e6, v["trapped_volume"] / 1e3
    rise = v["speed"] * math.sqrt(k * v["mass"] / vol) / 1e5
    peak = v["pressure_before"] + rise
    out = {
        "pressure_rise": rise,
        "peak_pressure": peak,
        "kinetic_energy": 0.5 * v["mass"] * v["speed"] ** 2,
    }
    if v["piston_area"] is not None:
        area = v["piston_area"] / 1e4
        out["stopping_distance"] = 1000.0 * rise * 1e5 * vol / (k * area)
        out["stopping_time"] = math.pi / 2.0 * math.sqrt(v["mass"] * vol / k) / area
    limit = v["allowable_pressure"]
    if limit is not None:
        if peak > limit:
            ctx.warn(
                "peak_above_limit",
                f"The peak of {peak:.4g} bar is above the allowable {limit:.4g} bar. Close the valve more slowly, or "
                "fit a relief valve close to the cylinder.",
            )
        if limit > v["pressure_before"]:
            out["allowable_speed"] = v["speed"] * (limit - v["pressure_before"]) / rise
    if rise > 0.05 * k / 1e5:
        ctx.warn("soft_oil", "The rise is more than 5 % of the bulk modulus; the small-compression model gets rough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure peak when a moving load is stopped by a valve",
        version="1.0.0",
        summary=(
            "Pressure peak in the locked oil volume when a valve closes suddenly on a moving mass: the kinetic energy "
            "goes into the oil, Δp = v·√(K·m/V). With the speed that keeps the peak below a limit and the short way "
            "and time in which the load stops."
        ),
        keywords=(
            "pressure peak",
            "pressure spike",
            "sudden valve closing",
            "braking a load",
            "hydraulic shock",
            "moving mass",
            "kinetic energy",
            "制动压力峰值",
            "压力冲击",
            "换向冲击",
            "液压冲击",
            "急停",
            "惯性负载",
        ),
        inputs=(
            MASS,
            positive("speed", "Speed of the load when the valve closes.", "m/s", "v"),
            volume("trapped_volume", "Oil volume locked between piston and valve, with the line.", "V"),
            oil_modulus(
                "Effective bulk modulus of the oil with air and container, see mechanical/F-1204 and mechanical/F-1205."
            ),
            pressure(
                "pressure_before",
                "Pressure in this volume before the valve closes, that of the steady load.",
                "p_0",
                required=False,
                default=0.0,
                default_reason="load moving on level guides without back pressure",
            ),
            positive("piston_area", "Area of the piston on this side, for way and time.", "cm**2", "A", required=False),
            pressure(
                "allowable_pressure", "Highest pressure allowed for cylinder, line and valve.", "p_all", required=False
            ),
        ),
        outputs=(
            Output("peak_pressure", "Highest pressure in the locked volume.", "bar", "p_max"),
            Output("pressure_rise", "Rise above the pressure before.", "bar", "Δp"),
            Output("allowable_speed", "Speed that just reaches the allowable pressure.", "m/s", "v_all"),
            Output("stopping_distance", "Way the load still moves.", "mm", "s"),
            Output("stopping_time", "Time until the load stands still.", "s", "t"),
            Output("kinetic_energy", "Energy of the load.", "J", "E_k"),
        ),
        formulas=(
            "E_k = m·v²/2 = V·Δp²/(2·K)",
            "Δp = v·√(K·m/V)",
            "p_max = p_0 + Δp",
            "v_all = v·(p_all − p_0)/Δp",
            "s = V·Δp/(K·A)",
            "t = π/2·√(m·V/K)/A",
        ),
        assumptions=(
            "The valve closes at once and the line is short, so the whole volume has one pressure.",
            "The driving side adds no force while the load stops: its pressure falls away. No friction and no leakage.",
        ),
        limitations=(
            "A pump that keeps pushing on the other side raises the peak; a relief valve or slow closing lowers it.",
            "The other side can run empty while the load stops; feed it through a check valve.",
            "For the shock in a long line see the water hammer calculations of the piping group.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/F-3301", "mechanical/F-8301", "mechanical/F-1205"),
        formula=_formula,
    )
)
