"""mechanical/H-1205 — steady temperature in a rectangular section."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-1205"


SERIES = own(
    "Series for a rectangle with given side temperatures and a heat source",
    "Derived by separation of the variables of the equation of conduction, one side at a time, and added up.",
)


def _side(x: float, y: float, a: float, b: float) -> float:
    """Share of the side y = b in the temperature at (x, y)."""
    total, n = 0.0, 1
    while True:
        w = n * math.pi / a
        decay = math.exp(-w * (b - y))
        total += 4.0 / (n * math.pi) * math.sin(w * x) * decay * math.expm1(-2.0 * w * y) / math.expm1(-2.0 * w * b)
        if decay < 1e-14:
            return total
        n += 2


def _source(x: float, y: float, a: float, b: float) -> float:
    """Rise for q_v/k = 1."""
    if a > b:
        x, y, a, b = y, x, b, a
    total, n = x * (a - x) / 2.0, 1
    while n < 4000:
        w = n * math.pi / a
        near = (math.exp(-w * y) + math.exp(-w * (b - y))) / (1.0 + math.exp(-w * b))
        term = 4.0 * a**2 / (n * math.pi) ** 3 * near
        total -= term * math.sin(w * x)
        if term < 1e-15 * a**2:
            break
        n += 2
    return total


def _formula(v, ctx):
    a, b, x, y = (v[n] / 1000.0 for n in ("width", "height", "point_x", "point_y"))
    edge = 0.001 * min(a, b) * (1.0 - 1e-9)
    if min(x, y, a - x, b - y) < edge:
        raise scope_error(
            CALC_ID,
            "the point lies outside the section or on its edge.",
            "Keep 0.1 % of the shorter side from the sides.",
        )
    if max(a, b) > 1000.0 * min(a, b):
        raise scope_error(CALC_ID, "one side is over 1000 times the other.", "Use a plane wall, mechanical/H-1001.")
    if v["heat_source"] > 0.0 and v["conductivity"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: a heat source needs conductivity.", hint="Give the conductivity.")
    ratio = v["heat_source"] * 1000.0 / v["conductivity"] if v["heat_source"] > 0.0 else 0.0
    sides = [v[f"{n}_temperature"] for n in ("left", "right", "lower", "upper")]

    def at(px: float, py: float) -> float:
        shares = (_side(b - py, a - px, b, a), _side(py, px, b, a), _side(a - px, b - py, a, b), _side(px, py, a, b))
        return sum(w * t for w, t in zip(shares, sides, strict=True)) + ratio * _source(px, py, a, b)

    return {
        "temperature": at(x, y),
        "centre_temperature": at(a / 2.0, b / 2.0),
        "source_rise": ratio * _source(x, y, a, b),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rectangular bar with four side temperatures: temperature at any point",
        version="1.0.0",
        summary=(
            "Steady temperature at a point and in the middle of a long bar of rectangular section whose four "
            "sides each have their own temperature, with or without heat set free inside."
        ),
        keywords=(
            "two dimensional conduction rectangle",
            "temperature in a rectangular bar",
            "steady 2D temperature field",
            "busbar inside temperature",
            "four side temperatures",
            "矩形截面温度场",
            "二维稳态导热",
            "方形截面中心温度",
            "四边定温",
            "有内热源的矩形截面",
        ),
        inputs=(
            positive("width", "Width of the section.", "mm", "a"),
            positive("height", "Height of the section.", "mm", "b"),
            temperature("left_temperature", "Temperature of the left side.", "t_l"),
            temperature("right_temperature", "Temperature of the right side.", "t_r"),
            temperature("lower_temperature", "Temperature of the lower side.", "t_u"),
            temperature("upper_temperature", "Temperature of the upper side.", "t_o"),
            Param("point_x", "Distance of the point from the left side.", unit="mm", symbol="x", hard_min=0.0),
            Param("point_y", "Distance of the point from the lower side.", unit="mm", symbol="y", hard_min=0.0),
            Param(
                "heat_source",
                "Heat set free per volume.",
                unit="kW/m**3",
                symbol="q_v",
                hard_min=0.0,
                default=0.0,
                default_reason="no heat set free inside",
            ),
            positive(
                "conductivity", "Thermal conductivity; needed with a heat source.", "W/(m*K)", "k", required=False
            ),
        ),
        outputs=(
            Output("temperature", "Temperature at the point.", "degC", "t_P"),
            Output("centre_temperature", "Temperature in the middle of the section.", "degC", "t_c"),
            Output("source_rise", "Part of the temperature at the point that comes from the heat source.", "K", "Δt_q"),
        ),
        formulas=(
            "t_P = w_l·t_l + w_r·t_r + w_u·t_u + w_o·t_o + Δt_q",
            "w_o = Σ 4/(n·π)·sin(n·π·x/a)·sinh(n·π·y/a)/sinh(n·π·b/a), n = 1, 3, 5, …",
            "w_u, w_l, w_r: the same with the sides exchanged, w_l + w_r + w_u + w_o = 1",
            "Δt_q = q_v/(2·k)·[x·(a − x) − Σ 8·a²/(n·π)³·sin(n·π·x/a)·cosh(n·π·(y − b/2)/a)/cosh(n·π·b/(2·a))]",
            "t_c = t_P at x = a/2, y = b/2",
        ),
        assumptions=("The bar is long, uniform and in steady state; each side has one temperature.",),
        limitations=(
            (
                "Two sides of different temperature make a jump at their corner: the heat flow through the sides has "
                "no finite value there and is not given."
            ),
            "For sides cooled by a fluid give the temperature of the surface, not that of the fluid.",
            "The point has to keep 0.1 % of the shorter side away from the sides.",
        ),
        sources=(SERIES,),
        related=(
            "mechanical/H-1001",
            "mechanical/H-1101",
            "mechanical/H-1104",
            "mechanical/H-2007",
        ),
        formula=_formula,
    )
)
