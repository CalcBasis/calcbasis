"""mechanical/M-2209 — taper key driven between shaft and hub."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._press_fit import friction
from ._strength import optional

CALC_ID = "mechanical/M-2209"
WEDGE = Source(
    title="Taper key as a wedge between shaft and hub",
    license_status="own_derivation",
    note="Driven in, the key presses on shaft and hub with the force N; the hub then presses on the opposite side of the shaft with N as well. Friction "
    "at both places gives the torque μ·N·d. Under torque the pressure moves to one edge of the key: at most, when it falls in a line to zero at the "
    "other edge, the force acts b/6 beside the middle and adds N·b/6.",
)


def _formula(v, ctx):
    d, b, long, mu = v["shaft_diameter"], v["key_width"], v["key_length"], v["friction"]
    if b >= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a key {b:g} mm wide does not fit on a shaft of {d:g} mm.",
            hint="Taper keys are about a quarter as wide as the shaft.",
        )
    slope = 1.0 / v["taper"]
    rho = math.atan(mu)
    grip = math.tan(math.atan(slope) + rho) + mu
    arm = mu * d + b / 6.0
    if exactly_one(CALC_ID, v, "driving_force", "torque", "allowable_pressure") == "driving_force":
        normal = v["driving_force"] * 1e3 / grip
    elif v["torque"] is not None:
        normal = v["safety"] * v["torque"] * 1e3 / arm
    else:
        # the edge pressure is twice the mean one
        normal = v["allowable_pressure"] * b * long / 2.0
    loosen = mu - math.tan(math.atan(slope) - rho)
    if loosen <= 0.0:
        ctx.warn("not_self_locking", "The key slides back by itself. Use a smaller taper or a dry fit.")
    out = {
        "key_force": normal / 1e3,
        "driving_force_result": normal * grip / 1e3,
        "slipping_torque": normal * arm / 1e3,
        "friction_torque": normal * mu * d / 1e3,
        "mean_pressure": normal / (b * long),
        "edge_pressure": 2.0 * normal / (b * long),
        "release_force": max(loosen, 0.0) * normal / 1e3,
        "axial_capacity": 2.0 * mu * normal / 1e3,
        "height_change": slope * v["drive_in"] if v["drive_in"] is not None else None,
    }
    if v["yield_strength"] is not None:
        out["pressure_share"] = 100.0 * out["edge_pressure"] / v["yield_strength"]
        if out["edge_pressure"] > v["yield_strength"] * (1.0 + 1e-9):
            ctx.warn("key_yields", "The edge of the key is pressed above the yield strength of the weakest part.")
    return {name: value for name, value in out.items() if value is not None}


register(
    Calculation(
        id=CALC_ID,
        name="Taper key: driving force and torque",
        version="1.0.0",
        summary="Torque and axial force that a taper key holds by friction, the force to drive it in and to knock it out, and the pressure on its faces.",
        keywords=(
            "taper key",
            "tapered key",
            "gib-head key",
            "wedge key",
            "key driving force",
            "taper key torque",
            "楔键",
            "钩头楔键",
            "楔键连接",
            "打入力",
            "楔键传递转矩",
        ),
        inputs=(
            positive("shaft_diameter", "Diameter of the shaft.", "mm", "d"),
            positive("key_width", "Width of the key.", "mm", "b"),
            positive("key_length", "Length over which the key presses.", "mm", "l"),
            friction("friction", "Friction coefficient on all faces.", "μ", required=True),
            Param(
                "taper",
                "Taper of the key as the x of 1:x.",
                unit="1",
                symbol="x",
                default=100.0,
                default_reason="usual taper of keys, 1:100",
                hard_min=5.0,
            ),
            optional("driving_force", "Force that drives the key in.", "kN", "F_e"),
            optional("torque", "Torque to hold, to find the driving force.", "N*m", "T"),
            optional("allowable_pressure", "Allowable pressure at the edge, to find the torque.", "MPa", "p_zul"),
            positive(
                "safety", "Safety against slipping for a given torque.", None, "S", default=1.0, default_reason="none"
            ),
            optional("drive_in", "Travel of the key after it touches.", "mm", "s"),
            optional("yield_strength", "Yield strength of the weakest of key, shaft and hub.", "MPa", "R_e"),
        ),
        outputs=(
            Output("slipping_torque", "Torque at which the hub slips.", "N*m", "T_R"),
            Output("driving_force_result", "Force that drives the key in.", "kN", "F_i"),
            Output("release_force", "Force that knocks the key out.", "kN", "F_o"),
            Output("edge_pressure", "Largest pressure at the edge under full torque.", "MPa", "p_max"),
            Output("mean_pressure", "Mean pressure on the key.", "MPa", "p"),
            Output("key_force", "Force between key and shaft.", "kN", "N"),
            Output("friction_torque", "Part of the torque from friction alone.", "N*m", "T_f"),
            Output("axial_capacity", "Axial force that the hub holds without torque.", "kN", "F_a"),
            Output("height_change", "How much the key wedges the parts apart.", "mm", "Δ h"),
            Output("pressure_share", "Edge pressure over the yield strength.", "percent", "U"),
        ),
        formulas=(
            "N = F_i/[tan(arctan(1/x) + arctan μ) + μ]",
            "T_R = N·(μ·d + b/6), T_f = μ·N·d, F_a = 2·μ·N",
            "p = N/(b·l), p_max = 2·p",
            "F_o = N·[μ − tan(arctan(1/x) − arctan μ)]",
            "Δh = s/x, N = S·T/(μ·d + b/6) for a given torque",
        ),
        assumptions=(
            "The hub touches the shaft on the side opposite to the key.",
            "The key carries on its top and bottom faces only, not on its sides.",
        ),
        limitations=(
            "The driving force of a hammer blow is hard to know; judge the result as an order of magnitude.",
            "Tangent keys, which press on their narrow sides, are not covered.",
            "Bursting of the hub is not checked.",
        ),
        sources=(WEDGE,),
        related=("mechanical/M-2205", "mechanical/M-2413", "mechanical/M-2414"),
        formula=_formula,
    )
)
