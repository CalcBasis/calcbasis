"""mechanical/X-4003 — dry and wet pressure loss of a packing (Billet and Schultes)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._billet import HANDBOOK, gas, holdup, liquid, packing, velocity
from ._common import positive, scope_error

CALC_ID = "mechanical/X-4003"


def _formula(v, ctx):
    a, void, rho = v["packing_area"], v["void_share"], v["gas_density"]
    up = velocity(v["gas_flow"], rho, v["column_diameter"])
    size = 6.0 * (1.0 - void) / a
    wall = 1.0 / (1.0 + 2.0 / 3.0 * size / ((1.0 - void) * v["column_diameter"] / 1000.0))
    reynolds = up * size * rho * wall / ((1.0 - void) * v["gas_viscosity"] / 1000.0)
    resistance = v["pressure_constant"] * (64.0 / reynolds + 1.8 / reynolds**0.08)
    dry = resistance * a / void**3 * rho * up**2 / 2.0 / wall
    held, ratio = 0.0, 1.0
    if v["liquid_flow"] > 0.0:
        down = velocity(v["liquid_flow"], v["liquid_density"], v["column_diameter"])
        held, _, froude, _ = holdup(down, v["liquid_density"], v["liquid_viscosity"] / 1000.0, a, v["holdup_constant"])
        power = 13300.0 * math.sqrt(froude) / a**1.5
        if held >= 0.8 * void or power > 5.0:
            raise scope_error(CALC_ID, "the liquid load is far beyond this method.", "Take a wider column.")
        ratio = (void / (void - held)) ** 1.5 * math.exp(power)
    if wall < 0.8:
        ctx.warn("wall", "The wall adds more than a fifth: the packing is coarse for this column.")
    out = {
        "gas_velocity": up,
        "f_factor": up * math.sqrt(rho),
        "particle_size": size * 1000.0,
        "wall_factor": wall,
        "reynolds": reynolds,
        "resistance": resistance,
        "dry_pressure_drop": dry,
        "holdup": held,
        "wet_ratio": ratio,
        "pressure_drop": dry * ratio,
    }
    if v["bed_height"] is not None:
        out["bed_pressure_drop"] = dry * ratio * v["bed_height"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure loss of a dry and wet packing with wall effect (Billet and Schultes)",
        version="1.0.0",
        summary=(
            "Pressure loss of a random or structured packing per metre, dry and with liquid below the loading "
            "point, with the influence of the wall in narrow columns and the hold-up of the liquid."
        ),
        keywords=(
            "packing pressure drop",
            "dry pressure drop packing",
            "Billet Schultes pressure drop",
            "wall effect packed column",
            "wetted packing pressure loss",
            "填料压降",
            "干填料压降",
            "湿填料压降",
            "壁效应",
            "填料层压降",
        ),
        inputs=(
            positive("gas_flow", "Gas flow.", "kg/h", "m_V"),
            Param("liquid_flow", "Liquid flow; 0 for the dry packing.", unit="kg/h", symbol="m_L", hard_min=0.0),
            *gas(),
            *liquid(),
            positive("column_diameter", "Inside diameter of the column.", "mm", "D"),
            *packing(),
            positive("pressure_constant", "Constant of the packing for the pressure loss.", "1", "C_P", hard_max=10.0),
            positive("bed_height", "Height of the packing.", "m", "Z", required=False),
        ),
        outputs=(
            Output("gas_velocity", "Gas velocity over the empty column.", "m/s", "u_V"),
            Output("f_factor", "F-factor of the gas.", "kg**0.5/(m**0.5*s)", "F_s"),
            Output("particle_size", "Equivalent size of the packing.", "mm", "d_P"),
            Output("wall_factor", "Wall factor.", "1", "K_W"),
            Output("reynolds", "Reynolds number of the gas.", "1", "Re_V"),
            Output("resistance", "Resistance number of the dry packing.", "1", "ψ_0"),
            Output("dry_pressure_drop", "Pressure loss of the dry packing per metre.", "Pa/m", "p_d"),
            Output("holdup", "Liquid over the volume of the bed.", "1", "h_L"),
            Output("wet_ratio", "Wet over dry pressure loss.", "1", "r_w"),
            Output("pressure_drop", "Pressure loss with liquid per metre.", "Pa/m", "p_w"),
            Output("bed_pressure_drop", "Pressure loss of the bed.", "kPa", "p_b"),
        ),
        formulas=(
            "d_P = 6·(1 − ε)/a",
            "1/K_W = 1 + (2/3)·d_P/[(1 − ε)·D]",
            "Re_V = u_V·d_P·ρ_V·K_W/[(1 − ε)·μ_V]",
            "ψ_0 = C_P·(64/Re_V + 1.8/Re_V^0.08)",
            "p_d = ψ_0·(a/ε³)·(ρ_V·u_V²/2)/K_W",
            "r_w = [ε/(ε − h_L)]^1.5·exp(13300·Fr_L^0.5/a^1.5)",
            "p_w = r_w·p_d, p_b = p_w·Z",
        ),
        assumptions=(
            "Below the loading point, where the hold-up does not depend on the gas.",
            "h_L and Fr_L as in mechanical/X-4001.",
        ),
        limitations=(
            "Above the loading point the loss rises much faster; check it with mechanical/X-4002.",
            (
                "The constants C_h and C_P belong to the shape, size and material of the packing. They are not "
                "included here."
            ),
            ("Supports, distributors and the static head of the gas are not included; mechanical/X-3110 adds them up."),
        ),
        sources=(HANDBOOK,),
        related=(
            "mechanical/S-4102",
            "mechanical/S-4103",
            "mechanical/S-4110",
            "mechanical/X-4001",
            "mechanical/X-4002",
            "mechanical/X-3110",
        ),
        formula=_formula,
    )
)
