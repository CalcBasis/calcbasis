"""mechanical/U-7204 — reaction between two liquids that do not mix."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/U-7204"


def _formula(v, ctx):
    share, k, c = v["drop_share"], v["rate_constant"], v["solubility"]
    kl, diffusivity = v["transfer_coefficient"], v["diffusivity"] / 1e4
    area = 6000.0 * share / v["drop_diameter"]
    ha = math.sqrt(k * diffusivity) / kl
    film = area * diffusivity / kl
    bulk = 1.0 - share - film
    if bulk < 0.0:
        raise scope_error(
            CALC_ID,
            "the films around the drops would need more liquid than there is.",
            "Use a higher transfer coefficient or larger drops.",
        )
    slope = kl * area * ha
    # Divided by cosh so that a large Hatta number does not overflow.
    tanh, inverse = math.tanh(ha), 1.0 / math.cosh(ha) if ha < 700.0 else 0.0
    f = slope * inverse / (slope + k * bulk * tanh)
    rate = 3600.0 * slope * c * (1.0 - f * inverse) / tanh
    alone = 3600.0 * k * c * (1.0 - share)
    out = {
        "rate": rate,
        "area": area,
        "hatta": ha,
        "bulk_share": f,
        "rate_no_transfer": alone,
        "utilization": rate / alone,
        "rate_transfer": 3600.0 * kl * area * c,
    }
    if out["utilization"] < 0.5:
        ctx.warn("transfer_limits", "Less than half of the liquid works: the transfer from the drops limits the rate.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reaction of a substance that must cross between two liquids",
        version="1.0.0",
        summary=(
            "Rate of a reaction in one liquid of a substance that dissolves out of drops of another liquid, from "
            "drop size, transfer coefficient and rate constant, and whether transfer or reaction limits it."
        ),
        keywords=(
            "liquid-liquid reaction",
            "two phase reaction mass transfer",
            "biphasic reactor",
            "emulsion reaction rate",
            "nitration mass transfer",
            "液液两相反应",
            "传质与反应",
            "两相反应速率",
            "乳化液反应",
            "液滴传质",
        ),
        inputs=(
            Param(
                "drop_share",
                "Volume share of the drops.",
                unit="1",
                symbol="φ_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.74,
            ),
            positive("drop_diameter", "Mean diameter of the drops, volume over surface.", "mm", "d_s"),
            positive(
                "transfer_coefficient",
                "Mass transfer coefficient in the reacting liquid around the drops.",
                "m/s",
                "k_L",
            ),
            positive(
                "solubility",
                "Concentration of the substance in the reacting liquid at the surface of the drops.",
                "mol/m**3",
                "C_i",
            ),
            positive(
                "rate_constant",
                "First order rate constant in the reacting liquid; for a second order reaction k·C_B.",
                "1/s",
                "k_1",
            ),
            positive("diffusivity", "Diffusivity of the substance in the reacting liquid.", "cm**2/s", "D_L"),
        ),
        outputs=(
            Output("rate", "Rate per volume of both liquids.", "mol/(m**3*h)", "r_V"),
            Output("area", "Area of the drops per volume of both liquids.", "m**2/m**3", "a_d"),
            Output("hatta", "Hatta number: below 0.3 the reaction is slow, above 3 it ends in the film.", "1", "Ha"),
            Output("bulk_share", "Concentration in the bulk over that at the surface of the drops.", "1", "f_b"),
            Output("rate_no_transfer", "Rate if the transfer were endlessly fast.", "mol/(m**3*h)", "r_R"),
            Output("utilization", "Rate over that rate: share of the liquid that works.", "1", "η_L"),
            Output(
                "rate_transfer",
                "Rate if the reaction were just fast enough to keep the bulk empty.",
                "mol/(m**3*h)",
                "r_T",
            ),
        ),
        formulas=(
            "a_d = 6·φ_d/d_s, Ha = √(k_1·D_L)/k_L",
            "r_V = k_L·a_d·Ha·(C_i·cosh Ha − C_b)/sinh Ha, f_b = C_b/C_i",
            "k_L·a_d·Ha·(C_i − C_b·cosh Ha)/sinh Ha = k_1·C_b·(1 − φ_d − a_d·D_L/k_L)",
            "r_R = k_1·C_i·(1 − φ_d), r_T = k_L·a_d·C_i, η_L = r_V/r_R",
        ),
        assumptions=(
            (
                "Film theory: a film at rest of the thickness D_L/k_L around the drops, steady state, bulk without "
                "gradients."
            ),
            (
                "The drops hold the substance pure or in excess, so that nothing slows it down inside them. The "
                "reaction runs only in the liquid around."
            ),
        ),
        limitations=(
            "With a second order reaction the partner must not run short in the film.",
            "Drops merge and split: their size depends on stirring and on traces of surfactants.",
            (
                "If the reaction runs in the drops, swap the roles: use the share of that liquid and a transfer "
                "coefficient inside the drops."
            ),
        ),
        sources=(
            own(
                "Diffusion with reaction in a film and a bulk",
                "Steady diffusion with a first order reaction in the film, joined to the balance of the bulk; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-7201",
            "mechanical/S-5009",
            "mechanical/U-4110",
        ),
        formula=_formula,
    )
)
