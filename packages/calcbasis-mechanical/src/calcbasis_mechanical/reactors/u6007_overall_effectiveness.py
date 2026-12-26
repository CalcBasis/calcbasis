"""mechanical/U-6007 — overall effectiveness factor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import positive
from ._particles import DIFFUSION_CHAPTER

CALC_ID = "mechanical/U-6007"


def _formula(v, ctx):
    surface = v["effectiveness"] * v["rate_constant"] * v["bulk_density"]
    share = 1.0 / (1.0 + surface / (v["transfer_coefficient"] * v["outer_surface"]))
    out = {
        "overall": v["effectiveness"] * share,
        "surface_share": share,
        "outer_share": 1.0 - share,
        "rate_constant_bed": surface * share,
    }
    if v["concentration"] is not None:
        out["rate"] = surface * share * v["concentration"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Overall effectiveness factor with outer and inner diffusion",
        version="1.0.0",
        summary=(
            "Overall effectiveness factor of a first order reaction in a packed bed from the internal "
            "effectiveness factor and the mass transfer to the particles, with the share of the outer resistance "
            "and the rate per bed volume."
        ),
        keywords=(
            "overall effectiveness factor",
            "external mass transfer resistance",
            "internal and external diffusion",
            "film diffusion",
            "surface concentration catalyst",
            "总有效因子",
            "外扩散",
            "内外扩散",
            "颗粒表面浓度",
            "外扩散阻力",
        ),
        inputs=(
            positive(
                "rate_constant",
                "First order rate constant per mass of catalyst without diffusion.",
                "m**3/(kg*s)",
                "k_m",
            ),
            Param(
                "effectiveness",
                "Internal effectiveness factor (see U-6003).",
                unit="1",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            positive("bulk_density", "Mass of catalyst per volume of bed.", "kg/m**3", "ρ_b"),
            positive(
                "transfer_coefficient",
                "Mass transfer coefficient from the fluid to the particles (see U-6011).",
                "m/s",
                "k_c",
            ),
            positive(
                "outer_surface",
                "Outer surface of the particles per volume of bed: 6·(1 − ε)/d_p for spheres.",
                "m**2/m**3",
                "a_c",
            ),
            positive("concentration", "Concentration in the fluid, for the rate.", "mol/m**3", "C_b", required=False),
        ),
        outputs=(
            Output("overall", "Overall effectiveness factor.", "1", "η_o"),
            Output("surface_share", "Concentration at the surface over that in the fluid.", "1", "y_s"),
            Output("outer_share", "Share of the outer transfer in the whole resistance.", "1", "f_o"),
            Output("rate_constant_bed", "Effective rate constant per volume of bed.", "1/s", "k_b"),
            Output("rate", "Rate per volume of bed.", "mol/(m**3*s)", "r_b"),
        ),
        formulas=(
            "η_o = η/[1 + η·k_m·ρ_b/(k_c·a_c)]",
            "y_s = η_o/η, f_o = 1 − y_s",
            "k_b = η_o·k_m·ρ_b, r_b = k_b·C_b",
        ),
        assumptions=("First order, irreversible, one temperature in fluid and particle, steady state.",),
        limitations=("Other orders do not give one factor that is independent of the concentration.",),
        sources=(DIFFUSION_CHAPTER,),
        related=(
            "mechanical/U-6003",
            "mechanical/U-6009",
            "mechanical/U-6011",
            "mechanical/U-6012",
        ),
        formula=_formula,
    )
)
