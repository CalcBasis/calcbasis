"""mechanical/H-2009 — heat taken up or given off by a body up to a time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive
from ._transient import (
    AHTT_SERIES,
    COOLED,
    PARTS,
    SHAPES,
    SOLID,
    STATES,
    TIME,
    diffusivity,
    flux_ratio,
    mean_ratio,
    need_difference,
    series,
)

CALC_ID = "mechanical/H-2009"


def _formula(v, ctx):
    base, start = v["fluid_temperature"], v["initial_temperature"]
    need_difference(CALC_ID, start, base)
    shape, k, rho, c = v["shape"], v["conductivity"], v["density"], v["specific_heat"]
    length = v["size"] / (1000.0 if shape == "plate" and v["cooled_sides"] == "one" else 2000.0)
    biot = v["coefficient"] * length / k if v["coefficient"] is not None else math.inf
    fourier = diffusivity(v) * v["time"] / length**2
    terms = series(CALC_ID, shape, biot, fourier)
    done = 1.0 - mean_ratio(terms, fourier)
    greatest = c * (start - base)
    per_surface = done * greatest * rho * length / PARTS[shape]
    flux = (start - base) * k / length * flux_ratio(shape, terms, fourier)
    out = {
        "progress": done,
        "heat_per_mass": done * greatest / 1000.0,
        "heat_per_surface": per_surface / 1000.0,
        "greatest_per_mass": greatest / 1000.0,
        "heat_flux": flux,
        "mean_flux": per_surface / v["time"],
        "mean_temperature": start - done * (start - base),
    }
    if v["mass"] is not None:
        out["heat"] = v["mass"] * done * greatest / 1e6
        out["power"] = flux * v["mass"] * PARTS[shape] / (rho * length) / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat taken up or given off by a plate, cylinder or sphere up to a time",
        version="1.0.0",
        summary=(
            "Heat that a plate, long cylinder or sphere has given off or taken up some time after its "
            "surroundings change, per surface, per mass and for a charge, with the flux at that moment: cooling "
            "load of a cold store, heat for a furnace charge."
        ),
        keywords=(
            "heat removed from cooling body",
            "transient heat transfer total heat",
            "cooling load product chilling",
            "furnace charge heat demand",
            "Groeber chart",
            "非稳态放热量",
            "冷却放热量",
            "装料吸热量",
            "冷库货物冷负荷",
            "累计换热量",
        ),
        inputs=(
            Param("shape", "Plate, long cylinder or sphere.", kind="choice", choices=SHAPES),
            positive("size", "Thickness of the plate or diameter of the cylinder or sphere.", "mm", "D"),
            COOLED,
            *SOLID,
            *STATES,
            TIME,
            positive("mass", "Mass of the whole charge.", "kg", "m", required=False),
        ),
        outputs=(
            Output("progress", "Share of the greatest possible heat.", "1", "Φ"),
            Output("heat_per_mass", "Heat given off per mass; negative when taken up.", "kJ/kg", "q_m"),
            Output("heat_per_surface", "Heat given off per surface.", "kJ/m**2", "q_s"),
            Output("greatest_per_mass", "Heat per mass after a very long time.", "kJ/kg", "q_g"),
            Output("heat_flux", "Heat flux at that time.", "W/m**2", "q_A"),
            Output("mean_flux", "Mean heat flux up to that time.", "W/m**2", "q_a"),
            Output("heat", "Heat of the charge.", "MJ", "Q"),
            Output("power", "Heat flow of the charge at that time.", "kW", "P"),
            Output(
                "mean_temperature",
                "Mean temperature then, to which the body evens out if it is insulated.",
                "degC",
                "t_a",
            ),
        ),
        formulas=(
            "L_c = D/2, or D for a plate cooled on one side; n = 1 (plate), 2 (cylinder), 3 (sphere)",
            "Φ = 1 − Σ B_n·exp(−λ_n²·Fo), with the series of mechanical/H-2004 to H-2006",
            "q_g = c·(t_i − t_f), q_m = Φ·q_g, q_s = q_m·ρ·L_c/n",
            "q_A = (t_i − t_f)·k/(n·L_c)·Σ B_n·λ_n²·exp(−λ_n²·Fo), q_a = q_s/τ",
            "Q = m·q_m, P = q_A·m·n/(ρ·L_c), t_a = t_i − Φ·(t_i − t_f)",
        ),
        assumptions=("The body has one temperature at the start; its properties and the coefficient stay the same.",),
        limitations=(
            "Heat of freezing or drying is not included.",
            "Fo below 1e-4 is refused: mechanical/H-2101 gives the heat of a thick body.",
        ),
        sources=(AHTT_SERIES,),
        related=(
            "mechanical/H-2004",
            "mechanical/H-2005",
            "mechanical/H-2006",
            "mechanical/H-2008",
        ),
        formula=_formula,
    )
)
