"""mechanical/J-2403 — masonry shear wall (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_MATERIAL_FACTOR, EC_PERPENDS, EC_SCOPE, ec_shear_strength, en1996, scope_error

CALC_ID = "mechanical/J-2403"


def _formula(v, ctx):
    length, thickness, force = v["wall_length"], v["wall_thickness"], v["vertical_force"]
    offset = v["moment"] / force
    if offset >= length / 2.0:
        raise scope_error(
            CALC_ID,
            "the vertical load acts outside the wall, so it tips over.",
            "Use more vertical load, a longer wall or reinforced masonry.",
        )
    whole = offset <= length / 6.0
    compressed = length if whole else 3.0 * (length / 2.0 - offset)
    stress = force / (thickness * compressed)
    strength, _ = ec_shear_strength(v["initial_strength"], stress, v["unit_strength"], v["perpend_joints"])
    capacity = strength / v["material_factor"] * thickness * compressed
    if v["shear_force"] > capacity:
        ctx.warn("overloaded", "The shear force is above what the wall carries.")
    return {
        "utilization": v["shear_force"] / capacity,
        "capacity": capacity,
        "compressed_length": compressed,
        "mean_stress": stress,
        "shear_strength": strength,
        "edge_stress": stress * (1.0 + 6.0 * offset / length) if whole else 2.0 * stress,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Masonry shear wall (Eurocode 6)",
        version="1.0.0",
        summary="Horizontal force that a rectangular masonry wall carries in its plane, on the part of its length that stays in compression.",
        keywords=(
            "shear wall",
            "racking",
            "shear resistance",
            "compressed length",
            "剪力墙",
            "受剪承载力",
            "墙体抗侧",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "shear_force",
                "Design horizontal force in the plane of the wall.",
                unit="kN",
                symbol="V_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vertical_force",
                "Design vertical load on the wall, the smallest that acts together with the shear force.",
                unit="kN",
                symbol="N_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Design moment in the plane of the wall at the section.",
                unit="kN*m",
                symbol="M_Ed",
                hard_min=0.0,
            ),
            Param("wall_length", "Length of the wall.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wall_thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "initial_strength",
                "Initial shear strength of the masonry (mechanical/J-1103).",
                unit="MPa",
                symbol="f_vk0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unit_strength",
                "Normalised mean compressive strength of the units.",
                unit="MPa",
                symbol="f_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_PERPENDS,
            EC_MATERIAL_FACTOR,
        ),
        outputs=(
            Output("utilization", "Shear force over the capacity.", "1", "u"),
            Output("capacity", "Shear force that the wall carries.", "kN", "V_Rd"),
            Output("compressed_length", "Length of the wall in compression.", "m", "l_c"),
            Output("mean_stress", "Mean pressure over that length.", "MPa", "σ_d"),
            Output("shear_strength", "Characteristic shear strength.", "MPa", "f_vk"),
            Output("edge_stress", "Largest pressure at the edge of the wall.", "MPa", "σ_max"),
        ),
        formulas=(
            "V_Ed ≤ V_Rd = f_vk/γ_M·t·l_c",
            "l_c = l for e ≤ l/6, 3·(l/2 − e) for e > l/6, e = M_Ed/N_Ed",
            "f_vk = f_vk0 + 0.4·σ_d ≤ 0.065·f_b (filled), 0.5·f_vk0 + 0.4·σ_d ≤ 0.045·f_b (unfilled)",
            "σ_d = N_Ed/(t·l_c)",
        ),
        assumptions=(
            "The pressure runs in a straight line over the length of the wall, without tension.",
            "The shear stress is even over the compressed length.",
        ),
        limitations=(
            EC_SCOPE,
            "Flanges from cross walls are left out, which is safe; if you count them, check the upright joint between wall and flange too.",
            "The edge pressure is for information. Check the wall for vertical load as well (mechanical/J-2401).",
            "Not for earthquakes; EN 1998-1 has further rules.",
        ),
        sources=(
            en1996("6.2", "Equations 6.12 and 6.13, compressed part of the wall."),
            en1996("3.6.2", "Shear strength, equations 3.5 and 3.6."),
        ),
        related=(
            "mechanical/J-1103",
            "mechanical/J-2401",
            "mechanical/J-2203",
            "mechanical/J-2404",
        ),
        formula=_formula,
    )
)
