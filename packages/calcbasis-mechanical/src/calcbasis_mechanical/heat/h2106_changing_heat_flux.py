"""mechanical/H-2106 — thick body under a heat flux that changes in steps."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-2106"


STEPS = own(
    "Superposition of steps of heat flux on a semi-infinite body",
    "The answer to one step follows from the equation of conduction; the equation is linear, so steps add up (Duhamel).",
)


def _step(x: float, time: float, k: float, a: float) -> float:
    """Rise at depth x at this time after a flux of 1 W/m² sets in."""
    if time <= 0.0:
        return 0.0
    root = math.sqrt(a * time)
    z = x / (2.0 * root)
    return 2.0 * root / (k * math.sqrt(math.pi)) * math.exp(-z * z) - x / k * math.erfc(z)


def _formula(v, ctx):
    k, x = v["conductivity"], v["depth"] / 1000.0
    a = k / (v["density"] * v["specific_heat"])
    starts, jumps, ends, now, last = [], [], [], 0.0, 0.0
    for row in v["steps"]:
        flux = row["flux"] * 1000.0
        starts.append(now)
        jumps.append(flux - last)
        now, last = now + row["duration"], flux
        ends.append(now)

    def at(depth: float, time: float) -> float:
        return v["start_temperature"] + sum(
            j * _step(depth, time - s, k, a) for s, j in zip(starts, jumps, strict=True)
        )

    surface = [at(0.0, t) for t in ends]
    top = max(range(len(ends)), key=lambda i: surface[i])
    high, when = surface[top], ends[top]
    if high < v["start_temperature"]:
        high, when = v["start_temperature"], 0.0
    if min(surface) < -273.15:
        raise scope_error(CALC_ID, "the surface would fall below absolute zero.", "Check the cooling fluxes.")
    reach = 3.65 * math.sqrt(a * now)
    if v["thickness"] is not None:
        if x > v["thickness"] / 1000.0:
            raise scope_error(CALC_ID, "the depth is larger than the thickness.", "Check both.")
        if reach > v["thickness"] / 1000.0:
            ctx.warn("too_thin", "The heat reaches the far side: the body gets hotter than given here.")
    return {
        "surface_temperature": surface[-1],
        "highest_temperature": high,
        "highest_time": when,
        "depth_temperature": at(x, now),
        "heat": sum(r["flux"] * r["duration"] for r in v["steps"]),
        "reach": reach * 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thick body under a changing heat flux: surface and inner temperature",
        version="1.0.0",
        summary=(
            "Temperature of the surface and at a depth of a thick body while the heat flux on it changes in "
            "steps, such as brake discs, hearths, walls in a fire or parts under pulses."
        ),
        keywords=(
            "time varying heat flux",
            "Duhamel superposition",
            "surface temperature under heat pulses",
            "stepwise heat flux",
            "pulsed heating of a surface",
            "semi infinite solid heat flux",
            "变热流表面温度",
            "杜哈梅积分",
            "脉冲加热表面温升",
            "分段热流",
            "半无限大物体热流",
        ),
        inputs=(
            temperature("start_temperature", "Temperature of the body at the start.", "t_0"),
            positive("conductivity", "Thermal conductivity of the body.", "W/(m*K)", "k"),
            positive("density", "Density of the body.", "kg/m**3", "ρ"),
            positive("specific_heat", "Specific heat of the body.", "J/(kg*K)", "c"),
            Param(
                "steps",
                "Heat flux into the surface, one after the other; negative while the surface is cooled.",
                kind="table",
                fields=(
                    positive("duration", "Duration of the step.", "s", "τ_i"),
                    Param("flux", "Heat flux into the surface.", unit="kW/m**2", symbol="q_i"),
                ),
                min_rows=1,
                max_rows=60,
            ),
            Param(
                "depth",
                "Depth below the surface for the inner temperature.",
                unit="mm",
                symbol="x",
                hard_min=0.0,
                default=0.0,
                default_reason="at the surface",
            ),
            positive(
                "thickness", "Thickness of the body, to check that it counts as thick.", "mm", "s", required=False
            ),
        ),
        outputs=(
            Output("surface_temperature", "Temperature of the surface at the end of the last step.", "degC", "t_s"),
            Output("highest_temperature", "Highest temperature of the surface at the end of any step.", "degC", "t_m"),
            Output("highest_time", "Time of that temperature.", "s", "τ_m"),
            Output("depth_temperature", "Temperature at the depth at the end.", "degC", "t_x"),
            Output("heat", "Heat taken up per area.", "kJ/m**2", "E"),
            Output("reach", "Depth that the heat has reached.", "mm", "δ"),
        ),
        formulas=(
            "a = k/(ρ·c), Δq_i = q_i − q_{i−1}, q_0 = 0",
            "t(x, τ) = t_0 + Σ Δq_i·F(x, τ − τ_s,i)",
            "F(x, τ) = 2/k·(a·τ/π)^0.5·exp[−x²/(4·a·τ)] − x/k·erfc[x/(2·(a·τ)^0.5)]",
            "E = Σ q_i·τ_i",
            "δ = 3.65·(a·τ)^0.5",
        ),
        assumptions=(
            "The body is so thick that its far side stays cold; heat flows only at a right angle to the surface.",
            "The properties are constant and the flux is even over the surface.",
        ),
        limitations=(
            (
                "The highest temperature is taken from the ends of the steps, where it lies as long as the flux is "
                "constant within each step."
            ),
            "Heat lost by radiation or convection has to be taken off the flux of each step.",
            "Melting and other changes of state are not covered.",
        ),
        sources=(STEPS,),
        related=(
            "mechanical/H-2101",
            "mechanical/H-2103",
            "mechanical/H-2001",
            "mechanical/H-2105",
        ),
        formula=_formula,
    )
)
