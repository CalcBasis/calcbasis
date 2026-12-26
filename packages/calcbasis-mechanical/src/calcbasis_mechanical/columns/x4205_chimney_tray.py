"""mechanical/X-4205 — chimney tray for collecting liquid."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/X-4205"


RISERS = own(
    "Velocity head in the risers and volume between them",
    "Areas of circles, velocity head with a loss coefficient and the volume of the liquid between the risers.",
)


def _formula(v, ctx):
    big, small = v["column_diameter"] / 1000.0, v["riser_diameter"] / 1000.0
    number = math.ceil(v["riser_share"] * (big / small) ** 2 - 1e-9)
    if number > 100000:
        raise scope_error(CALC_ID, "more than 100,000 risers would be needed.", "Take larger risers.")
    risers = number * math.pi / 4.0 * small**2
    free = math.pi / 4.0 * big**2 - risers
    if free <= 0.3 * math.pi / 4.0 * big**2 * (1.0 - 1e-9):
        raise scope_error(CALC_ID, "whole risers would cover more than 70 % of the tray.", "Take smaller risers.")
    speed = v["gas_flow"] / 3600.0 / risers
    flow, top = v["liquid_flow"] / 3600.0, v["riser_height"] / 1000.0
    level = flow * v["residence_time"] / free
    if level > 0.8 * top:
        ctx.warn("level", "The liquid comes close to the top of the risers and may run down through them.")
    return {
        "risers": number,
        "riser_velocity": speed,
        "pressure_loss": v["loss_coefficient"] * v["gas_density"] * speed**2 / 2.0,
        "hat_gap": 250.0 * small,
        "liquid_level": 1000.0 * level,
        "level_share": level / top,
        "longest_time": top * free / flow,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Chimney tray: number of risers, pressure loss and liquid held",
        version="1.0.0",
        summary=(
            "Number and velocity of the risers of a collector tray, its pressure loss, the gap below the hats and "
            "the liquid level for a wanted residence time."
        ),
        keywords=(
            "chimney tray design",
            "liquid collector tray",
            "riser area chimney tray",
            "collector pressure drop packed column",
            "集液盘 升气管",
            "升气管 面积",
            "集液盘 压降",
            "填料塔 集液器",
        ),
        inputs=(
            positive("column_diameter", "Inside diameter of the column.", "mm", "D"),
            positive("riser_diameter", "Inside diameter of a riser.", "mm", "d_r"),
            Param(
                "riser_share",
                "Riser area over column area.",
                symbol="r_A",
                default=0.25,
                default_reason="a value to start with",
                hard_min=0.01,
                hard_max=0.7,
            ),
            positive("gas_flow", "Gas flow at the state in the column.", "m**3/h", "Q_G"),
            positive("gas_density", "Density of the gas.", "kg/m**3", "ρ_G"),
            positive(
                "loss_coefficient",
                "Loss coefficient of riser and hat, based on the velocity in the riser.",
                "1",
                "ζ",
                default=2.5,
                default_reason="sharp inlet, turn below the hat and outlet, estimated",
                hard_max=100.0,
            ),
            positive("liquid_flow", "Liquid collected.", "m**3/h", "Q_L"),
            positive(
                "residence_time",
                "Time that the liquid shall stay on the tray.",
                "s",
                "τ",
                default=60.0,
                default_reason="a value to start with",
            ),
            positive("riser_height", "Height of the risers above the tray.", "mm", "h_r"),
        ),
        outputs=(
            Output("risers", "Number of risers.", "1", "n_r"),
            Output("riser_velocity", "Gas velocity in the risers.", "m/s", "u_r"),
            Output("pressure_loss", "Pressure loss of the gas.", "Pa", "Δp"),
            Output("hat_gap", "Gap between riser and hat with the same area as the riser.", "mm", "h_g"),
            Output("liquid_level", "Liquid level for the wanted time.", "mm", "h_L"),
            Output("level_share", "Liquid level over riser height.", "1", "r_L"),
            Output("longest_time", "Time with the liquid at the top of the risers.", "s", "τ_m"),
        ),
        formulas=(
            "n_r = r_A·D²/d_r², rounded up",
            "u_r = 4·Q_G/(n_r·π·d_r²)",
            "Δp = ζ·ρ_G·u_r²/2",
            "h_g = d_r/4",
            "A_L = π/4·(D² − n_r·d_r²), h_L = Q_L·τ/A_L",
            "r_L = h_L/h_r, τ_m = h_r·A_L/Q_L",
        ),
        assumptions=(
            "Round risers with thin walls that share the gas evenly.",
            "The liquid covers the whole tray between the risers.",
        ),
        limitations=(
            ("Leave room between liquid and riser top for waves and for the slope of the liquid towards the outlet."),
            "The loss coefficient decides the result: take that of the maker.",
            "A total draw needs welded or sealed joints.",
        ),
        sources=(RISERS,),
        related=(
            "mechanical/S-4109",
            "mechanical/X-4010",
            "mechanical/X-4011",
        ),
        formula=_formula,
    )
)
