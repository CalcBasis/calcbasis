"""mechanical/C-8301 — Vibration of a forging hammer foundation (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive, zero
from ._hammer import REBOUND, G, impact_speed
from ._machine import SCOPE

CALC_ID = "mechanical/C-8301"


def _formula(v, ctx):
    speed = impact_speed(v, CALC_ID)
    weight, k = v["total_weight"], v["stiffness"]
    if v["falling_weight"] >= weight:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the falling parts weigh more than the whole foundation.",
            hint="total_weight holds block, anvil, frame and soil on the base.",
        )
    size, wave = (0.6, 1.6) if v["ground"] == "natural" else (1.0, 1.0)
    move = size * REBOUND[v["work"]] * speed * v["falling_weight"] / math.sqrt(k * weight)
    omega = wave * math.sqrt(k * G / weight)
    edge = move
    if v["offset"] > 0.0:
        side = v["base_side"]
        if side is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: an offset needs base_side.",
                hint="Side of the block in the direction of the offset.",
            )
        edge = move * (1.0 + 3.0 * v["offset"] / side)
        if v["offset"] > 0.05 * side * (1.0 + 1e-9):
            ctx.warn("large_offset", "The offset is more than 5 % of the side (6.1.7).")
    result = {
        "displacement": move * 1e3,
        "edge_displacement": edge * 1e3,
        "acceleration": edge * omega**2,
        "natural_frequency": omega / (2.0 * math.pi),
        "impact_speed_used": speed,
    }
    for limit, name, unit in (
        ("allowed_displacement", "edge_displacement", "mm"),
        ("allowed_acceleration", "acceleration", "m/s²"),
    ):
        if v[limit] is not None:
            use = 100.0 * result[name] / v[limit]
            result[f"{name}_utilization"] = use
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn(f"{name}_too_large", f"The value {result[name]:.4g} {unit} is above the limit.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Vibration of a forging hammer foundation (GB 50040)",
        version="1.0.0",
        summary="Vertical displacement, acceleration and natural frequency of the block foundation of a forging hammer after a blow, also at the edge of an offset block, to GB 50040-2020, 6.1.3 to 6.1.7.",
        keywords=(
            "block below a forging hammer moves",
            "锻锤基础振动多少",
            "forging hammer foundation",
            "hammer foundation",
            "impact machine",
            "drop hammer",
            "vertical vibration",
            "natural frequency",
            "acceleration",
            "GB 50040",
            "锻锤基础",
            "模锻锤",
            "自由锻锤",
            "冲击机器基础",
            "竖向振动位移",
            "振动加速度",
            "固有频率",
            "打击能量",
        ),
        inputs=(
            Param(
                "drive",
                "How the falling weight gets its speed. single_acting: free fall. double_acting: steam or air pushes it. energy: from the blow energy of the maker. given: you enter the speed.",
                kind="choice",
                choices=("single_acting", "double_acting", "energy", "given"),
            ),
            positive("falling_weight", "True weight of the falling parts.", "kN", "G_0"),
            positive("stroke", "Largest stroke.", "m", "H", False),
            positive("steam_pressure", "Largest pressure in the cylinder, double acting.", "kPa", "P_0", False),
            positive("piston_area", "Area of the piston, double acting.", "m**2", "A_0", False),
            positive("blow_energy", "Largest blow energy.", "kJ", "E_1", False),
            positive("impact_speed", "Speed at impact, for given.", "m/s", "v_g", False),
            Param(
                "work",
                "What is forged. die_steel: steel in dies. die_nonferrous: other metals in dies. open: free forging.",
                kind="choice",
                choices=("die_steel", "die_nonferrous", "open"),
            ),
            positive(
                "total_weight",
                "Weight of foundation, anvil, frame and soil on the base. For piles with the piles and soil that move along (C-8005).",
                "kN",
                "G",
            ),
            positive("stiffness", "Vertical stiffness of the ground (C-8002) or of the piles (C-8004).", "kN/m", "K_z"),
            Param(
                "ground",
                "What carries the block. natural: soil, but not rock.",
                kind="choice",
                choices=("natural", "piles"),
            ),
            zero(
                "offset",
                "Distance from the line of the blow to the centre of gravity.",
                "m",
                "e_h",
                "blow and centre of gravity are in one line",
            ),
            positive("base_side", "Side of the block in the direction of the offset.", "m", "b_h", False),
            positive("allowed_displacement", "Allowed amplitude of the foundation.", "mm", "u_a", False),
            positive("allowed_acceleration", "Allowed acceleration of the foundation.", "m/s**2", "a_a", False),
        ),
        outputs=(
            Output("displacement", "Vertical amplitude of the block.", "mm", "u_z"),
            Output("edge_displacement", "Vertical amplitude at the edge.", "mm", "u_ez"),
            Output("acceleration", "Vertical acceleration, at the edge when there is an offset.", "m/s**2", "a_z"),
            Output("natural_frequency", "Natural frequency of the foundation.", "Hz", "f_nz"),
            Output("impact_speed_used", "Speed of the falling parts at impact.", "m/s", "v_0"),
            Output("edge_displacement_utilization", "Displacement over the allowed one.", "percent", "η_u"),
            Output("acceleration_utilization", "Acceleration over the allowed one.", "percent", "η_a"),
        ),
        formulas=(
            "single acting: v_0 = 0.9·√(2·g·H)",
            "double acting: v_0 = 0.65·√(2·g·H·(P_0·A_0 + G_0)/G_0)",
            "energy: v_0 = √(2.2·g·E_1/G_0)",
            "u_z = η_μ·ψ_e·v_0·G_0/√(K_z·G)",
            "u_ez = u_z·(1 + 3·e_h/b_h)",
            "ω_nz = η_λ·√(K_z·g/G), f_nz = ω_nz/(2·π), a_z = u_ez·ω_nz²",
            "natural ground: η_μ = 0.6, η_λ = 1.6; piles: η_μ = η_λ = 1",
            "ψ_e = 0.5 steel in dies, 0.35 other metals in dies, 0.4 free forging, in s/√m",
        ),
        assumptions=(
            "Block, anvil and frame move as one body after the blow.",
            "The factors for natural ground hold for soil; the standard gives none for rock.",
        ),
        limitations=(
            SCOPE,
            "Limits depend on the soil and the size of the hammer. Take them from the standard for allowed vibration or from C-8008.",
            "The blow and the centre of the base must be in one line, also when the centre of gravity is not.",
            "Foundations with springs below the anvil need another method.",
        ),
        sources=(gb50040("6.1.3 to 6.1.7", "Displacement, acceleration, natural frequency, impact speed and offset."),),
        related=(
            "mechanical/C-8302",
            "mechanical/C-8305",
            "mechanical/C-8002",
            "mechanical/C-8004",
            "mechanical/C-8501",
        ),
        formula=_formula,
    )
)
