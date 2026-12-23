"""mechanical/D-3209 — seed crystals for a product size."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import MCCABE_GROWTH, one_of, positive

CALC_ID = "mechanical/D-3209"


def _formula(v, ctx):
    grown, seed = v["crystal_yield"], v["seed_size"]
    if one_of(CALC_ID, v, ("product_size", "seed_mass")) == "product_size":
        product = v["product_size"]
        if product <= seed:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the product must be larger than the seed.",
                hint="Both sizes are in micrometres.",
            )
        growth = math.expm1(3.0 * math.log(product / seed))
        mass = grown / growth
    else:
        mass = v["seed_mass"]
        product = seed * math.exp(math.log1p(grown / mass) / 3.0)
    number = mass / (v["volume_factor"] * v["crystal_density"] * (seed * 1e-6) ** 3)
    out = {
        "required_seed_mass": mass,
        "product_crystal_size": product,
        "seed_loading": mass / grown,
        "seed_number": number,
        "size_increase": product - seed,
        "product_mass": mass + grown,
    }
    if v["growth_rate"] is not None:
        out["growth_time"] = (product - seed) / v["growth_rate"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seed crystals for a product size",
        version="1.0.0",
        summary=(
            "Seed that a batch crystallization needs so that the yield grows the crystals to the wanted size, or "
            "the size that a given seed leads to, with the number of crystals and the time at a known growth "
            "rate."
        ),
        keywords=(
            "seeding",
            "seed crystals",
            "seed mass",
            "product crystal size",
            "McCabe delta L law",
            "batch crystallization",
            "晶种",
            "晶种量",
            "加晶种",
            "产品粒度",
            "间歇结晶",
        ),
        inputs=(
            positive(
                "crystal_yield", "Mass that crystallizes on the seed, for example from mechanical/D-3001.", "kg", "Y"
            ),
            positive("seed_size", "Mean size of the seed.", "um", "L_s"),
            positive(
                "product_size",
                "Wanted mean size of the product. Give this or the mass of the seed.",
                "um",
                "L_p",
                required=False,
            ),
            positive("seed_mass", "Mass of the seed.", "kg", "m_s", required=False),
            positive("crystal_density", "Density of the crystals.", "kg/m**3", "ρ_c"),
            positive(
                "volume_factor",
                "Volume of a crystal over the cube of its size: 1 for a cube, 0.524 for a sphere.",
                "1",
                "k_v",
                required=False,
                default=1.0,
                default_reason="cubes",
                hard_max=2.0,
            ),
            positive("growth_rate", "Growth rate of the size.", "um/hour", "G", required=False),
        ),
        outputs=(
            Output("required_seed_mass", "Mass of the seed.", "kg", "m_1"),
            Output("product_crystal_size", "Mean size of the product.", "um", "L_2"),
            Output("seed_loading", "Seed over the mass that crystallizes.", "1", "C_s"),
            Output("seed_number", "Number of crystals.", "1", "N_s"),
            Output("size_increase", "Growth of each crystal.", "um", "ΔL"),
            Output("product_mass", "Seed and yield together.", "kg", "m_p"),
            Output("growth_time", "Time for this growth.", "hour", "t_g"),
        ),
        formulas=(
            "m_1 = Y/[(L_2/L_s)³ − 1]",
            "L_2 = L_s·(1 + Y/m_1)^(1/3)",
            "C_s = m_1/Y, m_p = m_1 + Y",
            "N_s = m_1/(k_v·ρ_c·(L_s·10⁻⁶)³)",
            "ΔL = L_2 − L_s, t_g = ΔL/G",
        ),
        assumptions=(("No new crystals form, none break, and all have one size and keep their shape."),),
        limitations=(
            ("New nuclei take part of the yield and make the product finer: cool slowly and use enough seed."),
            ("For a seed with a wide range of sizes all crystals grow by the same length, not by the same factor."),
        ),
        sources=(MCCABE_GROWTH,),
        related=(
            "mechanical/D-3001",
            "mechanical/D-3201",
        ),
        formula=_formula,
    )
)
