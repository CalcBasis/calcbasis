"""mechanical/H-1306 — rod between two temperatures that exchanges heat along its sides."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    AHTT_FIN,
    FOURIER,
    SECTION_FORMULA,
    SECTION_PARAMS,
    check_thin,
    coefficient,
    fin_parameter,
    fin_section,
    positive,
    scope_error,
    temperature,
)

CALC_ID = "mechanical/H-1306"


def _formula(v, ctx):
    area, perimeter = fin_section(CALC_ID, v)
    h, k, length = v["coefficient"], v["conductivity"], v["length"] / 1000.0
    fluid = v["fluid_temperature"]
    a, b = v["temperature_1"] - fluid, v["temperature_2"] - fluid
    m = fin_parameter(h, perimeter, k, area)
    n = m * length
    if n > 300.0:
        raise scope_error(CALC_ID, "the rod is so long that its ends do not feel each other.", "Use mechanical/H-1301.")
    strength = math.sqrt(h * perimeter * k * area)
    fade, whole = math.exp(-n), -math.expm1(-2.0 * n)

    def sinh(y):  # sinh(m·y) over sinh(m·L)
        return math.exp(m * y - n) * -math.expm1(-2.0 * m * y) / whole

    def profile(x):
        return a * sinh(length - x) + b * sinh(x)

    first = strength * (a * (1.0 + fade**2) - 2.0 * b * fade) / whole
    second = strength * (b * (1.0 + fade**2) - 2.0 * a * fade) / whole
    if a * b <= 0.0:

        def side(x):  # the rod crosses the temperature of the fluid
            return profile(x) * (1.0 if a > 0.0 or (a == 0.0 and b < 0.0) else -1.0)

    else:
        sign = 1.0 if a > 0.0 else -1.0

        def side(x):  # the slope, up to a positive factor
            towards = math.exp(-m * x) + math.exp(m * x - 2.0 * n)
            away = math.exp(m * x - n) + math.exp(-m * x - n)
            return sign * (a * towards - b * away)

    if a == 0.0 or side(0.0) <= 0.0:
        place = 0.0
    elif b == 0.0 or side(length) >= 0.0:
        place = length
    else:
        low, high = 0.0, length
        for _ in range(100):
            middle = (low + high) / 2.0
            if side(middle) > 0.0:
                low = middle
            else:
                high = middle
        place = (low + high) / 2.0
    out = {
        "heat_in_1": first,
        "heat_in_2": second,
        "heat_to_fluid": first + second,
        "plain_conduction": k * area * (a - b) / length,
        "extreme_position": 1000.0 * place,
        "extreme_temperature": fluid + profile(place),
        "fin_number": n,
        "biot": check_thin(ctx, h, area, perimeter, k),
    }
    if v["position"] is not None:
        x = v["position"] / 1000.0
        if x > length:
            raise scope_error(CALC_ID, "the position lies beyond end 2.", "Count it from end 1.")
        out["position_temperature"] = fluid + profile(x)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rod or support between two temperatures with heat exchange along its sides",
        version="1.0.0",
        summary=(
            "Heat that enters a rod, bracket or pipe stub at both ends when its sides give off heat to a fluid, "
            "the temperature along it, and its coldest or hottest place."
        ),
        keywords=(
            "rod between two walls",
            "support bracket heat loss",
            "fin with two root temperatures",
            "strut heat leak convection",
            "conduction along support",
            "两端定温杆",
            "支架漏热",
            "支撑件散热",
            "两端温度不同的肋片",
        ),
        inputs=(
            *SECTION_PARAMS,
            positive("length", "Length from the root to the tip.", "mm", "L"),
            positive("conductivity", "Thermal conductivity of the fin.", "W/(m*K)", "k"),
            coefficient("coefficient", "Surface coefficient along the fin, with radiation.", "h"),
            temperature("temperature_1", "Temperature at end 1.", "t_1"),
            temperature("temperature_2", "Temperature at end 2.", "t_2"),
            temperature("fluid_temperature", "Temperature of the fluid.", "t_f"),
            Param(
                "position",
                "Distance from end 1 at which the temperature is wanted.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("heat_in_1", "Heat flow into the rod at end 1.", "W", "Q_1"),
            Output("heat_in_2", "Heat flow into the rod at end 2.", "W", "Q_2"),
            Output("heat_to_fluid", "Heat flow from the sides to the fluid.", "W", "Q_f"),
            Output("plain_conduction", "Heat flow from end 1 to end 2 with insulated sides.", "W", "Q_k"),
            Output(
                "extreme_position", "Distance from end 1 of the place closest to the fluid temperature.", "mm", "x_e"
            ),
            Output("extreme_temperature", "Temperature at that place.", "degC", "t_e"),
            Output("position_temperature", "Temperature at the position.", "degC", "t_x"),
            Output("fin_number", "m times the length.", "1", "N_L"),
            Output("biot", "Biot number across the section.", "1", "Bi"),
        ),
        formulas=(
            SECTION_FORMULA,
            "m = √(h·P/(k·A_c)), N_L = m·L, M = √(h·P·k·A_c), θ = t − t_f",
            "θ(x) = [θ_1·sinh m(L − x) + θ_2·sinh m·x]/sinh N_L",
            "Q_1 = M·(θ_1·cosh N_L − θ_2)/sinh N_L, Q_2 = M·(θ_2·cosh N_L − θ_1)/sinh N_L",
            "Q_f = Q_1 + Q_2, Q_k = k·A_c·(t_1 − t_2)/L",
            "x_e: θ_1·cosh m(L − x_e) = θ_2·cosh m·x_e, else the end closer to t_f, or θ = 0",
            "Bi = h·A_c/(P·k)",
        ),
        assumptions=("Steady state, constant conductivity and coefficient, one temperature in each cross section.",),
        limitations=("Contact resistances at the ends are not included.",),
        sources=(
            AHTT_FIN,
            FOURIER,
        ),
        related=(
            "mechanical/H-1301",
            "mechanical/H-1006",
            "mechanical/H-1001",
        ),
        formula=_formula,
    )
)
