"""mechanical/D-3201 — size distribution and volume of a mixed crystallizer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import ABBOTT_MSMPR, MSMPR, bisect, one_of, positive

CALC_ID = "mechanical/D-3201"


def undersize(x: float) -> float:
    """Mass share of crystals below x = L/(G·τ)."""
    if x < 0.05:  # first terms of the series, free of cancellation
        return x**4 / 24.0 - x**5 / 30.0 + x**6 / 72.0
    return 1.0 - (1.0 + x + x**2 / 2.0 + x**3 / 6.0) * math.exp(-x)


def _formula(v, ctx):
    hours, growth = v["residence_time"], v["growth_rate"]
    length = growth * hours * 1e-6  # m
    speed = growth * 1e-6 / 3600.0  # m/s
    solid = 6.0 * v["crystal_density"] * v["volume_factor"] * length**4  # kg/m³ per unit of n_0
    known = one_of(CALC_ID, v, ("nucleation_rate", "population_density", "magma_density"))
    if known == "nucleation_rate":
        nuclei = v[known] / speed
    elif known == "population_density":
        nuclei = v[known]
    else:
        nuclei = v[known] / solid
    magma = nuclei * solid
    out = {
        "dominant_size": 3.0 * length * 1e6,
        "median_size": bisect(lambda x: undersize(x) - 0.5, 1.0, 10.0) * length * 1e6,
        "mean_size": 4.0 * length * 1e6,
        "nuclei_density": nuclei,
        "nucleation": nuclei * speed,
        "crystal_number": nuclei * length,
        "crystal_area": 2.0 * v["area_factor"] * nuclei * length**3,
        "magma_density_result": magma,
        "volume_share": magma / v["crystal_density"],
    }
    if out["volume_share"] > 0.4:
        ctx.warn("dense_slurry", "More than 40 % of the slurry would be crystals: it can hardly be stirred or pumped.")
    if v["size"] is not None:
        out["mass_below_size"] = undersize(v["size"] * 1e-6 / length)
    if v["production"] is not None:
        out["slurry_flow"] = v["production"] / magma
        out["crystallizer_volume"] = out["slurry_flow"] * hours
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mixed crystallizer (MSMPR): size distribution and volume",
        version="1.0.0",
        summary=(
            "Crystal size distribution of a continuous, well mixed crystallizer from growth rate, nucleation rate "
            "and residence time: dominant, median and mean size, number, area and mass of the crystals, and the "
            "vessel volume for a production."
        ),
        keywords=(
            "MSMPR crystallizer",
            "population balance",
            "crystal size distribution",
            "nucleation rate",
            "growth rate",
            "dominant crystal size",
            "magma density",
            "crystallizer volume",
            "粒数衡算",
            "粒度分布",
            "成核速率",
            "生长速率",
            "主粒度",
            "晶浆密度",
            "结晶器容积",
        ),
        inputs=(
            positive("growth_rate", "Growth rate of the crystal size, the same for all sizes.", "um/h", "G"),
            positive("residence_time", "Volume of the crystallizer over the flow of slurry leaving it.", "h", "τ"),
            positive(
                "nucleation_rate",
                "New crystals per volume and time. Give one of nucleation rate, population density and magma density.",
                "1/(m**3*s)",
                "B_0g",
                required=False,
            ),
            positive(
                "population_density",
                "Population density of crystals of size zero, number per volume and size.",
                "1/m**4",
                "n_0g",
                required=False,
            ),
            positive("magma_density", "Mass of crystals per volume of slurry.", "kg/m**3", "M_Tg", required=False),
            positive("crystal_density", "Density of the crystals.", "kg/m**3", "ρ_c"),
            positive(
                "volume_factor",
                "Volume of a crystal over its size cubed: 0.524 for a ball, 1 for a cube.",
                "1",
                "k_v",
                required=False,
                default=0.5235988,
                default_reason="round crystals",
            ),
            positive(
                "area_factor",
                "Surface of a crystal over its size squared: 3.14 for a ball, 6 for a cube.",
                "1",
                "k_a",
                required=False,
                default=3.1415927,
                default_reason="round crystals",
            ),
            positive("size", "Size for which the finer share is wanted.", "um", "L", required=False),
            positive("production", "Crystals to be made.", "kg/h", "P", required=False),
        ),
        outputs=(
            Output("dominant_size", "Size that holds the most mass.", "um", "L_D"),
            Output("median_size", "Size with half of the mass below it.", "um", "L_50"),
            Output("mean_size", "Mean size by mass.", "um", "L_m"),
            Output("nuclei_density", "Population density at size zero.", "1/m**4", "n_0"),
            Output("nucleation", "Nucleation rate.", "1/(m**3*s)", "B_0"),
            Output("crystal_number", "Crystals per volume of slurry.", "1/m**3", "N_T"),
            Output("crystal_area", "Surface of the crystals per volume of slurry.", "m**2/m**3", "A_T"),
            Output("magma_density_result", "Mass of crystals per volume of slurry.", "kg/m**3", "M_T"),
            Output("volume_share", "Volume share of the crystals.", "1", "φ_c"),
            Output("mass_below_size", "Mass share of crystals below the given size.", "1", "M_L"),
            Output("slurry_flow", "Flow of slurry for the production.", "m**3/h", "Q"),
            Output("crystallizer_volume", "Working volume of the crystallizer.", "m**3", "V"),
        ),
        formulas=(
            "n(L) = n_0·exp[−L/(G·τ)], n_0 = B_0/G",
            "L_D = 3·G·τ, L_m = 4·G·τ",
            "M_L = 1 − (1 + x + x²/2 + x³/6)·e^(−x), x = L/(G·τ); L_50 = 3.672·G·τ",
            "N_T = n_0·G·τ, A_T = 2·k_a·n_0·(G·τ)³",
            "M_T = 6·ρ_c·k_v·n_0·(G·τ)⁴, φ_c = M_T/ρ_c",
            "Q = P/M_T, V = Q·τ",
        ),
        assumptions=(
            (
                "Steady state, well mixed, no crystals in the feed, no breakage or agglomeration, and the product "
                "has the same crystals as the vessel."
            ),
        ),
        limitations=(
            (
                "Growth and nucleation depend on the supersaturation, the magma and the stirrer; they come from "
                "tests at a similar scale."
            ),
            ("A classifying outlet or a loop that dissolves fine crystals changes the distribution."),
        ),
        sources=(
            MSMPR,
            ABBOTT_MSMPR,
        ),
        related=(
            "mechanical/D-3001",
            "mechanical/D-3006",
            "mechanical/S-5006",
        ),
        formula=_formula,
    )
)
