"""mechanical/M-1417 — Hersey number and lubrication regime of a plain bearing."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-1417"
PETROFF = Source(
    title="Friction of an oil film of even thickness (Petroff) and the Hersey number η·n/p",
    license_status="own_derivation",
    note="In a centred bearing the oil is sheared with the surface speed over the radial clearance. Friction force over load is then "
    "2·π²·(η·n/p)·(d/Δd), so the friction of a full film depends only on the Hersey number and the clearance.",
)


def _formula(v, ctx):
    d, speed = v["diameter"], v["speed"] / 60.0
    pressure = v["load"] / (d * v["length"])
    hersey = v["dynamic_viscosity"] * 1e-9 * speed / pressure
    out = {
        "hersey_number": hersey,
        "mean_pressure": pressure,
        "surface_speed": math.pi * d * speed / 1e3,
    }
    if v["diametral_clearance"] is not None:
        loose = d / (v["diametral_clearance"] * 1e-3)
        friction = 2.0 * math.pi**2 * hersey * loose
        out["film_friction"] = friction
        out["friction_torque"] = friction * v["load"] * d / 2e3
        out["friction_power"] = friction * v["load"] * out["surface_speed"]
        out["sommerfeld_number"] = hersey * loose**2
    if v["transition_number"] is not None:
        ratio = hersey / v["transition_number"]
        out["film_reserve"] = ratio
        out["transition_speed"] = v["speed"] / ratio
        out["transition_load"] = v["load"] * ratio
        if ratio < 1.0:
            ctx.warn(
                "mixed_lubrication",
                "The Hersey number is below the transition. The surfaces touch, and friction is higher than that of the oil film.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hersey number and Stribeck transition",
        version="1.0.0",
        summary="Hersey number of a plain bearing, friction of the full oil film and the speed at which mixed friction begins.",
        keywords=(
            "Hersey number",
            "Stribeck curve",
            "lubrication regime",
            "mixed lubrication",
            "Petroff friction",
            "transition speed bearing",
            "Hersey 数",
            "斯特里贝克曲线",
            "润滑状态",
            "混合润滑",
            "过渡转速",
        ),
        inputs=(
            positive("load", "Load on the bearing.", "N", "F"),
            positive("speed", "Speed of the shaft.", "rpm", "n"),
            positive("diameter", "Bearing diameter.", "mm", "d"),
            positive("length", "Bearing length.", "mm", "l"),
            positive("dynamic_viscosity", "Dynamic viscosity of the oil at the film temperature.", "mPa*s", "η"),
            optional("diametral_clearance", "Bore less shaft diameter, for the friction of the film.", "um", "Δ d"),
            optional(
                "transition_number",
                "Hersey number at the lowest friction, from a Stribeck curve measured on a like bearing.",
                None,
                "H_tr",
            ),
        ),
        outputs=(
            Output("hersey_number", "Hersey number.", "1", "H"),
            Output("mean_pressure", "Load over projected area.", "MPa", "p"),
            Output("surface_speed", "Surface speed of the shaft.", "m/s", "v"),
            Output("film_friction", "Friction coefficient of the full film.", "1", "μ"),
            Output("friction_torque", "Friction torque of the full film.", "N*m", "T_f"),
            Output("friction_power", "Friction power of the full film.", "W", "P_f"),
            Output("sommerfeld_number", "Sommerfeld number of this bearing.", "1", "S"),
            Output("film_reserve", "Hersey number over its transition value.", "1", "k_H"),
            Output("transition_speed", "Speed below which mixed friction begins.", "rpm", "n_tr"),
            Output("transition_load", "Load above which mixed friction begins.", "N", "F_tr"),
        ),
        formulas=(
            "p = F/(d·l), H = η·n/p, v = π·d·n (n in turns per second)",
            "μ = 2·π²·H·d/Δd, T_f = μ·F·d/2, P_f = μ·F·v",
            "S = H·(d/Δd)²",
            "k_H = H/H_tr, n_tr = n/k_H, F_tr = F·k_H",
        ),
        assumptions=(
            "The friction of the film is that of a shaft running in the middle of the bearing (light load or high speed).",
            "The transition depends on the Hersey number alone, for the same bearing, finish and oil.",
        ),
        limitations=(
            "There is no general transition number: roughness, clearance and materials move it. Take it from a measurement.",
            "Under heavy load the shaft runs off centre and friction is higher; mechanical/M-3301 solves the film.",
        ),
        sources=(PETROFF,),
        related=("mechanical/M-3301", "mechanical/M-1415", "mechanical/M-3404"),
        formula=_formula,
    )
)
