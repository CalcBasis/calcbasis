"""mechanical/J-2409 — masonry shear wall by the simplified method (Eurocode 6, Part 3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_DESIGN_STRENGTH, EC_MATERIAL_FACTOR, EC_PERPENDS, EC_SCOPE, en1996, en1996_3, scope_error

CALC_ID = "mechanical/J-2409"


def _formula(v, ctx):
    length, thickness, force, partial = v["wall_length"], v["wall_thickness"], v["vertical_force"], v["material_factor"]
    ratio = force / (0.5 * length * thickness * v["strength"])
    if ratio > 1.0 + 1e-9:
        raise scope_error(
            CALC_ID, "the vertical force is above 0.5·l·t·f_d, the limit of the method.", "Use mechanical/J-2403."
        )
    offset = max(v["moment"] / force, length / 6.0)
    if offset >= length / 2.0:
        raise scope_error(CALC_ID, "the vertical load acts outside the wall, so it tips over.", "Use a longer wall.")
    area = (length / 2.0 - offset) * thickness
    filled = v["perpend_joints"] == "filled"
    sliding = ((3.0 if filled else 1.5) * area * v["initial_strength"] + 0.4 * force) / partial
    limit = 3.0 * area * (0.065 if filled else 0.045) * v["unit_strength"] / partial
    capacity = min(sliding, limit)
    if v["shear_force"] > capacity:
        ctx.warn("overloaded", "The shear force is above what the wall carries.")
    return {
        "utilization": v["shear_force"] / capacity,
        "capacity": capacity,
        "sliding": sliding,
        "upper_limit": limit,
        "eccentricity": offset,
        "vertical_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Masonry shear wall by the simplified method (Eurocode 6, Part 3)",
        version="1.0.0",
        summary="Shear force that a rectangular masonry wall carries, from the initial shear strength, the vertical load and its eccentricity.",
        keywords=(
            "simplified shear resistance",
            "shear wall",
            "racking",
            "EN 1996-3",
            "剪力墙简化计算",
            "受剪承载力",
            "墙体抗剪",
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
            ),
            Param(
                "vertical_force",
                "Design vertical force in the section; use the smallest one.",
                unit="kN",
                symbol="N_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("moment", "Design moment in the plane of the wall.", unit="kN*m", symbol="M_Ed", hard_min=0.0),
            Param("wall_length", "Length of the wall.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wall_thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "initial_strength",
                "Characteristic initial shear strength (mechanical/J-1103).",
                unit="MPa",
                symbol="f_vk0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unit_strength",
                "Normalised compressive strength of the units (mechanical/J-1102).",
                unit="MPa",
                symbol="f_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_DESIGN_STRENGTH,
            EC_PERPENDS,
            EC_MATERIAL_FACTOR,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Shear force that the wall carries.", "kN", "V_Rd"),
            Output("sliding", "Value from the initial strength and friction.", "kN", "V_s"),
            Output("upper_limit", "Limit from the strength of the units.", "kN", "V_lim"),
            Output("eccentricity", "Eccentricity for the design, at least a sixth of the length.", "m", "e_Ed"),
            Output("vertical_ratio", "Vertical force over the largest one that the method allows.", "1", "u_N"),
        ),
        formulas=(
            "V_Rd = min(V_s, V_lim)",
            "V_s = c_v·(l/2 − e_Ed)·t·f_vk0/γ_M + 0.4·N_Ed/γ_M",
            "V_lim = 3·(l/2 − e_Ed)·t·f_vlt/γ_M",
            "filled joints: c_v = 3, f_vlt = 0.065·f_b; unfilled: 1.5, 0.045·f_b",
            "e_Ed = M_Ed/N_Ed ≥ l/6",
            "u_N = N_Ed/(0.5·l·t·f_d) ≤ 1",
        ),
        assumptions=(
            "The section is a rectangle, and the joints transfer no tension.",
            "General purpose, thin layer or lightweight mortar fills the bed joints.",
        ),
        limitations=(
            EC_SCOPE,
            "Not for shell bedded masonry.",
            "Check the vertical load in the same section as well (mechanical/J-2407).",
        ),
        sources=(
            en1996_3("4.4.2", "Equations 4.10a and 4.10b and their conditions."),
            en1996("3.6.2", "Upper limits of the shear strength for filled and unfilled joints."),
        ),
        related=(
            "mechanical/J-2403",
            "mechanical/J-2407",
            "mechanical/J-2408",
            "mechanical/J-1103",
        ),
        formula=_formula,
    )
)
