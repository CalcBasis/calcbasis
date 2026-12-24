"""mechanical/H-2005 — transient heating or cooling of a cylinder."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error
from ._transient import (
    AHTT_SERIES,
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

CALC_ID = "mechanical/H-2005"


def _formula(v, ctx):
    need_difference(CALC_ID, v["initial_temperature"], v["fluid_temperature"])
    k, alpha = v["conductivity"], diffusivity(v)
    length = v["diameter"] / 2000.0
    biot = v["coefficient"] * length / k if v["coefficient"] is not None else math.inf
    fourier = alpha * v["time"] / length**2
    terms = series(CALC_ID, "cylinder", biot, fourier)
    base, step = v["fluid_temperature"], v["initial_temperature"] - v["fluid_temperature"]
    mean = mean_ratio(terms, fourier)
    out = {
        "middle_temperature": base + step * local_ratio("cylinder", terms, fourier, 0.0),
        "surface_temperature": base + step * local_ratio("cylinder", terms, fourier, 1.0),
        "mean_temperature": base + step * mean,
        "heat_flux": step * k / length * flux_ratio("cylinder", terms, fourier),
        "progress": 1.0 - mean,
        "fourier": fourier,
        "diffusivity": alpha,
    }
    if math.isfinite(biot):
        out["biot"] = biot
    if v["inner_place"] is not None:
        place = v["inner_place"] / v["diameter"]
        if place > 1.0:
            raise scope_error(CALC_ID, "the diameter asked for lies outside the body.", "Take a smaller one.")
        out["place_temperature"] = base + step * local_ratio("cylinder", terms, fourier, place)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Long cylinder heated or cooled through: temperature after a time",
        version="1.0.0",
        summary=(
            "Temperature on the axis, at the surface and at any radius of a long solid cylinder some time after "
            "its surroundings change, for any Biot number: shafts and billets in a furnace, quenched bars, "
            "cables, cans of food."
        ),
        keywords=(
            "transient conduction in a cylinder",
            "shaft heating time core temperature",
            "unsteady heat conduction long cylinder",
            "Heisler chart cylinder",
            "billet reheating",
            "圆柱非稳态导热",
            "圆钢加热冷却",
            "轴心温度",
            "棒料淬火温度",
            "钢坯加热",
        ),
        inputs=(
            positive("diameter", "Diameter of the cylinder.", "mm", "D"),
            *SOLID,
            *STATES,
            TIME,
            Param(
                "inner_place",
                "Diameter at which the temperature is wanted, 0 for the axis.",
                unit="mm",
                symbol="D_x",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("middle_temperature", "Temperature on the axis.", "degC", "t_m"),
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
            "L_c = D/2, α = k/(ρ·c), Bi = h·L_c/k, Fo = α·τ/L_c²",
            ("λ_n·J_1(λ_n) = Bi·J_0(λ_n), A_n = 2·J_1(λ_n)/(λ_n·(J_0(λ_n)² + J_1(λ_n)²)), B_n = 2·A_n·J_1(λ_n)/λ_n"),
            "t_x = t_f + (t_i − t_f)·Σ A_n·exp(−λ_n²·Fo)·J_0(λ_n·D_x/D)",
            "Φ = 1 − Σ B_n·exp(−λ_n²·Fo), t_a = t_f + (t_i − t_f)·(1 − Φ)",
            "q_A = (t_i − t_f)·k/L_c·Σ B_n·λ_n²·exp(−λ_n²·Fo)/2",
        ),
        assumptions=(
            "The body has one temperature at the start; its properties and the coefficient stay the same.",
            "Heat flows in the radial direction only: the cylinder is long.",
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
            "mechanical/H-2004",
            "mechanical/H-2006",
            "mechanical/H-2007",
            "mechanical/H-2008",
            "mechanical/H-2009",
        ),
        formula=_formula,
    )
)
