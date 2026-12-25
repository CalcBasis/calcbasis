"""mechanical/H-1307 — fin that gives off heat by radiation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._radiation import SIGMA, ZERO, emissivity, nasa_radiation

CALC_ID = "mechanical/H-1307"


FIN_RADIATION = nasa_radiation(
    "Example 7-3, equations 7-1 and 7-2, figure 7-3",
    "Read for the balance of a thin round fin that radiates from its faces and for the definition of its efficiency. "
    "The handbook sets the surroundings to absolute zero; a temperature of the surroundings is added here.",
)
SHOOTING = own(
    "Numerical solution of the balance of the fin",
    "The equation is integrated from the tip to the base by the method of Runge and Kutta; the temperature of the tip "
    "is found by bisection.",
)
STEPS = 400


def _to_base(tip: float, n: float, sink: float, outer: float | None) -> tuple[float, float]:
    """Temperature and slope at the base for this temperature of the tip; x runs inwards from the tip."""

    def slope(x, t, s):
        curve = n * (t**4 - sink**4)
        return curve if outer is None else curve + s / (outer - x)

    t, s, dx = tip, 0.0, 1.0 / STEPS
    for i in range(STEPS):
        x = i * dx
        a = slope(x, t, s)
        b = slope(x + dx / 2.0, t + dx / 2.0 * s, s + dx / 2.0 * a)
        c = slope(x + dx / 2.0, t + dx / 2.0 * s + dx**2 / 4.0 * a, s + dx / 2.0 * b)
        d = slope(x + dx, t + dx * s + dx**2 / 2.0 * b, s + dx * c)
        t, s = t + dx * s + dx**2 / 6.0 * (a + b + c), s + dx / 6.0 * (a + 2.0 * b + 2.0 * c + d)
        if t > 1.5:
            break
    return t, s


def _formula(v, ctx):
    high, base, sink = v["fin_height"] / 1000.0, v["base_temperature"] + ZERO, v["sink_temperature"] + ZERO
    straight = v["shape"] == "straight"
    name = "width" if straight else "base_diameter"
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: a {v['shape']} fin needs {name}.", hint="Give it.")
    if sink >= base:
        raise scope_error(CALC_ID, "the surroundings are not colder than the base.", "Check the temperatures.")
    size, thick, sides = v[name] / 1000.0, v["thickness"] / 1000.0, v["radiating_sides"]
    if thick > high:
        raise scope_error(CALC_ID, "the fin is thicker than high.", "Check the thickness.")
    n = sides * v["emissivity"] * SIGMA * base**3 * high**2 / (v["conductivity"] * thick)
    if n > 100.0:
        raise scope_error(
            CALC_ID, f"the radiation number {n:.4g} is above 100: the fin is far too long.", "Shorten it."
        )
    outer = None if straight else 1.0 + size / 2.0 / high
    low, top, cold = sink / base, 1.0, sink / base
    for _ in range(60):
        middle = (low + top) / 2.0
        if _to_base(middle, n, cold, outer)[0] < 1.0:
            low = middle
        else:
            top = middle
    tip = (low + top) / 2.0
    _, s = _to_base(tip, n, cold, outer)
    face = high * size if straight else math.pi * high * (size + high)
    section = thick * (size if straight else math.pi * size)
    heat = v["conductivity"] * section * base / high * s
    efficiency = heat / (sides * v["emissivity"] * SIGMA * face * (base**4 - sink**4))
    if efficiency < 0.5:
        ctx.warn("long_fin", "The fin works at less than half of its area: a shorter or thicker one saves mass.")
    return {
        "heat_flow": heat,
        "efficiency": efficiency,
        "tip_temperature": tip * base - ZERO,
        "parameter": n,
        "radiating_area": sides * face,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Radiating fin or space radiator panel: efficiency and heat",
        version="1.0.0",
        summary=(
            "Heat that a straight or round fin of even thickness sends out by radiation alone, its efficiency and "
            "the temperature of its tip: panels between the tubes of a radiator, fins in a vacuum, hot flanges."
        ),
        keywords=(
            "radiating fin efficiency",
            "space radiator fin",
            "spacecraft radiator panel",
            "fin in vacuum",
            "radiation fin effectiveness",
            "annular radiating fin",
            "辐射肋片效率",
            "空间辐射器",
            "航天器散热板",
            "真空中肋片散热",
            "辐射散热片",
        ),
        inputs=(
            Param(
                "shape",
                "Straight fin on a flat base, or round fin on a tube.",
                kind="choice",
                choices=("straight", "round"),
            ),
            positive(
                "fin_height",
                "From the base to the tip; half the distance between tubes for a panel between two tubes.",
                "mm",
                "L",
            ),
            positive("thickness", "Thickness of the fin.", "mm", "δ"),
            positive("width", "Width of the straight fin along its base.", "mm", "b", required=False),
            positive("base_diameter", "Diameter of the tube at the base of the round fin.", "mm", "D", required=False),
            Param(
                "radiating_sides",
                "Faces that radiate: 1 with an insulated or covered back, 2 for a free fin.",
                unit="1",
                symbol="n",
                hard_min=1.0,
                hard_max=2.0,
                whole=True,
            ),
            emissivity("emissivity", "Emissivity of the faces.", "ε"),
            positive("conductivity", "Thermal conductivity of the fin.", "W/(m*K)", "k"),
            temperature("base_temperature", "Temperature of the base of the fin.", "t_b"),
            temperature(
                "sink_temperature",
                "Temperature of the surroundings that the fin sees; for sun and planets that at which it would take up as much as it sends out.",
                "t_s",
            ),
        ),
        outputs=(
            Output("heat_flow", "Net heat given off by the fin.", "W", "Q"),
            Output("efficiency", "Heat over that of a fin at the temperature of its base throughout.", "1", "η"),
            Output("tip_temperature", "Temperature of the tip.", "degC", "t_e"),
            Output("parameter", "Radiation number of the fin.", "1", "N"),
            Output("radiating_area", "Area that radiates.", "m**2", "A"),
        ),
        formulas=(
            "N = n·ε·σ·T_b³·L²/(k·δ), x = r/L",
            "d²θ/dx² = N·(θ⁴ − θ_s⁴), θ = T/T_b (straight)",
            "(1/x)·d(x·dθ/dx)/dx = N·(θ⁴ − θ_s⁴) (round)",
            "θ = 1 at the base, dθ/dx = 0 at the tip",
            "η = Q/[n·ε·σ·A_1·(T_b⁴ − T_s⁴)], A = n·A_1",
            "A_1 = L·b (straight), A_1 = π·L·(D + L) (round)",
        ),
        assumptions=(
            ("The fin is thin and has one temperature through its thickness; it gives off heat by radiation alone."),
            "The faces are grey and see only the surroundings, not each other or the tube.",
            "No heat leaves through the edge of the tip.",
        ),
        limitations=(
            "Fins side by side see each other and give off less than given here.",
            "In air convection adds to the heat: see mechanical/H-1301.",
            "Sunlight taken up by the fin has to be put into the sink temperature.",
        ),
        sources=(
            FIN_RADIATION,
            SHOOTING,
        ),
        related=(
            "mechanical/H-1301",
            "mechanical/H-1305",
            "mechanical/H-4008",
            "mechanical/H-9201",
        ),
        formula=_formula,
    )
)
