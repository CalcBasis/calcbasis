"""mechanical/H-6203 — horizontal ground heat exchanger."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-6203"


LINES = own(
    "Line sources in the ground with images above the surface",
    "The line source is a solution of the equation of conduction; the image of opposite sign holds the surface.",
)


def _integral(x: float) -> float:
    """Exponential integral E1."""
    if x > 700.0:
        return 0.0
    if x <= 1.0:
        total, term, n = -0.5772156649015329 - math.log(x), 1.0, 1
        while True:
            term *= -x / n
            total -= term / n
            if abs(term) < 1e-17:
                return total
            n += 1
    f = 0.0
    for n in range(200, 0, -1):
        f = n / (1.0 + n / (x + f))
    return math.exp(-x) / (x + f)


def _formula(v, ctx):
    radius, depth, n = v["pipe_diameter"] / 2000.0, v["depth"] / 1000.0, round(v["pipes"])
    if depth <= radius:
        raise scope_error(CALC_ID, "the pipes reach the surface.", "The depth is that of the axes.")
    if n > 1 and v["spacing"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: more than one pipe needs spacing.", hint="Give the spacing.")
    space = (v["spacing"] or 0.0) / 1000.0
    if n > 1 and space < 2.0 * radius:
        raise scope_error(CALC_ID, "the pipes overlap.", "Give a spacing above the diameter.")
    gap = v["fluid_temperature"] - v["ground_temperature"]
    if v["load"] * gap <= 0.0:
        raise scope_error(
            CALC_ID,
            "heat flows the other way at these temperatures.",
            "Drawing heat needs a fluid colder than the ground.",
        )
    k = v["conductivity"]
    spread = 4.0 * k / (v["density"] * v["specific_heat"]) * v["run_time"] * 3600.0
    now = steady = 0.0
    for m in range(n):
        near = (m * space) ** 2 if m else radius**2
        far = (m * space) ** 2 + 4.0 * depth**2
        count = 2.0 * (n - m) if m else float(n)
        now += count * (_integral(near / spread) - _integral(far / spread))
        steady += count * math.log(far / near)
    share = 1.0 / (4.0 * math.pi * k * n)
    if spread < 100.0 * radius**2:
        ctx.warn("short_run", "The run is too short for a line source: the soil resistance is less exact.")
    if v["load"] < 0.0 and v["fluid_temperature"] < 0.0:
        ctx.warn("frost", "The fluid is below 0 °C: the soil may freeze around the pipes and lift.")
    load = abs(v["load"]) * 1000.0
    length = load * (share * now + v["pipe_resistance"]) / abs(gap)
    out = {
        "pipe_length": length,
        "trench_length": length / n,
        "load_per_length": load / length,
        "soil_resistance": share * now,
        "steady_resistance": share * steady,
    }
    if n > 1:
        out["area"] = space * length
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal ground loop: pipe length for a heat pump or cooling",
        version="1.0.0",
        summary=(
            "Length of pipes laid side by side in a trench or field to draw heat from the ground or give it off, "
            "for a run of given time, from line sources with images above the surface."
        ),
        keywords=(
            "horizontal ground heat exchanger",
            "ground loop length",
            "heat pump ground collector",
            "buried pipes in a trench",
            "ground source heat pump horizontal",
            "slinky trench length",
            "水平地埋管换热器",
            "地源热泵水平埋管",
            "埋管长度计算",
            "地热盘管",
            "土壤源热泵水平管",
        ),
        inputs=(
            Param("load", "Heat given to the ground; negative if it is drawn from the ground.", unit="kW", symbol="Q"),
            temperature(
                "fluid_temperature", "Mean temperature of the fluid in the pipes at the end of the run.", "t_f"
            ),
            temperature(
                "ground_temperature",
                "Undisturbed temperature of the ground at this depth, from mechanical/H-2104.",
                "t_g",
            ),
            positive("run_time", "Time of steady running.", "h", "τ"),
            positive("pipe_diameter", "Outer diameter of the pipes.", "mm", "D"),
            Param(
                "pipe_resistance",
                "Resistance of pipe wall and fluid film times length.",
                unit="m*K/W",
                symbol="R_p",
                hard_min=0.0,
            ),
            positive("depth", "Depth of the pipe axes.", "mm", "h"),
            Param(
                "pipes", "Number of pipes side by side.", unit="1", symbol="n", hard_min=1.0, hard_max=100.0, whole=True
            ),
            positive(
                "spacing",
                "Distance between the axes of neighbouring pipes; needed for more than one.",
                "mm",
                "s",
                required=False,
            ),
            positive("conductivity", "Thermal conductivity of the soil.", "W/(m*K)", "k"),
            positive("density", "Density of the soil.", "kg/m**3", "ρ"),
            positive("specific_heat", "Specific heat of the soil with its water.", "J/(kg*K)", "c"),
        ),
        outputs=(
            Output("pipe_length", "Length of all pipes together.", "m", "L"),
            Output("trench_length", "Length of the trench or field.", "m", "L_t"),
            Output("load_per_length", "Heat per length of pipe.", "W/m", "q_L"),
            Output("soil_resistance", "Resistance of the soil at the end of the run times length.", "m*K/W", "R_s"),
            Output("steady_resistance", "The same after a very long time.", "m*K/W", "R_∞"),
            Output("area", "Area of the field, half a spacing added on both sides.", "m**2", "A"),
        ),
        formulas=(
            "L = |Q|·(R_s + R_p)/|t_f − t_g|, L_t = L/n",
            "R_s = 1/(4·π·k·n)·Σ_i Σ_j [E_1(r_ij²/(4·a·τ)) − E_1(r_ij'²/(4·a·τ))]",
            "r_ii = D/2, r_ij = |i − j|·s, r_ij'² = (|i − j|·s)² + 4·h²",
            "R_∞ = 1/(4·π·k·n)·Σ_i Σ_j ln(r_ij'²/r_ij²)",
            "a = k/(ρ·c), E_1(x) = ∫ e^(−u)/u du from x to ∞",
            "A = n·s·L_t",
        ),
        assumptions=(
            (
                "Each pipe is a line source with the same heat per length in uniform soil; an image keeps the surface "
                "of the ground at its undisturbed temperature."
            ),
            "The heat per length is constant from the start; the mean over the pipes counts.",
        ),
        limitations=(
            "The seasons are contained only through the undisturbed temperature: use that of the end of the run.",
            "Freezing of the soil around the pipes, drying by warm pipes, rain and ground water are left out.",
            (
                "Runs with pauses need less length than steady running; year after year the ground recovers at this "
                "small depth."
            ),
        ),
        sources=(LINES,),
        related=(
            "mechanical/H-2104",
            "mechanical/H-6204",
            "mechanical/P-812",
            "mechanical/H-1202",
        ),
        formula=_formula,
    )
)
