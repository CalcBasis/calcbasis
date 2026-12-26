"""mechanical/N-7008 — pipe length and loops of floor heating."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_142, WATER, own, scope_error

CALC_ID = "mechanical/N-7008"


def _formula(v, ctx):
    area, spacing, lead, longest = v["area"], v["spacing"] / 1000.0, v["lead_length"], v["longest_loop"]
    if lead >= longest:
        raise scope_error(CALC_ID, "the leads alone are longer than a loop may be.", "Move the manifold closer.")
    exact = area / (spacing * (longest - lead))
    if exact > 1e6:
        raise scope_error(CALC_ID, "more than a million loops are needed.", "Check the area and the spacing.")
    loops = max(math.ceil(exact - 1e-9), 1)
    length = area / (loops * spacing) + lead
    heat = area * (v["heat_flux"] + v["downward_flux"])
    flow = heat / (WATER * v["temperature_drop"])
    velocity = flow / (995.0 * math.pi / 4.0 * (v["inner_diameter"] / 1000.0) ** 2 * loops)
    if velocity < 0.25:
        ctx.warn("slow_water", "The water is slower than 0.25 m/s: air can collect in the pipes.")
    if loops > 8:
        ctx.warn("many_loops", "More than 8 loops: use more than one manifold.")
    return {
        "loops": loops,
        "loop_length": length,
        "total_length": loops * length,
        "heat": heat,
        "flow": 3600.0 * flow,
        "velocity": velocity,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Floor heating: pipe length, loops and water flow",
        version="1.0.0",
        summary=(
            "Length of the pipe of a radiant floor from the area and the spacing, the number of loops that keeps "
            "each below its longest length, and the flow and velocity of the water."
        ),
        keywords=(
            "underfloor heating pipe length",
            "number of loops",
            "floor heating flow rate",
            "pipe spacing",
            "manifold circuits",
            "地暖管长度",
            "环路数",
            "地暖水流量",
            "分集水器环路",
            "管间距",
        ),
        inputs=(
            Param("area", "Floor area with pipes.", unit="m**2", symbol="F_r", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "spacing", "Distance between the pipes.", unit="mm", symbol="s_p", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "lead_length",
                "Pipe from the manifold to the area and back, for each loop.",
                unit="m",
                symbol="l_a",
                hard_min=0.0,
                default=0.0,
                default_reason="manifold at the area",
            ),
            Param(
                "longest_loop",
                "Longest length of one loop.",
                unit="m",
                symbol="l_max",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=120.0,
                default_reason="clause 3.5.5 of JGJ 142-2012",
            ),
            Param(
                "heat_flux", "Heat per area upwards.", unit="W/m**2", symbol="q", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "downward_flux",
                "Heat per area downwards.",
                unit="W/m**2",
                symbol="q_u",
                hard_min=0.0,
                default=0.0,
                default_reason="none",
            ),
            Param(
                "temperature_drop",
                "Difference between flow and return of the water.",
                unit="delta_degC",
                symbol="Δt",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_diameter",
                "Inner diameter of the pipe.",
                unit="mm",
                symbol="d_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("loops", "Number of loops.", "1", "n_l"),
            Output("loop_length", "Length of each loop with its leads.", "m", "l_1"),
            Output("total_length", "Length of all pipes.", "m", "L_t"),
            Output("heat", "Heat of the water, upwards and downwards.", "W", "Q_t"),
            Output("flow", "Mass flow of the water in all loops.", "kg/h", "G"),
            Output("velocity", "Velocity of the water in the pipe.", "m/s", "v"),
        ),
        formulas=(
            "n_l = ⌈F_r/[s_p·(l_max − l_a)]⌉",
            "l_1 = F_r/(n_l·s_p) + l_a",
            "L_t = n_l·l_1",
            "Q_t = F_r·(q + q_u)",
            "G = 3600·Q_t/(4187·Δt)",
            "v = 4·G/(3600·995·π·d_i²·n_l)",
        ),
        assumptions=(
            "All loops have the same length.",
            "Water has 4187 J/(kg·K) and 995 kg/m³.",
            "Heat of the leads is not counted apart.",
        ),
        limitations=(
            ("JGJ 142 asks for at least 0.25 m/s, so that the water carries the air along; a warning appears below."),
            "JGJ 142 recommends at most 8 loops on one manifold; a warning appears above.",
            "For the pressure loss use the length of one loop in a calculation for pipes.",
        ),
        sources=(
            JGJ_142,
            own("Geometry and heat balance", "One metre of pipe serves an area of one metre times the spacing."),
        ),
        related=(
            "mechanical/N-7004",
            "mechanical/N-7006",
            "mechanical/N-7003",
        ),
        formula=_formula,
    )
)
