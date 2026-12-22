"""mechanical/M-3314 — squeeze film between parallel plates."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._film import rp1255, viscosity

CALC_ID = "mechanical/M-3314"
NEEDED = {"disc": ("diameter",), "ring": ("diameter", "inner_diameter"), "rectangle": ("length", "width")}
SERIES = Source(
    title="Squeeze film under a ring and a rectangular plate",
    license_status="own_derivation",
    note="The pressure follows ∇²p = −12·μ·V/h³ with p = 0 at the edges, the same equation as for the torsion of a bar. "
    "The ring has a closed solution, the rectangle the known cosine series of the torsion of a rectangular bar.",
)


def _shape(v) -> tuple[float, float, float]:
    """(K, area, peak over mean pressure) with F = K·μ·V/h³; SI units."""
    shape = v["shape"]
    for name in NEEDED[shape]:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for the shape {shape}.",
                hint=f"Give {' and '.join(NEEDED[shape])}.",
            )
    if shape == "rectangle":
        short, long = sorted((v["length"] / 1e3, v["width"] / 1e3))
        odd = range(1, 40, 2)
        turn = [n * math.pi * long / (2.0 * short) for n in odd]
        share = 1.0 - 192.0 * short / (math.pi**5 * long) * sum(
            math.tanh(x) / n**5 for n, x in zip(odd, turn, strict=True)
        )
        # 1/cosh is zero beyond 700 and would overflow there.
        middle = 1.0 - 32.0 / math.pi**3 * sum(
            (-1) ** (n // 2) / (n**3 * math.cosh(x)) for n, x in zip(odd, turn, strict=True) if x < 700.0
        )
        return share * short**3 * long, short * long, 1.5 * middle / share
    outer = v["diameter"] / 2e3
    if shape == "disc":
        return 1.5 * math.pi * outer**4, math.pi * outer**2, 2.0
    inner = v["inner_diameter"] / 2e3
    if inner >= outer:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the hole is not smaller than the ring.",
            hint="Give inner_diameter below diameter.",
        )
    log, band = math.log(outer / inner), outer**2 - inner**2
    factor = 1.5 * math.pi * (outer**4 - inner**4 - band**2 / log)
    place = band / (2.0 * log)
    peak = 3.0 * (outer**2 - place - band * math.log(outer / math.sqrt(place)) / log)
    return factor, math.pi * band, peak * math.pi * band / factor


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "end_film", "time")
    factor, area, peak = _shape(v)
    load, eta, start = v["load"] * 1e3, v["viscosity"] / 1e3, v["start_film"] / 1e6
    rate = 2.0 * load / (eta * factor)
    if given == "end_film":
        end = v["end_film"] / 1e6
        if end >= start:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the end film is not thinner than the start film.",
                hint="Give end_film below start_film; the load squeezes the oil out.",
            )
        time = (1.0 / end**2 - 1.0 / start**2) / rate
    else:
        time = v["time"]
        end = 1.0 / math.sqrt(1.0 / start**2 + rate * time)
    return {
        "squeeze_time": time,
        "film_thickness": end * 1e6,
        "start_speed": rate / 2.0 * start**3 * 1e3,
        "end_speed": rate / 2.0 * end**3 * 1e3,
        "mean_pressure": load / area / 1e6,
        "peak_pressure": peak * load / area / 1e6,
        "shape_factor": factor * 1e12,
    }


def _size(name: str, text: str, symbol: str) -> Param:
    return positive(name, text, "mm", symbol, required=False)


register(
    Calculation(
        id=CALC_ID,
        name="Squeeze film between parallel plates",
        version="1.0.0",
        summary="Time in which a load squeezes the oil between two parallel faces down to a given film, or the film that is left "
        "after a given time, with the speed of approach and the pressures.",
        keywords=(
            "squeeze film",
            "squeeze film time",
            "oil squeezed out",
            "parallel plates approach",
            "挤压油膜",
            "挤压膜",
            "油膜挤出时间",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the face.",
                kind="choice",
                choices=("disc", "ring", "rectangle"),
                default="disc",
                default_reason="the most common shape",
            ),
            positive("load", "Constant load that presses the faces together.", "kN", "F"),
            viscosity("Dynamic viscosity of the oil."),
            positive("start_film", "Thickness of the film at the start.", "um", "h_1"),
            positive("end_film", "Film at the end. Give either end_film or time.", "um", "h_2", required=False),
            positive("time", "Time under load, in place of the end film.", "s", "t", required=False),
            _size("diameter", "Outside diameter of the disc or ring.", "D"),
            _size("inner_diameter", "Diameter of the hole of the ring.", "d"),
            _size("length", "Length of the rectangle.", "L"),
            _size("width", "Width of the rectangle.", "B"),
        ),
        outputs=(
            Output("squeeze_time", "Time from the start film to the end film.", "s", "t_s"),
            Output("film_thickness", "Film at the end.", "um", "h_e"),
            Output("start_speed", "Speed of approach at the start.", "mm/s", "V_1"),
            Output("end_speed", "Speed of approach at the end.", "mm/s", "V_2"),
            Output("mean_pressure", "Load over area.", "MPa", "p_m"),
            Output("peak_pressure", "Highest pressure in the film.", "MPa", "p_max"),
            Output("shape_factor", "Load factor of the face.", "mm**4", "K"),
        ),
        formulas=(
            "F = K·μ·V/h³, t_s = μ·K/(2·F)·(1/h_2² − 1/h_1²)",
            "h_e = 1/√(1/h_1² + 2·F·t/(μ·K))",
            "disc: K = 3·π·R⁴/2, p_max = 2·p_m, R = D/2",
            "ring: K = 3·π/2·[R⁴ − r⁴ − (R² − r²)²/ln(R/r)], r = d/2",
            "rectangle: K = a³·b·[1 − 192·a/(π⁵·b)·Σ tanh(n·π·b/(2·a))/n⁵]",
            "a = min(L, B), b = max(L, B), n = 1, 3, 5, ...",
        ),
        assumptions=(
            "The faces stay flat and parallel, the load is constant and the oil can leave freely at all edges.",
            "Laminar flow of an oil with constant viscosity; the mass of the parts plays no role.",
            "The ring lets the oil out at the hole and at the outside.",
        ),
        limitations=(
            "At very thin films the roughness carries part of the load and the real faces touch earlier.",
            "Vibrating loads and pulling the faces apart, where the oil film can break, are not covered.",
        ),
        sources=(
            rp1255(
                "sections 13.1 and 13.3, equations 13-13 and 13-44 to 13-45",
                "Parallel plates of infinite width and circular plate.",
            ),
            SERIES,
        ),
        related=("mechanical/M-3401", "mechanical/M-3301"),
        formula=_formula,
    )
)
