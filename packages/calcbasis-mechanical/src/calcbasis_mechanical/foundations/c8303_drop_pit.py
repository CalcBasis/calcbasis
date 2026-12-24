"""mechanical/C-8303 — Pit for a drop weight that breaks scrap: vibration (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive

CALC_ID = "mechanical/C-8303"
SCOPE = "Follows GB 50040-2020, 6.2. Simple pits without a workshop above need no such calculation (6.2.2)."
LIMITS = {"1": (8.8, 11.8), "2": (6.9, 8.8), "3": (4.9, 6.9), "4": (4.0, 4.9)}  # m/s²


def _formula(v, ctx):
    ball, drop, total, k = v["drop_weight"], v["drop_height"], v["total_weight"], v["stiffness"]
    if ball >= total:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the falling weight is heavier than the foundation.",
            hint="total_weight counts foundation, anvil and fill, in kN.",
        )
    move = 1.4 * ball * math.sqrt(drop / (total * k))  # m
    omega = math.sqrt(k * 9.80665 / total)
    acceleration = move * omega**2
    low, high = LIMITS[v["soil_class"]]
    limit = v["allowed_acceleration"]
    if limit is None:
        limit = high if v["soil"] == "clay" else low
    use_a, use_u = 100.0 * acceleration / limit, 100.0 * move / 0.0025
    energy = ball * drop
    result = {
        "utilization": max(use_a, use_u),
        "displacement": 1000.0 * move,
        "acceleration": acceleration,
        "natural_frequency": omega / (2.0 * math.pi),
        "allowed_displacement": 2.5,
        "allowed_acceleration_used": limit,
        "energy": energy,
        "least_iron_layer": 1.0 if energy <= 1200.0 * (1.0 + 1e-9) else 1.5,
    }
    if use_u > 100.0 * (1.0 + 1e-9):
        ctx.warn("moves_too_much", f"The foundation moves {1000 * move:.4g} mm; allowed are 2.5 mm.")
    if use_a > 100.0 * (1.0 + 1e-9):
        ctx.warn("shakes_too_much", f"The acceleration of {acceleration:.4g} m/s² is above {limit:.4g} m/s².")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pit for a drop weight that breaks scrap: vibration (GB 50040)",
        version="1.0.0",
        summary="Displacement, natural frequency and acceleration of the foundation of a pit where a falling weight breaks scrap iron, against the limits for the soil class, with the least layer of iron below the anvil, to GB 50040-2020, 6.2.",
        keywords=(
            "drop weight",
            "drop ball",
            "scrap breaking",
            "impact foundation",
            "vibration",
            "machine foundation",
            "foundry",
            "落锤",
            "破碎坑",
            "落锤基础",
            "冲击振动",
            "容许振动加速度",
            "动力机器基础",
            "GB 50040",
        ),
        inputs=(
            positive("drop_weight", "Weight of the falling ball or block.", "kN", "G_0"),
            positive("drop_height", "Height of the fall.", "m", "H"),
            positive("total_weight", "Weight of foundation, anvil plates and fill together.", "kN", "G"),
            positive("stiffness", "Vertical stiffness of the soil below the foundation (C-8002).", "kN/m", "K_z"),
            Param(
                "soil_class",
                "Class of the soil below the base (GB 50040, Table 3.3.5).",
                kind="choice",
                choices=("1", "2", "3", "4"),
            ),
            Param(
                "soil",
                "Kind of soil. Clay allows the upper value of the range, sand the lower one.",
                kind="choice",
                choices=("clay", "sand"),
                default="sand",
                default_reason="the lower limit is on the safe side",
            ),
            positive(
                "allowed_acceleration", "Own limit of the acceleration in place of Table 6.2.6.", "m/s**2", "a_u", False
            ),
        ),
        outputs=(
            Output("utilization", "Larger of displacement and acceleration over their limits.", "percent", "η"),
            Output("displacement", "Largest vertical displacement.", "mm", "u_z"),
            Output("acceleration", "Largest acceleration.", "m/s**2", "a"),
            Output("natural_frequency", "Natural frequency.", "Hz", "f_nz"),
            Output("allowed_displacement", "Allowed displacement.", "mm", "u_a"),
            Output("allowed_acceleration_used", "Allowed acceleration.", "m/s**2", "a_a"),
            Output("energy", "Energy of a blow.", "kJ", "E_0"),
            Output("least_iron_layer", "Least thickness of the scrap iron below the anvil plates.", "m", "h_f"),
        ),
        formulas=(
            "u_z = 1.4·G_0·√(H/(G·K_z))",
            "ω_nz = √(K_z·g/G), f_nz = ω_nz/(2·π)",
            "a = u_z·ω_nz²",
            "η = max(u_z/2.5 mm, a/a_a)",
            "E_0 = G_0·H, h_f = 1.0 m up to 1200 kJ, else 1.5 m",
        ),
        assumptions=(
            "The weight falls freely and on the middle of the pit.",
            "The foundation moves as one stiff body on springs.",
        ),
        limitations=(
            SCOPE,
            "The formula needs m for the displacement: with kN, m and kN/m it gives the displacement in m.",
            "On loose or wet fine sand and silt and on soft clay the ground must be improved first (6.2.4).",
            "The walls of the pit have their own rules for thickness and bars (6.2.7 to 6.2.9): 300 to 600 mm with a net on each face for round pits.",
            "Buildings and machines near by need their own check (C-8501).",
        ),
        sources=(gb50040("6.2.3, 6.2.5 and 6.2.6", "Layer of iron, vibration and its limits."),),
        related=(
            "mechanical/C-8301",
            "mechanical/C-8002",
            "mechanical/C-8501",
        ),
        formula=_formula,
    )
)
