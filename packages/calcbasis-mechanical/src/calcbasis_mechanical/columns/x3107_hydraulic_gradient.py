"""mechanical/X-3107 — hydraulic gradient on a tray."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-3107"


BALANCE = own(
    "Level drop and share of the vapour",
    "Friction of the froth against its weight, then equal pressure loss through all holes along the flow path.",
)
GRAVITY = 9.80665


def _formula(v, ctx):
    names = ("liquid_flow", "flow_path", "flow_width", "froth_height", "friction_factor")
    given = [v[name] is not None for name in names]
    if v["gradient"] is not None and any(given):
        raise value_error(CALC_ID, "give the gradient or the data to work it out, not both.", "Leave one out.")
    if v["gradient"] is None and not all(given):
        raise value_error(
            CALC_ID,
            "the gradient is missing.",
            "Give it, or the liquid flow, path, width, froth height and friction factor.",
        )
    head = v["clear_liquid"] / 1000.0
    if v["gradient"] is not None:
        drop = v["gradient"] / 1000.0
    else:
        wide, froth = v["flow_width"], v["froth_height"] / 1000.0
        if froth < head:
            raise value_error(CALC_ID, "the froth cannot be lower than its clear liquid.", "Check both heights.")
        speed = v["liquid_flow"] / 3600.0 / (wide * head)
        radius = wide * froth / (wide + 2.0 * froth)
        drop = v["friction_factor"] * speed**2 * v["flow_path"] / (GRAVITY * radius)
    if drop >= 2.0 * head:
        raise scope_error(CALC_ID, "the level would fall to the tray before the weir.", "The liquid load is too high.")
    slope = v["liquid_density"] * GRAVITY * drop / v["dry_loss"]

    # p: loss left for the holes in the middle of the path over the dry loss
    def mean(p: float) -> float:
        low, high = max(0.0, p - 0.5 * slope), max(0.0, p + 0.5 * slope)
        return (high**1.5 - low**1.5) * 2.0 / (3.0 * slope)

    middle = 1.0 if slope < 1e-6 else bisect(lambda p: mean(p) - 1.0, -0.5 * slope, 2.0 + 0.5 * slope)
    inlet = math.sqrt(max(0.0, middle - 0.5 * slope))
    idle = max(0.0, 0.5 - middle / slope) if slope >= 1e-6 else 0.0
    if idle > 0.0:
        ctx.warn("idle_holes", "The holes at the inlet pass no vapour: the liquid weeps through them.")
    elif inlet < 0.8:
        ctx.warn(
            "uneven_vapor", "At the inlet the vapour is more than 20 % slower than the mean: check for weeping there."
        )
    return {
        "level_drop": 1000.0 * drop,
        "inlet_velocity": inlet,
        "outlet_velocity": math.sqrt(middle + 0.5 * slope),
        "idle_share": 100.0 * idle,
        "tray_loss": middle * v["dry_loss"] + v["liquid_density"] * GRAVITY * head,
        "gradient_ratio": slope,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Liquid gradient on a tray and the uneven vapour flow that it causes",
        version="1.0.0",
        summary=(
            "Fall of the liquid level from inlet to outlet of a tray, and the vapour velocity through the holes "
            "at both ends that follows because all holes see the same pressure loss."
        ),
        keywords=(
            "hydraulic gradient tray",
            "liquid gradient sieve tray",
            "vapour maldistribution tray",
            "bubble cap gradient",
            "液面落差",
            "塔板 液面落差",
            "气体分布不均 塔板",
            "液面梯度",
            "塔板 水力坡度",
        ),
        inputs=(
            positive("clear_liquid", "Clear liquid on the tray, mean value.", "mm", "h_L"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            positive("dry_loss", "Pressure loss of the dry tray at the mean vapour velocity.", "Pa", "Δp_d"),
            Param(
                "gradient",
                "Fall of the level from inlet to outlet, as clear liquid, if it is known.",
                unit="mm",
                symbol="Δ_G",
                hard_min=0.0,
                required=False,
            ),
            positive("liquid_flow", "Liquid flow over the tray.", "m**3/h", "Q_l", required=False),
            positive("flow_path", "Length of the flow path between inlet and weir.", "m", "z_L", required=False),
            positive("flow_width", "Mean width of the flow.", "m", "b", required=False),
            positive("froth_height", "Height of the froth.", "mm", "h_F", required=False),
            positive(
                "friction_factor",
                "Friction factor of the froth on the tray, for the equation given here.",
                "1",
                "f",
                required=False,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("level_drop", "Fall of the liquid level.", "mm", "Δ_h"),
            Output(
                "inlet_velocity", "Vapour velocity through the holes at the liquid inlet over the mean.", "1", "r_1"
            ),
            Output("outlet_velocity", "Vapour velocity through the holes at the weir over the mean.", "1", "r_2"),
            Output("idle_share", "Part of the flow path whose holes pass no vapour.", "%", "s_0"),
            Output("tray_loss", "Pressure loss of the tray with its liquid.", "Pa", "Δp_T"),
            Output("gradient_ratio", "Level drop as pressure over the dry loss.", "1", "r_G"),
        ),
        formulas=(
            "u = Q_l/(b·h_L), R_h = b·h_F/(b + 2·h_F), Δ_h = f·u²·z_L/(g·R_h)",
            "h(s) = h_L + Δ_h·(1/2 − s), s from 0 at the inlet to 1 at the weir",
            "v(s) = √{[Δp_T − ρ_l·g·h(s)]/Δp_d}, 0 where the liquid weighs more",
            "∫₀¹ v(s) ds = 1 gives Δp_T",
            "r_1 = v(0), r_2 = v(1), r_G = ρ_l·g·Δ_h/Δp_d",
        ),
        assumptions=(
            "The level falls in a straight line. The pressure is the same everywhere above and below the tray.",
            "The dry loss grows with the square of the velocity. The pressure to form bubbles is left out.",
        ),
        limitations=(
            (
                "On sieve trays the gradient is mostly small; it matters on wide trays, with much liquid and with "
                "bubble caps."
            ),
            (
                "The friction factor of a froth is far above that of clear water. Take it from tests on the same kind "
                "of tray, together with the same equation."
            ),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/S-4004",
            "mechanical/S-4005",
            "mechanical/X-3103",
            "mechanical/X-3304",
        ),
        formula=_formula,
    )
)
