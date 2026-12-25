"""mechanical/H-2008 — time to heat or cool a body through."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._transient import (
    AHTT_SERIES,
    COOLED,
    LEAST_FOURIER,
    SHAPES,
    SOLID,
    STATES,
    diffusivity,
    local_ratio,
    mean_ratio,
    need_difference,
    series,
    shape_function,
)

CALC_ID = "mechanical/H-2008"


def _formula(v, ctx):
    base, start, target = v["fluid_temperature"], v["initial_temperature"], v["target_temperature"]
    need_difference(CALC_ID, start, base)
    ratio = (target - base) / (start - base)
    if not 0.0 < ratio < 1.0:
        raise scope_error(
            CALC_ID, "the target is never reached.", "It must lie between the first temperature and the outer one."
        )
    shape, place, k = v["shape"], v["place"], v["conductivity"]
    if place == "surface" and v["coefficient"] is None:
        raise scope_error(CALC_ID, "a held surface takes its temperature at once.", "Give the coefficient.")
    length = v["size"] / (1000.0 if shape == "plate" and v["cooled_sides"] == "one" else 2000.0)
    biot = v["coefficient"] * length / k if v["coefficient"] is not None else math.inf
    terms = series(CALC_ID, shape, biot, LEAST_FOURIER)

    def at(fourier):
        if place == "mean":
            return mean_ratio(terms, fourier)
        return local_ratio(shape, terms, fourier, 1.0 if place == "surface" else 0.0)

    low, high = math.log(LEAST_FOURIER), math.log(1e10)
    if at(LEAST_FOURIER) < ratio:
        raise scope_error(
            CALC_ID, "the target is reached while only the skin has changed.", "Use mechanical/H-2101 for the skin."
        )
    for _ in range(60):
        middle = (low + high) / 2.0
        if at(math.exp(middle)) > ratio:
            low = middle
        else:
            high = middle
    fourier = math.exp((low + high) / 2.0)
    second = length**2 / diffusivity(v)
    ends = [base + (start - base) * local_ratio(shape, terms, fourier, s) for s in (0.0, 1.0)]
    out = {
        "time": fourier * second,
        "middle_temperature": ends[0],
        "surface_temperature": ends[1],
        "mean_temperature": base + (start - base) * mean_ratio(terms, fourier),
        "spread": abs(ends[1] - ends[0]),
        "fourier": fourier,
    }
    if math.isfinite(biot):
        out["biot"] = biot
    root, local, mean = terms[0]
    first = mean if place == "mean" else local * shape_function(shape, root if place == "surface" else 0.0)
    if first > ratio:
        out["one_term_time"] = second / root**2 * math.log(first / ratio)
    if fourier < 0.2:
        ctx.warn("early", "The Fourier number is below 0.2: the one-term solution is not accurate here.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heating or cooling time of a plate, cylinder or sphere to a target temperature",
        version="1.0.0",
        summary=(
            "Time until the middle, the surface or the mean of a plate, long cylinder or sphere reaches a "
            "temperature, with the temperatures elsewhere at that moment: soaking in a furnace, cooling before "
            "handling, cooking and chilling of food."
        ),
        keywords=(
            "soaking time furnace",
            "time to reach core temperature",
            "heating time from centre temperature",
            "cooling time of a thick part",
            "cooking time core temperature",
            "加热透烧时间",
            "保温时间",
            "中心达到温度所需时间",
            "冷却时间",
            "均热时间",
        ),
        inputs=(
            Param("shape", "Plate, long cylinder or sphere.", kind="choice", choices=SHAPES),
            positive("size", "Thickness of the plate or diameter of the cylinder or sphere.", "mm", "D"),
            COOLED,
            *SOLID,
            *STATES,
            temperature("target_temperature", "Temperature to be reached.", "t_t"),
            Param(
                "place",
                "Where it is to be reached: in the middle (or at the insulated face), at the surface or as a mean.",
                kind="choice",
                choices=("middle", "surface", "mean"),
                required=False,
                default="middle",
                default_reason="the middle is the last to follow",
            ),
        ),
        outputs=(
            Output("time", "Time to the target.", "s", "τ"),
            Output("middle_temperature", "Temperature in the middle then.", "degC", "t_m"),
            Output("surface_temperature", "Temperature of the surface then.", "degC", "t_s"),
            Output("mean_temperature", "Mean temperature then.", "degC", "t_a"),
            Output("spread", "Difference between surface and middle then.", "delta_degC", "Δt"),
            Output("biot", "Biot number; left out when the surface is held.", "1", "Bi"),
            Output("fourier", "Fourier number at the target.", "1", "Fo"),
            Output("one_term_time", "Time from the first term of the series alone, for a check by hand.", "s", "τ_1"),
        ),
        formulas=(
            "L_c = D/2, or D for a plate cooled on one side; α = k/(ρ·c), Bi = h·L_c/k",
            (
                "(t_t − t_f)/(t_i − t_f) = Σ A_n·f(λ_n·s)·exp(−λ_n²·Fo), solved for Fo, with the series of "
                "mechanical/H-2004 to H-2006"
            ),
            "s = 0 (middle), 1 (surface); for the mean B_n takes the place of A_n·f",
            "τ = Fo·L_c²/α",
            "τ_1 = L_c²/(α·λ_1²)·ln(A_1·f(λ_1·s)·(t_i − t_f)/(t_t − t_f))",
        ),
        assumptions=("The body has one temperature at the start; its properties and the coefficient stay the same.",),
        limitations=(
            "Targets reached before Fo = 1e-4 are refused: mechanical/H-2101 covers the skin of a thick body.",
            "A furnace charge often heats by radiation; put it into the coefficient with mechanical/H-4008.",
        ),
        sources=(AHTT_SERIES,),
        related=(
            "mechanical/H-2004",
            "mechanical/H-2005",
            "mechanical/H-2006",
            "mechanical/H-2009",
        ),
        formula=_formula,
    )
)
