"""mechanical/S-4010 — overall tray efficiency and number of trays."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import OCONNELL, TRIESTE, positive

CALC_ID = "mechanical/S-4010"


def _formula(v, ctx):
    product = v["relative_volatility"] * v["liquid_viscosity"]
    efficiency = 0.503 * product**-0.226
    if efficiency > 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the correlation gives more than 100 % for this liquid. No result is returned.",
            hint="Check the viscosity in mPa·s; liquids in distillation lie between about 0.08 and 5 mPa·s.",
        )
    if not (1.0 <= v["relative_volatility"] <= 5.0 and 0.08 <= v["liquid_viscosity"] <= 5.0):
        ctx.warn("outside_range", "Outside volatilities of 1 to 5 or viscosities of 0.08 to 5 mPa·s it is a guess.")
    trays = v["ideal_stages"] / efficiency
    return {
        "efficiency": efficiency,
        "trays": math.ceil(trays - 1e-9),
        "trays_exact": trays,
        "viscosity_product": product,
        "trays_low": math.ceil(trays / 1.2 - 1e-9),
        "trays_high": math.ceil(trays / 0.8 - 1e-9),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tray efficiency after O'Connell and number of real trays",
        version="1.0.0",
        summary=(
            "Overall efficiency of the trays of a distillation column from the relative volatility and the "
            "viscosity of the liquid. With the number of real trays for a number of ideal stages, and its "
            "scatter."
        ),
        keywords=(
            "O'Connell correlation",
            "overall tray efficiency",
            "actual number of trays",
            "column efficiency",
            "ideal stages to real trays",
            "plate efficiency",
            "全塔效率",
            "塔板效率",
            "实际塔板数",
            "奥康奈尔关联式",
        ),
        inputs=(
            Param(
                "relative_volatility",
                "Relative volatility of the light to the heavy key, at the mean column temperature.",
                symbol="α",
                hard_min=1.0,
                hard_min_exclusive=True,
            ),
            positive(
                "liquid_viscosity", "Viscosity of the feed liquid at the mean column temperature.", "mPa*s", "μ_l"
            ),
            positive("ideal_stages", "Ideal stages in the column, without reboiler and condenser.", "1", "N_i"),
        ),
        outputs=(
            Output("efficiency", "Overall tray efficiency.", "1", "E_o"),
            Output("trays", "Real trays, rounded up.", "1", "N"),
            Output("trays_exact", "Real trays before rounding.", "1", "N_x"),
            Output("viscosity_product", "Volatility times viscosity in mPa·s.", "1", "x_μ"),
            Output("trays_low", "Trays if the efficiency is 20 % higher.", "1", "N_1"),
            Output("trays_high", "Trays if the efficiency is 20 % lower.", "1", "N_2"),
        ),
        formulas=(
            "x_μ = α·μ_l, μ_l in mPa·s",
            "E_o = 0.503·x_μ^−0.226",
            "N_x = N_i/E_o, N = N_x rounded up",
            "N_1 = N_x/1.2, N_2 = N_x/0.8, rounded up",
        ),
        assumptions=(("Distillation on bubble cap or sieve trays within their working range."),),
        limitations=(
            ("Tests lie on average 20 % away from the correlation, mostly above it."),
            ("Absorbers and strippers have lower efficiencies and need their own correlation."),
            ("Tests on the same mixture or data from the tray maker come first."),
        ),
        sources=(
            OCONNELL,
            TRIESTE,
        ),
        related=(
            "mechanical/S-4011",
            "mechanical/S-4012",
            "mechanical/S-4013",
        ),
        formula=_formula,
    )
)
