"""mechanical/H-2004 — transient heating or cooling of a plate."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error
from ._transient import (
    AHTT_SERIES,
    COOLED,
    SOLID,
    STATES,
    TIME,
    diffusivity,
    flux_ratio,
    local_ratio,
    mean_ratio,
    need_difference,
    series,
)

CALC_ID = "mechanical/H-2004"


def _formula(v, ctx):
    need_difference(CALC_ID, v["initial_temperature"], v["fluid_temperature"])
    k, alpha = v["conductivity"], diffusivity(v)
    length = v["thickness"] / 1000.0 / (2.0 if v["cooled_sides"] == "both" else 1.0)
    biot = v["coefficient"] * length / k if v["coefficient"] is not None else math.inf
    fourier = alpha * v["time"] / length**2
    terms = series(CALC_ID, "plate", biot, fourier)
    base, step = v["fluid_temperature"], v["initial_temperature"] - v["fluid_temperature"]
    mean = mean_ratio(terms, fourier)
    out = {
        "middle_temperature": base + step * local_ratio("plate", terms, fourier, 0.0),
        "surface_temperature": base + step * local_ratio("plate", terms, fourier, 1.0),
        "mean_temperature": base + step * mean,
        "heat_flux": step * k / length * flux_ratio("plate", terms, fourier),
        "progress": 1.0 - mean,
        "fourier": fourier,
        "diffusivity": alpha,
    }
    if math.isfinite(biot):
        out["biot"] = biot
    if v["depth"] is not None:
        place = 1.0 - v["depth"] / 1000.0 / length
        if place < -1.0 or (place < 0.0 and v["cooled_sides"] == "one"):
            raise scope_error(CALC_ID, "the depth is greater than the thickness.", "Count it from the cooled face.")
        out["place_temperature"] = base + step * local_ratio("plate", terms, fourier, abs(place))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plate heated or cooled through: temperature after a time",
        version="1.0.0",
        summary=(
            "Temperature in the middle, at the surface and at any depth of a plate some time after its "
            "surroundings change, for any Biot number: slabs in a furnace, quenched plate, concrete walls, glass, "
            "food in flat packs."
        ),
        keywords=(
            "transient conduction in a slab",
            "plate heating time furnace",
            "unsteady heat conduction plane wall",
            "Heisler chart slab",
            "quenching plate temperature",
            "平板非稳态导热",
            "平板加热冷却",
            "海斯勒图",
            "钢板淬火温度",
            "毕渥数 傅里叶数",
        ),
        inputs=(
            COOLED,
            positive("thickness", "Whole thickness of the plate.", "mm", "L"),
            *SOLID,
            *STATES,
            TIME,
            Param(
                "depth",
                "Distance from the cooled surface at which the temperature is wanted.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("middle_temperature", "Temperature in the middle plane, or at the insulated face.", "degC", "t_m"),
            Output("surface_temperature", "Temperature of the surface.", "degC", "t_s"),
            Output("mean_temperature", "Mean temperature of the body.", "degC", "t_a"),
            Output("place_temperature", "Temperature at the place asked for.", "degC", "t_x"),
            Output(
                "heat_flux",
                "Heat flux out of the surface at that time; negative when the body takes up heat.",
                "W/m**2",
                "q_A",
            ),
            Output("progress", "Share of the greatest possible heat already exchanged.", "1", "Φ"),
            Output("biot", "Biot number h·L_c/k; left out when the surface is held.", "1", "Bi"),
            Output("fourier", "Fourier number α·τ/L_c².", "1", "Fo"),
            Output("diffusivity", "Thermal diffusivity.", "m**2/s", "α"),
        ),
        formulas=(
            "L_c = L/2 (both), L (one), α = k/(ρ·c), Bi = h·L_c/k, Fo = α·τ/L_c²",
            "λ_n·tan λ_n = Bi, A_n = 2·sin λ_n/(λ_n + sin λ_n·cos λ_n), B_n = A_n·sin λ_n/λ_n",
            "t_x = t_f + (t_i − t_f)·Σ A_n·exp(−λ_n²·Fo)·cos(λ_n·(1 − x/L_c))",
            "Φ = 1 − Σ B_n·exp(−λ_n²·Fo), t_a = t_f + (t_i − t_f)·(1 − Φ)",
            "q_A = (t_i − t_f)·k/L_c·Σ B_n·λ_n²·exp(−λ_n²·Fo)",
        ),
        assumptions=(
            "The body has one temperature at the start; its properties and the coefficient stay the same.",
            "Heat flows through the thickness only.",
        ),
        limitations=(
            (
                "Fo below 1e-4 is refused (only the skin has changed: mechanical/H-2101), and so is Bi below 1e-4 "
                "(one temperature inside: mechanical/V-9018)."
            ),
            "Radiation enters only through the coefficient.",
            "Short bodies cool faster through their ends: mechanical/H-2007.",
        ),
        sources=(AHTT_SERIES,),
        related=(
            "mechanical/H-2005",
            "mechanical/H-2006",
            "mechanical/H-2007",
            "mechanical/H-2008",
            "mechanical/H-2009",
        ),
        formula=_formula,
    )
)
