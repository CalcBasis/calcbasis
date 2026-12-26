"""mechanical/X-3108 — gap under a downcomer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import one_of, own, positive

CALC_ID = "mechanical/X-3108"


GAP = own(
    "Flow through a gap",
    "Derived from continuity and the energy equation, with a discharge coefficient for contraction and friction.",
)
G = 9.80665


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "clearance", "exit_velocity", "head_limit")
    flow, length, cd = v["liquid_flow"] / 3600.0, v["exit_length"] / 1000.0, v["discharge_coefficient"]
    if name == "clearance":
        gap = v["clearance"] / 1000.0
    elif name == "exit_velocity":
        gap = flow / (length * v["exit_velocity"])
    else:
        gap = flow / (length * cd * math.sqrt(2.0 * G * v["head_limit"] / 1000.0))
    velocity = flow / (length * gap)
    out = {
        "gap": 1000.0 * gap,
        "velocity": velocity,
        "head_loss": 1000.0 * velocity**2 / (2.0 * G * cd**2),
        "gap_area": length * gap,
    }
    if v["weir_height"] is not None:
        out["seal"] = v["weir_height"] - 1000.0 * gap
        if out["seal"] <= 0.0:
            ctx.warn("no_seal", "The gap reaches the top of the weir: vapour can pass through the downcomer.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gap under the downcomer of a tray: velocity, head loss and seal",
        version="1.0.0",
        summary=(
            "Velocity of the liquid in the gap under a downcomer, the head that it costs and whether the gap "
            "stays sealed, or the gap for a given velocity or head."
        ),
        keywords=(
            "downcomer clearance",
            "clearance under downcomer velocity",
            "head loss under downcomer apron",
            "downcomer seal",
            "liquid seal of a tray",
            "downcomer apron gap height",
            "降液管底隙高度",
            "底隙流速",
            "降液管底隙",
            "降液管液封",
            "底隙阻力",
            "塔板降液管出口",
        ),
        inputs=(
            positive("liquid_flow", "Liquid that passes this downcomer.", "m**3/h", "L"),
            positive("exit_length", "Length of the gap, for a segment the length of its chord.", "mm", "l_a"),
            positive("clearance", "Height of the gap between downcomer and tray.", "mm", "h_a", required=False),
            positive("exit_velocity", "Velocity wanted in the gap.", "m/s", "u_a", required=False),
            positive("head_limit", "Head of liquid that the gap may cost.", "mm", "h_m", required=False),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the gap: velocity in the gap over the velocity without loss.",
                symbol="C_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive(
                "weir_height",
                "Height of the outlet weir of the tray, or of the inlet weir if there is one.",
                "mm",
                "h_w",
                required=False,
            ),
        ),
        outputs=(
            Output("gap", "Height of the gap.", "mm", "h_g"),
            Output("velocity", "Velocity of the liquid in the gap.", "m/s", "u_g"),
            Output("head_loss", "Head of clear liquid that the gap costs.", "mm", "h_d"),
            Output("gap_area", "Area of the gap.", "m**2", "A_g"),
            Output("seal", "Height of the weir above the lower edge of the downcomer.", "mm", "h_s"),
        ),
        formulas=(
            "A_g = l_a·h_g, u_g = L/A_g",
            "h_g = h_a, or L/(l_a·u_a), or L/[l_a·C_d·√(2·g·h_m)]",
            "h_d = u_g²/(2·g·C_d²)",
            "h_s = h_w − h_g",
        ),
        assumptions=(
            "The liquid leaves over the full length of the gap with an even velocity.",
            "The velocity in the downcomer itself is small against that in the gap.",
        ),
        limitations=(
            (
                "The discharge coefficient decides on the head: take it from the maker or from a test. A rounded edge "
                "has a higher one."
            ),
            (
                "A gap above the weir height lets vapour rise through the downcomer at low load; a very small one "
                "blocks with dirt."
            ),
            "The backup in the downcomer needs the pressure drop of the tray as well: mechanical/S-4003.",
        ),
        sources=(GAP,),
        related=(
            "mechanical/X-3302",
            "mechanical/S-4003",
            "mechanical/S-4004",
        ),
        formula=_formula,
    )
)
