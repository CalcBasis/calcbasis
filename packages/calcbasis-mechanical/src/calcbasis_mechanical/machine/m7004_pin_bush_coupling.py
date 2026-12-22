"""mechanical/M-7004 — pin and bush coupling."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._coupling import COUPLING, TORQUE
from ._drive import positive

CALC_ID = "mechanical/M-7004"


def _formula(v, ctx):
    circle, count, pin, bush, gap = (v[k] for k in ("pin_circle", "pins", "pin_diameter", "bush_length", "gap"))
    if count * pin >= math.pi * circle:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {count} pins of {pin:g} mm do not fit on a circle of {circle:g} mm.",
            hint="Use fewer or thinner pins or a larger pin circle.",
        )
    force = 2000.0 * v["torque"] / (count * v["load_share"] * circle)
    lever = gap + bush / 2.0
    out = {
        "pin_force": force,
        "bush_pressure": force / (pin * bush),
        "bending_moment": force * lever / 1000.0,
        "bending_stress": 32.0 * force * lever / (math.pi * pin**3),
        "shear_stress": 4.0 * force / (math.pi * pin**2),
    }
    limits = []
    if v["allowable_pressure"] is not None:
        out["pressure_utilization"] = out["bush_pressure"] / v["allowable_pressure"]
        limits.append(v["torque"] / out["pressure_utilization"])
    if v["allowable_bending"] is not None:
        out["bending_utilization"] = out["bending_stress"] / v["allowable_bending"]
        limits.append(v["torque"] / out["bending_utilization"])
    if limits:
        out["torque_capacity"] = min(limits)
        if out["torque_capacity"] < v["torque"] * (1.0 - 1e-9):
            ctx.warn("overloaded", "A pin or a bush is loaded above its allowable value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pin and bush coupling",
        version="1.0.0",
        summary="Pressure on the rubber bushes and bending stress of the pins of a flexible pin and bush coupling, with the "
        "torque that it can carry.",
        keywords=(
            "pin and bush coupling",
            "bushed pin coupling",
            "flexible flange coupling",
            "rubber bush pressure",
            "弹性套柱销联轴器",
            "柱销弯曲",
            "弹性套比压",
        ),
        inputs=(
            TORQUE,
            positive("pin_circle", "Diameter of the circle through the pins.", "mm", "D_1"),
            Param("pins", "Number of pins.", symbol="z", whole=True, hard_min=1),
            positive("pin_diameter", "Diameter of the pin inside the bush.", "mm", "d"),
            positive("bush_length", "Length of the bush on the pin.", "mm", "s"),
            Param(
                "gap",
                "Distance from the clamped end of the pin to the start of the bush.",
                unit="mm",
                symbol="c",
                default=0.0,
                default_reason="the bush starts at the clamped end",
                hard_min=0.0,
            ),
            Param(
                "load_share",
                "Share of the pins that carry load, 1 if all do.",
                symbol="ξ",
                default=1.0,
                default_reason="soft bushes even out the load",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("allowable_pressure", "Allowable pressure of the bush.", "MPa", "p_zul", required=False),
            positive("allowable_bending", "Allowable bending stress of the pin.", "MPa", "σ_zul", required=False),
        ),
        outputs=(
            Output("bush_pressure", "Pressure between bush and pin.", "MPa", "p"),
            Output("bending_stress", "Bending stress at the clamped end of the pin.", "MPa", "σ_b"),
            Output("shear_stress", "Mean shear stress in the pin.", "MPa", "τ"),
            Output("pin_force", "Force on one pin.", "N", "F"),
            Output("bending_moment", "Bending moment at the clamped end.", "N*m", "M_b"),
            Output("pressure_utilization", "Pressure over allowable pressure.", "1", "u_p"),
            Output("bending_utilization", "Bending stress over allowable stress.", "1", "u_b"),
            Output("torque_capacity", "Torque at which the first allowable value is reached.", "N*m", "T_zul"),
        ),
        formulas=(
            "F = 2·T/(z·ξ·D_1)",
            "p = F/(d·s)",
            "M_b = F·(c + s/2), σ_b = 32·M_b/(π·d³), τ = 4·F/(π·d²)",
            "u_p = p/p_zul, u_b = σ_b/σ_zul, T_zul = T/max(u_p, u_b)",
        ),
        assumptions=(
            "Each pin is clamped in one half and the bush presses on it evenly over its length.",
            "The torque already holds the service factor, see mechanical/M-7001.",
        ),
        limitations=(
            "Bushes age and wear. The allowable pressure depends on the rubber; take it from the maker or your design rules.",
            "Forces from misaligned shafts are not included.",
        ),
        sources=(COUPLING,),
        related=("mechanical/M-7001", "mechanical/M-7009", "mechanical/B-706"),
        formula=_formula,
    )
)
