"""mechanical/S-2302 — knock-out drum in front of a compressor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GAS_DENSITY, GAS_FLOW, LIQUID_DENSITY, LIQUIDS_GUIDE, liquid_heavier, positive, upright_diameter
from .s7005_pulsation_bottle import allowed_pulsation

CALC_ID = "mechanical/S-2302"


def _formula(v, ctx):
    rl, rg = v["liquid_density"], v["gas_density"]
    liquid_heavier(CALC_ID, rl, rg)
    gauge = v["pressure"] - 1.01325
    out = {}
    steady = v["gas_flow"] / 3600.0
    swing = 0.0
    if v["speed"] is not None:
        if v["pipe_diameter"] is None or v["sound_speed"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: pipe_diameter and sound_speed are needed with the speed of the compressor.",
                hint="They give the pulsation in the inlet pipe. Leave out speed for a steady flow.",
            )
        if v["pressure"] < 3.5:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pulsation limit is used from 3.5 bar absolute on. No result is returned.",
                hint="Leave out speed and enter the greatest gas flow from a pulsation study.",
            )
        share = allowed_pulsation(v["pressure"], v["pipe_diameter"], v["speed"] / 60.0, v["sound_speed"])
        velocity = share / 100.0 * v["pressure"] * 1e5 / (2.0 * rg * v["sound_speed"])
        swing = velocity * math.pi * (v["pipe_diameter"] / 1000.0) ** 2 / 4.0
        out["pulsation"] = share
        out["pulsation_velocity"] = velocity
    greatest = steady + swing
    if gauge < 0.0:
        k = 0.06
    elif gauge <= 7.0:
        k = 0.075
    else:
        k = 0.7 * (0.107 - 0.0004 * (gauge - 7.0))
    mesh = v["internals"] == "mesh_pad"
    k = k if mesh else 0.5 * k
    allowed = k * math.sqrt((rl - rg) / rg)
    least = upright_diameter(greatest, allowed)
    d = least if v["diameter"] is None else v["diameter"] / 1000.0
    area = math.pi * d**2 / 4.0
    minute = v["liquid_flow"] / 60.0
    held = 15.0 * minute
    if v["slug_volume"] is not None:
        held = max(held, 5.0 * minute + v["slug_volume"])
    top = max(d, 1.5) if mesh else max(1.5 * d, 2.0)
    bottom = (held + 5.0 * minute) / area
    out |= {
        "greatest_gas_flow": greatest * 3600.0,
        "k_value": k,
        "allowed_velocity": allowed,
        "least_diameter": least * 1000.0,
        "velocity_use": greatest / area / allowed,
        "alarm_volume": held,
        "trip_volume": held + 5.0 * minute,
        "liquid_height": bottom * 1000.0,
        "top_height": top * 1000.0,
        "height": (bottom + top) * 1000.0,
    }
    if out["velocity_use"] > 1.0 + 1e-9:
        ctx.warn("too_narrow", "The gas is faster than allowed and carries droplets to the compressor.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Knock-out drum in front of a compressor",
        version="1.0.0",
        summary=(
            "Diameter and height of an upright suction or interstage drum of a reciprocating compressor. The gas "
            "flow is raised by the pulsation in the inlet pipe, and the liquid space holds 15 minutes of liquid, "
            "or a slug."
        ),
        keywords=(
            "compressor suction drum",
            "suction scrubber",
            "interstage knock-out drum",
            "compressor knockout drum sizing",
            "reciprocating compressor scrubber",
            "liquid slug compressor",
            "压缩机入口分液罐",
            "级间分液罐",
            "吸入罐",
            "气液分离罐",
            "压缩机带液",
        ),
        inputs=(
            GAS_FLOW,
            GAS_DENSITY,
            LIQUID_DENSITY,
            positive("pressure", "Highest working pressure, absolute.", "bar", "p", hard_max=106.0),
            positive("liquid_flow", "Largest liquid flow that is expected.", "m**3/h", "Q_l"),
            Param(
                "internals",
                "mesh_pad: horizontal mesh pad under the gas outlet. none: empty drum.",
                kind="choice",
                choices=("mesh_pad", "none"),
                required=False,
                default="mesh_pad",
                default_reason="usual in front of a compressor",
            ),
            positive("slug_volume", "Volume of a liquid slug that may arrive.", "m**3", "V_g", required=False),
            positive(
                "diameter",
                "Inside diameter of an existing or chosen drum. Without it the least diameter is used.",
                "mm",
                "D",
                required=False,
            ),
            positive(
                "speed",
                "Speed of the reciprocating compressor, for the pulsation; with variable speed the lowest. Leave it out for a steady flow.",
                "rpm",
                "N",
                required=False,
            ),
            positive("pipe_diameter", "Inside diameter of the inlet pipe of the drum.", "mm", "d_i", required=False),
            positive("sound_speed", "Speed of sound in the gas.", "m/s", "c", required=False),
        ),
        outputs=(
            Output("pulsation", "Allowed peak-to-peak pulsation in per cent of the pressure.", "percent", "P_1"),
            Output("pulsation_velocity", "Velocity in the inlet pipe that the pulsation adds.", "m/s", "v_p"),
            Output("greatest_gas_flow", "Gas flow with the pulsation.", "m**3/h", "Q_m"),
            Output("k_value", "K value.", "m/s", "K"),
            Output("allowed_velocity", "Allowed gas velocity in the drum.", "m/s", "v_a"),
            Output("least_diameter", "Least inside diameter.", "mm", "D_m"),
            Output("velocity_use", "Gas velocity in the drum over the allowed one.", "1", "x_v"),
            Output("alarm_volume", "Liquid up to the high alarm.", "m**3", "V_h"),
            Output("trip_volume", "Liquid up to the high trip.", "m**3", "V_t"),
            Output("liquid_height", "Height of this liquid, without the bottom head.", "mm", "H_l"),
            Output("top_height", "Height from the high trip to the upper seam.", "mm", "H_t"),
            Output("height", "Height between the seams.", "mm", "H"),
        ),
        formulas=(
            "P_1 = 400·(c/350)^0.5/(p·d_i·N/60)^0.5",
            "v_p = P_1·p/(2·ρ_g·c), Q_m = Q_g + v_p·π·d_i²/4",
            "K = 0.075 m/s (0 … 7 bar gauge), 0.7·[0.107 − 0.0004·(p_g − 7)] (above), 0.06 (vacuum); half without a pad",
            "v_a = K·[(ρ_l − ρ_g)/ρ_g]^0.5",
            "D_m = [4·Q_m/(π·v_a)]^0.5, x_v = 4·Q_m/(π·D²·v_a)",
            "V_h = max(15 min·Q_l, 5 min·Q_l + V_g), V_t = V_h + 5 min·Q_l",
            "H_l = 4·V_t/(π·D²)",
            "H_t = max(D, 1.5 m) (pad), max(1.5·D, 2 m) (none), H = H_l + H_t",
        ),
        assumptions=(
            (
                "The pulsation is just as large as API 618 allows, because no study is at hand. Peak and speed of "
                "sound give its velocity, p/(2·ρ·c)."
            ),
            ("The liquid in the bottom head is a reserve."),
        ),
        limitations=(
            (
                "The drum needs a second look if a pulsation study gives another greatest flow, or if the inlet "
                "pipe is in resonance."
            ),
            ("Above 105 bar gauge the guide asks for a specialist, and the calculation stops there."),
            ("The inlet nozzle is sized with mechanical/S-1201 or S-1202 for the greatest flow."),
        ),
        sources=(LIQUIDS_GUIDE,),
        related=(
            "mechanical/S-2001",
            "mechanical/S-2002",
            "mechanical/S-7005",
            "mechanical/S-1201",
        ),
        formula=_formula,
    )
)
