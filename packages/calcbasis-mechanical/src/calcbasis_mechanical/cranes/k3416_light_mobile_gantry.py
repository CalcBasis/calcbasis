"""mechanical/K-3416 — light gantry that people push by hand."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3416"


def _formula(v, ctx):
    load, own = v["load_mass"] * GRAVITY, v["gantry_mass"] * GRAVITY  # kN
    span, base, high = v["span"], v["wheel_base"], v["hook_height"]
    low = high / 2.0 if v["mass_height"] is None else v["mass_height"]
    near = v["trolley_distance"]
    if near > span:
        raise CalcError("invalid_value", f"{CALC_ID}: the trolley is beyond the span.", hint="Lower trolley_distance.")
    line = v["beam_mass"] * GRAVITY / 1000.0  # kN/m
    if line * span > own * (1.0 + 1e-9):
        raise CalcError("invalid_value", f"{CALC_ID}: the beam is heavier than the gantry.", hint="Raise gantry_mass.")
    tilt = math.atan(v["slope"] / 100.0)
    stop = v["deceleration"] / GRAVITY
    total = load + own
    lever = load * high + own * low
    hold = total * math.cos(tilt) * base / 2.0
    push = lever * (math.sin(tilt) + stop)
    if push >= hold:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the gantry tips over.", hint="Use a longer wheel base, or lower the load."
        )
    factor = 1.0 + v["lift_effect"]
    bend = factor * load * span / 4.0 + line * span**2 / 8.0
    sag = (load * span**3 / 48.0 + 5.0 * line * span**4 / 384.0) / (v["elastic_modulus"] * v["beam_inertia"] * 0.01)
    corner = (load * (1.0 - near / span) + own / 2.0) * math.cos(tilt) / 2.0
    share = (load * (1.0 - near / span) * high + own / 2.0 * low) * (math.sin(tilt) + stop) / base
    out = {
        "push_force": total * (v["rolling_resistance"] * math.cos(tilt) + math.sin(tilt)) * 1000.0,
        "largest_wheel_load": corner + share,
        "largest_deceleration": (hold / lever - math.sin(tilt)) * GRAVITY,
        "tipping_slope": 100.0 * total * base / 2.0 / lever,
        "side_pull": (hold - push) / high,
        "beam_moment": bend,
        "beam_stress": bend / v["beam_modulus"] * 1000.0,
        "beam_deflection": sag * 1000.0,
    }
    if push > 0.0:
        out["tipping_safety"] = hold / push
        if out["tipping_safety"] < 1.5:
            ctx.warn(
                "low_safety", "The safety against tipping is below 1.5. Move the gantry more slowly or lower the load."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Light mobile gantry: pushing, tipping and beam",
        version="1.0.0",
        summary="Light gantry on castors that is pushed by hand with the load: push force on a sloping floor, largest wheel load, safety against tipping when it stops, and stress and sag of the beam.",
        keywords=(
            "portable gantry crane push force",
            "mobile a-frame gantry tipping",
            "aluminium gantry on castors load",
            "rolling gantry slope floor stability",
            "移动 龙门架 手推 力",
            "小型 龙门架 倾覆",
            "轻型 门架 脚轮 轮压",
            "手推 龙门吊 稳定",
        ),
        inputs=(
            positive("load_mass", "Mass of load, hoist and trolley.", "t", "m_Q"),
            positive("gantry_mass", "Mass of the whole gantry with its beam.", "t", "m_g"),
            positive("span", "Distance between the two legs.", "m", "S"),
            positive("wheel_base", "Distance of the castors of one leg in the direction of travel.", "m", "B"),
            positive("hook_height", "Height of the trolley above the floor. The load pulls there.", "m", "h"),
            positive(
                "mass_height",
                "Height of the centre of mass of the gantry. Without it half of h is used.",
                "m",
                "h_g",
                required=False,
            ),
            optional_zero(
                "trolley_distance",
                "Distance of the trolley from the nearer leg while the gantry moves.",
                "m",
                "x",
                "trolley at the leg",
            ),
            optional_zero("slope", "Slope of the floor in the direction of travel.", "percent", "i", "level floor"),
            optional_zero(
                "deceleration",
                "Deceleration when the gantry stops, for example at a sill.",
                "m/s**2",
                "a",
                "steady travel",
            ),
            Param(
                "rolling_resistance",
                "Rolling resistance of the castors, from the maker or a test.",
                unit="1",
                symbol="f",
                default=0.03,
                default_reason="an assumed value for hard castors on a smooth floor",
                hard_min=0.0,
                hard_max=0.3,
            ),
            Param(
                "lift_effect",
                "Extra share of the load from lifting.",
                unit="1",
                symbol="ψ",
                default=0.0,
                default_reason="no extra share",
                hard_min=0.0,
                hard_max=2.0,
            ),
            positive("beam_mass", "Mass of the beam for each metre.", "kg/m", "q"),
            positive("beam_inertia", "Second moment of area of the beam.", "cm**4", "I"),
            positive("beam_modulus", "Section modulus of the beam.", "cm**3", "W"),
            Param(
                "elastic_modulus",
                "Elastic modulus. About 70 GPa for aluminium.",
                unit="GPa",
                symbol="E",
                default=210.0,
                default_reason="steel beam",
                hard_min=1.0,
                hard_max=400.0,
            ),
        ),
        outputs=(
            Output("push_force", "Force to keep the gantry moving up the slope.", "N", "F"),
            Output("tipping_safety", "Holding moment over tipping moment.", "1", "ν"),
            Output("largest_wheel_load", "Largest load on one castor.", "kN", "R"),
            Output("largest_deceleration", "Deceleration at which the gantry tips.", "m/s**2", "a_t"),
            Output("tipping_slope", "Slope at which the gantry tips at rest.", "percent", "i_t"),
            Output("side_pull", "Extra pull at the height h that tips the gantry.", "kN", "H_t"),
            Output("beam_moment", "Largest bending moment of the beam.", "kN*m", "M"),
            Output("beam_stress", "Bending stress of the beam.", "MPa", "σ"),
            Output("beam_deflection", "Sag of the beam with the load in the middle.", "mm", "δ"),
        ),
        formulas=(
            "α = arctan(i/100), G = (m_Q + m_g)·g, L = (m_Q·h + m_g·h_g)·g",
            "F = G·(f·cos α + sin α)",
            "M_h = G·cos α·B/2, M_t = L·(sin α + a/g), ν = M_h/M_t",
            "R = [m_Q·(1 − x/S) + m_g/2]·g·cos α/2 + [m_Q·(1 − x/S)·h + m_g·h_g/2]·g·(sin α + a/g)/B",
            "a_t = g·(M_h/L − sin α), i_t = 100·G·B/(2·L), H_t = (M_h − M_t)/h",
            "M = (1 + ψ)·m_Q·g·S/4 + q·g·S²/8, σ = M/W",
            "δ = m_Q·g·S³/(48·E·I) + 5·q·g·S⁴/(384·E·I)",
        ),
        assumptions=(
            "The gantry moves at a right angle to its beam. All four castors touch the floor.",
            "Load and gantry slow down together. A load that swings can pull up to twice as much.",
            "The beam rests freely on the legs. The gantry is the same on both sides.",
        ),
        limitations=(
            "Many makers do not allow moving the gantry with a load. Follow their manual.",
            "Starting needs more force than steady travel, above all when castors must turn or have stood for long.",
            "The beam can also buckle sideways. That needs its own check, and so do legs and joints.",
            "A castor that hits a cable or a gap stops the gantry at once. Keep the load low and the floor clear.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-7002",
            "mechanical/K-6316",
            "mechanical/K-2501",
        ),
        formula=_formula,
    )
)
