"""mechanical/M-4705 — load sharing between the planets of an epicyclic gear."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._polygon import solve
from ._strength import optional

CALC_ID = "mechanical/M-4705"
SPRINGS = Source(
    title="Planets as springs in parallel",
    license_status="own_derivation",
    note="Each planet path is a spring that a position error loads earlier or later. The turn of the central gear is found from the sum "
    "of the forces; a central gear that floats also moves sideways until the forces have no resultant. Planets that lift off carry nothing.",
)


def _formula(v, ctx):
    errors = [row["error"] for row in v["planets"]]
    n = len(errors)
    mesh, pin = v["mesh_stiffness"], v["pin_stiffness"]
    stiff = mesh if pin is None else mesh * pin / (mesh + pin)
    total = 2e3 * v["torque"] / v["sun_diameter"]
    even = total / n
    size = 3 if v["central_gear"] == "floating" else 1
    if size == 3 and n < 3:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a gear that floats needs at least three planets to hold it.",
            hint="Take central_gear = fixed for two planets.",
        )
    # turning (and, if it floats, moving) of the central gear shifts the contact of planet i by the product with rows[i]
    rows = [[1.0, math.cos(2.0 * math.pi * i / n), math.sin(2.0 * math.pi * i / n)][:size] for i in range(n)]
    x = [even / stiff - min(errors) + max(errors)] + [0.0] * (size - 1)
    goal = [total] + [0.0] * (size - 1)
    active: list[bool] = []
    for _ in range(100):
        now = [sum(a * b for a, b in zip(row, x, strict=True)) + e > 0.0 for row, e in zip(rows, errors, strict=True)]
        if now == active:
            break
        active = now
        used = [(row, e) for row, e, on in zip(rows, errors, active, strict=True) if on]
        matrix = [
            [sum(row[i] * row[j] for row, _ in used) + (1e-9 if i == j else 0.0) for j in range(size)]
            for i in range(size)
        ]
        x = solve(matrix, [goal[i] / stiff - sum(row[i] * e for row, e in used) for i in range(size)])
    forces = [
        max(0.0, stiff * (sum(a * b for a, b in zip(row, x, strict=True)) + e))
        for row, e in zip(rows, errors, strict=True)
    ]
    out = {
        "load_sharing_factor": max(forces) / even,
        "largest_force": max(forces),
        "smallest_force": min(forces),
        "even_force": even,
        "working_planets": float(sum(1 for f in forces if f > 1e-6 * even)),
        "path_stiffness": stiff,
        "even_deflection": even / stiff,
        "error_spread": max(errors) - min(errors),
    }
    for i, force in enumerate(forces[:3], 1):
        out[f"force_{i}"] = force
    if size == 3:
        out["central_shift"] = math.hypot(x[1], x[2])
    if out["working_planets"] < n:
        ctx.warn(
            "planet_unloaded", "At least one planet carries nothing at this torque. Smaller errors or softer pins help."
        )
    if v["allowable_force"] is not None:
        out["utilization"] = 100.0 * max(forces) / v["allowable_force"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "The most loaded planet is above the allowable force.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Planetary gear load sharing factor",
        version="1.0.0",
        summary="Share of the most loaded planet of an epicyclic gear from the position errors and the stiffness, with a fixed or a floating "
        "central gear.",
        keywords=(
            "planet load sharing",
            "load sharing factor K gamma",
            "mesh load factor planetary",
            "planet pin position error",
            "floating sun gear",
            "uneven planet load",
            "均载系数",
            "行星轮均载",
            "太阳轮浮动",
            "行星载荷分配不均",
            "行星轮位置误差",
        ),
        inputs=(
            positive("torque", "Torque of the sun gear.", "N*m", "T"),
            positive("sun_diameter", "Pitch diameter of the sun gear.", "mm", "d"),
            Param(
                "planets",
                "One row for each planet in their order around the sun: how far its tooth contact comes early along the pitch circle; "
                "late is negative.",
                kind="table",
                min_rows=2,
                max_rows=12,
                fields=(
                    Param(
                        "error",
                        "Position error of this planet, early positive.",
                        unit="um",
                        symbol="e_i",
                        default=0.0,
                        default_reason="exact position",
                        hard_min=-1000.0,
                        hard_max=1000.0,
                    ),
                ),
            ),
            positive(
                "mesh_stiffness",
                "Stiffness of one planet path, sun to planet to ring, tangential at the sun.",
                "N/um",
                "c",
            ),
            optional(
                "pin_stiffness", "Stiffness of the planet pin or its flexible mount, referred likewise.", "N/um", "c_p"
            ),
            Param(
                "central_gear",
                "fixed: the central gears are held in bearings; floating: one of them can move sideways without force.",
                kind="choice",
                choices=("fixed", "floating"),
                default="fixed",
                default_reason="on the safe side",
            ),
            optional("allowable_force", "Allowable tangential force of one planet.", "N", "F_zul"),
        ),
        outputs=(
            Output("load_sharing_factor", "Largest planet force over the even share.", "1", "K_γ"),
            Output("largest_force", "Tangential force of the most loaded planet.", "N", "F_max"),
            Output("smallest_force", "Tangential force of the least loaded planet.", "N", "F_min"),
            Output("even_force", "Force with perfect sharing.", "N", "F_m"),
            Output("force_1", "Force of planet 1.", "N", "F_1"),
            Output("force_2", "Force of planet 2.", "N", "F_2"),
            Output("force_3", "Force of planet 3.", "N", "F_3"),
            Output("working_planets", "Planets that carry load.", "1", "N_w"),
            Output("path_stiffness", "Stiffness of one path with its pin.", "N/um", "c_s"),
            Output("even_deflection", "Deflection of one path under its even share.", "um", "f_m"),
            Output("error_spread", "Difference between the earliest and the latest planet.", "um", "Δ e"),
            Output("central_shift", "Sideways movement of the floating gear.", "um", "r_s"),
            Output("utilization", "Largest force over allowable force.", "percent", "U"),
        ),
        formulas=(
            "F_m = 2·T/(N·d), 1/c_s = 1/c + 1/c_p, f_m = F_m/c_s",
            "F_i = c_s·max(0, δ + x·cos θ_i + y·sin θ_i + e_i), θ_i = 2·π·(i − 1)/N",
            "Σ F_i = 2·T/d gives δ; fixed: x = y = 0",
            "floating: Σ F_i·cos θ_i = 0 and Σ F_i·sin θ_i = 0 give x and y, r_s = √(x² + y²)",
            "K_γ = max F_i/F_m",
        ),
        assumptions=(
            "All paths have the same stiffness, and the planets are spaced evenly.",
            "The floating gear moves without friction, and its weight is left out.",
        ),
        limitations=(
            "Slow running only. At speed the mass of the floating gear follows the errors late, and run-out changes the forces every turn.",
            "ISO 6336-1 and AGMA 6123 were not read; their table values of the mesh load factor are not given.",
        ),
        sources=(SPRINGS,),
        related=("mechanical/M-4703", "mechanical/M-4702", "mechanical/M-4707"),
        formula=_formula,
    )
)
