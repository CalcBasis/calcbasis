"""mechanical/U-7104 — wetting efficiency of a trickle bed."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._bubbles import GRAVITY
from ._common import nonnegative
from ._trickle import LIQUID_DATA, LIQUID_FLUX, PARTICLE, SIZING, VOID, WETTING, Trickle

CALC_ID = "mechanical/U-7104"


def _formula(v, ctx):
    bed = Trickle(v)
    psi = 1.0 + 1000.0 * v["pressure_gradient"] / (bed.density * GRAVITY)
    share = 1.104 * bed.bed_reynolds ** (1.0 / 3.0) * (psi / bed.bed_galilei) ** (1.0 / 9.0)
    needed = bed.flux * (v["wanted_wetting"] / share) ** 3
    if share < 0.6:
        ctx.warn("poor_wetting", "Much of the catalyst stays dry: raise the liquid flow or dilute the bed with fines.")
    return {
        "wetting": min(1.0, share),
        "needed_flux": needed,
        "needed_velocity": 1000.0 * needed / bed.density,
        "bed_reynolds": bed.bed_reynolds,
        "bed_galilei": bed.bed_galilei,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wetting of the catalyst in a trickle bed",
        version="1.0.0",
        summary=(
            "Share of the outer catalyst surface that is covered by flowing liquid in a trickle bed, by Al-Dahhan "
            "and Dudukovic, and the liquid flow that is needed for a wanted share."
        ),
        keywords=(
            "wetting efficiency",
            "external contacting efficiency",
            "Al-Dahhan Dudukovic",
            "partial wetting catalyst",
            "liquid flow for full wetting",
            "trickle bed",
            "润湿效率",
            "滴流床润湿",
            "催化剂部分润湿",
            "外表面润湿",
            "最小液体流量",
            "涓流床",
        ),
        inputs=(
            PARTICLE,
            VOID,
            LIQUID_FLUX,
            *LIQUID_DATA,
            nonnegative(
                "pressure_gradient",
                "Pressure loss per height.",
                "kPa/m",
                "p_z",
                required=False,
                default=0.0,
                default_reason="slow gas",
            ),
            Param(
                "wanted_wetting",
                "Wanted share of the wetted surface.",
                unit="1",
                symbol="η_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="full wetting",
            ),
        ),
        outputs=(
            Output("wetting", "Wetted share of the outer surface.", "1", "η_W"),
            Output("needed_flux", "Mass flow per area of the liquid for the wanted share.", "kg/(m**2*s)", "L_w"),
            Output("needed_velocity", "The same as velocity in the empty cross-section.", "mm/s", "u_w"),
            Output("bed_reynolds", "Reynolds number of the liquid in the bed.", "1", "Re_B"),
            Output("bed_galilei", "Galilei number of the bed.", "1", "Ga_B"),
        ),
        formulas=(
            "η_W = 1.104·Re_B^(1/3)·{[1 + p_z/(ρ_L·g)]/Ga_B}^(1/9), at most 1",
            "Re_B = L·d_p/[μ_L·(1 − ε_B)], Ga_B = d_p³·ρ_L²·g·ε_B³/[μ_L²·(1 − ε_B)³]",
            "L_w = L·(η_w/η_W)³",
        ),
        assumptions=(
            "Trickling flow, liquid spread evenly over the cross-section, bed wetted before the start.",
            "The pressure loss per height stays the same when the liquid flow changes.",
        ),
        limitations=(
            "Fitted to pressures of 0.31 to 5 MPa.",
            "A bad distributor or a tube of only a few particle diameters wets the bed less than calculated.",
            (
                "Partial wetting slows a reaction that is short of the dissolved reactant, but can speed up one that "
                "is short of the gas."
            ),
        ),
        sources=(
            WETTING,
            SIZING,
        ),
        related=(
            "mechanical/U-7102",
            "mechanical/U-7103",
            "mechanical/U-7101",
        ),
        formula=_formula,
    )
)
