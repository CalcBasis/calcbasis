"""mechanical/X-4001 — liquid hold-up of a packed bed below loading (Billet and Schultes)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._billet import HANDBOOK, holdup, liquid, packing, velocity
from ._common import positive, scope_error

CALC_ID = "mechanical/X-4001"


def _formula(v, ctx):
    rate = velocity(v["liquid_flow"], v["liquid_density"], v["column_diameter"])
    held, reynolds, froude, wetted = holdup(
        rate, v["liquid_density"], v["liquid_viscosity"] / 1000.0, v["packing_area"], v["holdup_constant"]
    )
    if held >= v["void_share"]:
        raise scope_error(CALC_ID, "the liquid fills the whole free volume.", "Take a wider column.")
    if held > 0.5 * v["void_share"]:
        ctx.warn("full", "More than half of the free volume is liquid; the column is close to flooding.")
    out = {
        "liquid_velocity": rate,
        "liquid_load": rate * 3600.0,
        "reynolds": reynolds,
        "froude": froude,
        "wetted_ratio": wetted,
        "holdup": held,
        "free_share": v["void_share"] - held,
    }
    if v["bed_height"] is not None:
        area = math.pi * (v["column_diameter"] / 1000.0) ** 2 / 4.0
        out["liquid_mass"] = held * v["liquid_density"] * v["bed_height"] * area
        out["residence_time"] = held * v["bed_height"] / rate
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Liquid hold-up of a packed bed (Billet and Schultes)",
        version="1.0.0",
        summary=(
            "Liquid that hangs in a random or structured packing below the loading point, from the liquid load "
            "and the properties of the packing: share of the volume, mass in the bed, time to run through."
        ),
        keywords=(
            "liquid holdup packing",
            "Billet Schultes holdup",
            "operating hold-up random packing",
            "residence time packed bed",
            "liquid inventory packed column",
            "填料持液量",
            "持液率",
            "比利特",
            "散堆填料持液",
            "填料层停留时间",
        ),
        inputs=(
            positive("liquid_flow", "Liquid flow.", "kg/h", "m_L"),
            *liquid(),
            positive("column_diameter", "Inside diameter of the column.", "mm", "D"),
            *packing(),
            positive("bed_height", "Height of the packing.", "m", "Z", required=False),
        ),
        outputs=(
            Output("liquid_velocity", "Liquid velocity over the empty column.", "m/s", "u_L"),
            Output("liquid_load", "The same as load.", "m/h", "B"),
            Output("reynolds", "Reynolds number of the liquid.", "1", "Re_L"),
            Output("froude", "Froude number of the liquid.", "1", "Fr_L"),
            Output("wetted_ratio", "Hydraulic over geometric surface.", "1", "r_h"),
            Output("holdup", "Liquid over the volume of the bed.", "1", "h_L"),
            Output("free_share", "Free volume left for the gas.", "1", "ε_G"),
            Output("liquid_mass", "Liquid in the bed.", "kg", "m_B"),
            Output("residence_time", "Mean time of the liquid in the bed.", "s", "τ"),
        ),
        formulas=(
            "u_L = 4·m_L/(π·D²·ρ_L)",
            "Re_L = u_L·ρ_L/(a·μ_L), Fr_L = u_L²·a/g",
            "r_h = C_h·Re_L^0.15·Fr_L^0.1 for Re_L < 5",
            "r_h = 0.85·C_h·Re_L^0.25·Fr_L^0.1 for Re_L ≥ 5",
            "h_L = (12·Fr_L/Re_L)^(1/3)·r_h^(2/3), ε_G = ε − h_L",
            "m_B = h_L·ρ_L·Z·π·D²/4, τ = h_L·Z/u_L",
        ),
        assumptions=(
            "Below the loading point, where the gas does not hold back the liquid.",
            "The liquid is spread evenly.",
        ),
        limitations=(
            "Above the loading point the hold-up is larger; see mechanical/X-4002 for that limit.",
            "The constant C_h belongs to the shape, size and material of the packing. It is not included here.",
            "The liquid that stays in the bed after the flow stops is not separated.",
        ),
        sources=(HANDBOOK,),
        related=(
            "mechanical/S-4110",
            "mechanical/X-4002",
            "mechanical/X-4003",
            "mechanical/S-4106",
        ),
        formula=_formula,
    )
)
