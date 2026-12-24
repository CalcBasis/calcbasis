"""mechanical/R-5408 — Outriggers of a tall building: sway and best level."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-5408"


def core_turn(x, height, load, kind):
    """Turn of the free core between the level x below the top and the base, times E·I"""
    if kind == "uniform":
        return load * (height**3 - x**3) / 6.0
    # triangle: load at the top, zero at the base; moment load·(x²/2 − x³/(6·height))
    return load * ((height**3 - x**3) / 6.0 - (height**4 - x**4) / (24.0 * height))


def restraint(levels, height, load, kind, core, columns, arms):
    """Moments of the outriggers at the levels x below the top. core, columns and arms are the softness of each part."""
    pull = [core * core_turn(x, height, load, kind) for x in levels]
    soft = [[(core + columns) * (height - max(x, y)) + (arms if x == y else 0.0) for y in levels] for x in levels]
    if len(levels) == 1:
        return [pull[0] / soft[0][0]]
    (a, b), (c, d) = soft
    base = a * d - b * c
    return [(pull[0] * d - pull[1] * b) / base, (pull[1] * a - pull[0] * c) / base]


def _formula(v, ctx):
    height, load, kind = v["height"], v["wind_load"], v["load_shape"]
    first, second = v["upper_level"], v["lower_level"]
    if first > height or (second is not None and second >= first):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the levels do not fit.",
            hint="Both are heights above the base: base < lower_level < upper_level ≤ height.",
        )
    core = 1.0 / (v["core_modulus"] * 1e6 * v["core_inertia"])
    arm = v["column_distance"]
    columns = 2.0 / (v["column_modulus"] * 1e6 * v["column_area"] * arm**2)
    arms = v["outrigger_softness"]
    levels = [height - first] + ([height - second] if second is not None else [])
    taken = restraint(levels, height, load, kind, core, columns, arms)
    if kind == "uniform":
        base, free = load * height**2 / 2.0, load * height**4 * core / 8.0
    else:
        base, free = load * height**2 / 3.0, 11.0 * load * height**4 * core / 120.0

    def saved(xs, ms):
        return sum(m * (height**2 - x**2) for x, m in zip(xs, ms, strict=True)) * core / 2.0

    # best single level: the saving is smooth over the height with one peak
    low, high = 0.0, height
    for _ in range(100):
        one, two = low + (high - low) / 3.0, high - (high - low) / 3.0
        gain = [saved([x], restraint([x], height, load, kind, core, columns, arms)) for x in (one, two)]
        low, high = (one, high) if gain[0] < gain[1] else (low, two)
    best = (low + high) / 2.0
    best_saving = saved([best], restraint([best], height, load, kind, core, columns, arms))
    sway = free - saved(levels, taken)

    def outer(x):
        return load * x**2 / 2.0 if kind == "uniform" else load * (x**2 / 2.0 - x**3 / (6.0 * height))

    left = base - sum(taken)
    peaks = [abs(left)]
    total = 0.0
    for x, m in zip(levels, taken, strict=True):
        peaks += [abs(outer(x) - total), abs(outer(x) - total - m)]
        total += m
    result = {
        "sway": 1000.0 * sway,
        "free_sway": 1000.0 * free,
        "sway_saving": 100.0 * (1.0 - sway / free),
        "sway_ratio": height / sway,
        "upper_moment": taken[0],
        "base_moment": left,
        "free_base_moment": base,
        "largest_core_moment": max(peaks),
        "column_force": sum(taken) / arm,
        "upper_column_force": taken[0] / arm,
        "best_level": height - best,
        "best_sway": 1000.0 * (free - best_saving),
    }
    if second is not None:
        result["lower_moment"] = taken[1]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Outriggers of a tall building: sway and best level",
        version="1.0.0",
        summary="Moments that one or two outriggers take from the core of a tall building under wind, the moment and the sway that are left, the forces in the outer columns, and the best level of a single outrigger.",
        keywords=(
            "outrigger",
            "belt truss",
            "core",
            "tall building",
            "best level",
            "伸臂桁架",
            "加强层",
            "核心筒",
            "最优位置",
            "框架-核心筒",
        ),
        inputs=(
            positive("height", "Height of the building.", "m", "H"),
            positive(
                "wind_load", "Wind load per metre of height. For the triangle it is the value at the top.", "kN/m", "w"
            ),
            Param(
                "load_shape",
                "uniform: even over the height. triangle: zero at the base and largest at the top.",
                kind="choice",
                choices=("uniform", "triangle"),
                default="uniform",
                default_reason="the usual first step",
            ),
            positive("core_modulus", "Elastic modulus of the core.", "GPa", "E"),
            positive("core_inertia", "Second moment of area of the core.", "m**4", "I"),
            positive("column_modulus", "Elastic modulus of the outer columns.", "GPa", "E_c"),
            positive("column_area", "Area of the outer columns on one side that the outriggers reach.", "m**2", "A_c"),
            positive("column_distance", "Distance between the outer columns of both sides.", "m", "d"),
            positive("upper_level", "Height of the upper or only outrigger above the base.", "m", "z_1"),
            positive("lower_level", "Height of a second outrigger above the base.", "m", "z_2", False),
            zero(
                "outrigger_softness",
                "Turn of the outrigger for a unit moment. For arms of the stiffness E·I_o it is d/(12·E·I_o), with I_o made larger for the stiff part inside the core.",
                "rad/(kN*m)",
                "s_o",
                "stiff outriggers",
            ),
        ),
        outputs=(
            Output("sway", "Sway at the top.", "mm", "Δ"),
            Output("free_sway", "Sway of the core alone.", "mm", "Δ_0"),
            Output("sway_saving", "Part of the sway that the outriggers save.", "percent", "p_Δ"),
            Output("sway_ratio", "Height over the sway.", "1", "n_Δ"),
            Output("upper_moment", "Moment that the upper outrigger takes from the core.", "kN*m", "M_1"),
            Output("lower_moment", "Moment that the lower outrigger takes from the core.", "kN*m", "M_2"),
            Output("base_moment", "Moment left in the core at its base.", "kN*m", "M_b"),
            Output("free_base_moment", "Moment at the base without outriggers.", "kN*m", "M_0"),
            Output(
                "largest_core_moment", "Largest moment of the core over the height, without its sign.", "kN*m", "M_max"
            ),
            Output("column_force", "Force in the outer columns of one side at the base.", "kN", "N"),
            Output("upper_column_force", "Force in these columns between both outriggers.", "kN", "N_1"),
            Output("best_level", "Best height of a single outrigger against sway.", "m", "z_opt"),
            Output("best_sway", "Sway with a single outrigger there.", "mm", "Δ_opt"),
        ),
        formulas=(
            "S = 1/(E·I), S_1 = 2/(E_c·A_c·d²), x = H − z",
            "Σ_j M_j·[(S + S_1)·(H − max(x_i, x_j))] + s_o·M_i = S·θ_i",
            "uniform: θ_i = w·(H³ − x_i³)/6; triangle: θ_i = w·[(H³ − x_i³)/6 − (H⁴ − x_i⁴)/(24·H)]",
            "Δ_0 = w·H⁴·S/8 uniform, 11·w·H⁴·S/120 triangle",
            "Δ = Δ_0 − S/2·Σ M_i·(H² − x_i²)",
            "M_0 = w·H²/2 uniform, w·H²/3 triangle, M_b = M_0 − Σ M_i",
            "N = Σ M_i/d, N_1 = M_1/d",
            "z_opt: Δ with one outrigger is smallest",
        ),
        assumptions=(
            "The core is fixed at its base and has the same section over the height. The outer columns have the same area over the height.",
            "The outer columns have hinges at the outriggers, so they carry only axial forces. The floors carry no moment.",
            "The core turns by the shear strain only a little, and that is left out.",
        ),
        limitations=(
            "Follows the theory of beams with elastic restraints. No code value is used.",
            "An outrigger makes the storey stiff and strong all at once. In earthquakes, JGJ 3 has extra rules for such storeys.",
            "Different shortening of core and columns under the dead load also brings large forces into the outriggers.",
            "The best level is for the sway alone. The best level for the base moment lies lower.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-5304",
            "mechanical/R-9501",
            "mechanical/R-9502",
        ),
        formula=_formula,
    )
)
