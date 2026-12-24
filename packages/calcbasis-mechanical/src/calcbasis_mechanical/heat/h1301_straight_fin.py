"""mechanical/H-1301 — straight fin of constant section with four tip conditions."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    AHTT_FIN,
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

CALC_ID = "mechanical/H-1301"


def _formula(v, ctx):
    area, perimeter = fin_section(CALC_ID, v)
    h, k, tip = v["coefficient"], v["conductivity"], v["tip"]
    root, fluid = v["root_temperature"], v["fluid_temperature"]
    if root == fluid:
        raise scope_error(CALC_ID, "root and fluid have the same temperature.", "Give two temperatures.")
    theta = root - fluid
    m = fin_parameter(h, perimeter, k, area)
    strength = math.sqrt(h * perimeter * k * area)
    out = {"fin_parameter": m, "biot": check_thin(ctx, h, area, perimeter, k)}
    x = v["position"] / 1000.0 if v["position"] is not None else None
    if tip == "infinite":
        out["heat_flow"] = strength * theta
        out["end_temperature"] = fluid
        if x is not None:
            out["position_temperature"] = fluid + theta * math.exp(-m * x)
    else:
        if v["length"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: this tip needs the length.", hint="Only an infinite fin has none."
            )
        length = v["length"] / 1000.0
        if x is not None and x > length:
            raise scope_error(CALC_ID, "the position lies beyond the tip.", "Count it from the root.")
        n = m * length
        out["fin_number"] = n
        double = math.exp(-2.0 * n)

        def up(a):  # 2·exp(-n)·cosh(m·a)
            return math.exp(m * a - n) + math.exp(-m * a - n)

        def odd(a):  # 2·exp(-n)·sinh(m·a)
            return math.exp(m * a - n) - math.exp(-m * a - n)

        if tip == "temperature":
            if v["tip_temperature"] is None:
                raise CalcError(
                    "missing_input", f"{CALC_ID}: give tip_temperature.", hint="It is the temperature held at the tip."
                )
            end = v["tip_temperature"] - fluid
            flow = strength * (theta * (1.0 + double) - 2.0 * end * math.exp(-n)) / -math.expm1(-2.0 * n)

            def profile(a):
                return (end * odd(a) + theta * odd(length - a)) / odd(length)

        else:
            film = 0.0
            if tip == "convective":
                film = v["tip_coefficient"] if v["tip_coefficient"] is not None else h
            beta = film / (m * k)
            flow = strength * theta * (beta + math.tanh(n)) / (1.0 + beta * math.tanh(n))

            def profile(a):
                rest = length - a
                return theta * (up(rest) + beta * odd(rest)) / (up(length) + beta * odd(length))

            out["efficiency"] = flow / ((h * perimeter * length + film * area) * theta)
        out["heat_flow"] = flow
        out["end_temperature"] = fluid + profile(length)
        if x is not None:
            out["position_temperature"] = fluid + profile(x)
    if tip != "temperature":
        out["effectiveness"] = out["heat_flow"] / (h * area * theta)
        out["resistance"] = theta / out["heat_flow"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Straight fin of constant section: temperature and heat flow",
        version="1.0.0",
        summary=(
            "Temperature along a plate or pin fin and the heat it gives off, for a tip that is insulated, "
            "convects, is held at a temperature, or is so far away that it does not matter. Also efficiency, "
            "effectiveness and resistance."
        ),
        keywords=(
            "straight fin heat transfer",
            "pin fin temperature",
            "fin tip temperature",
            "convective tip fin",
            "infinitely long fin",
            "等截面直肋",
            "肋片散热量",
            "肋端温度",
            "针肋温度分布",
            "无限长肋",
        ),
        inputs=(
            Param(
                "tip",
                "Condition at the tip.",
                kind="choice",
                choices=("insulated", "convective", "temperature", "infinite"),
            ),
            *SECTION_PARAMS,
            positive("length", "Length from the root to the tip.", "mm", "L", required=False),
            positive("conductivity", "Thermal conductivity of the fin.", "W/(m*K)", "k"),
            coefficient("coefficient", "Surface coefficient along the fin, with radiation.", "h"),
            temperature("root_temperature", "Temperature at the root.", "t_0"),
            temperature("fluid_temperature", "Temperature of the fluid.", "t_f"),
            coefficient(
                "tip_coefficient",
                "Surface coefficient at a convective tip, as along the fin when left out.",
                "h_L",
                required=False,
            ),
            temperature("tip_temperature", "Temperature at which the tip is held.", "t_L", required=False),
            Param(
                "position",
                "Distance from the root at which the temperature is wanted.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("fin_parameter", "Parameter m of the fin.", "1/m", "m"),
            Output("fin_number", "m times the length.", "1", "N_L"),
            Output("heat_flow", "Heat flow into the root.", "W", "Q"),
            Output("end_temperature", "Temperature at the tip.", "degC", "t_e"),
            Output("position_temperature", "Temperature at the position.", "degC", "t_x"),
            Output("efficiency", "Heat flow over that of a fin at root temperature everywhere.", "1", "η_f"),
            Output("effectiveness", "Heat flow over that of the bare root area.", "1", "ε_f"),
            Output("resistance", "Resistance between root and fluid.", "K/W", "R_f"),
            Output("biot", "Biot number across the section.", "1", "Bi"),
        ),
        formulas=(
            SECTION_FORMULA,
            "m = √(h·P/(k·A_c)), N_L = m·L, M = √(h·P·k·A_c), θ = t − t_f",
            (
                "θ/θ_0 = [cosh m(L − x) + β·sinh m(L − x)]/(cosh N_L + β·sinh N_L), β = h_L/(m·k), 0 for an insulated "
                "tip"
            ),
            "θ = [θ_L·sinh m·x + θ_0·sinh m(L − x)]/sinh N_L (tip held at t_L), θ_0·e^(−m·x) (infinite)",
            "Q = M·θ_0·(β + tanh N_L)/(1 + β·tanh N_L) (insulated, convective)",
            "Q = M·(θ_0·cosh N_L − θ_L)/sinh N_L (held), M·θ_0 (infinite)",
            "η_f = Q/[(h·P·L + h_L·A_c)·θ_0], ε_f = Q/(h·A_c·θ_0), R_f = θ_0/Q, Bi = h·A_c/(P·k)",
        ),
        assumptions=("Steady state, constant conductivity and coefficient, one temperature in each cross section.",),
        limitations=(
            ("The coefficient is taken as even along the fin; in a narrow channel the fluid warms up and slows down."),
            "The root of a fin is somewhat colder than the wall between the fins.",
        ),
        sources=(AHTT_FIN,),
        related=(
            "mechanical/H-1302",
            "mechanical/H-1303",
            "mechanical/H-1306",
            "mechanical/V-9402",
        ),
        formula=_formula,
    )
)
