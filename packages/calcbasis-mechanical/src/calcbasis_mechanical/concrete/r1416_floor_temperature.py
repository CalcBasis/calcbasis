"""mechanical/R-1416 — Forces in a frame when its floor shortens or grows."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    gb50010,
    statics,
)

CALC_ID = "mechanical/R-1416"


def _formula(v, ctx):
    bays, bay, height = round(v["bays"]), v["bay_length"], v["storey_height"]
    free = v["expansion"] * 1e-6 * v["temperature_change"] + v["shrinkage"] / 1000.0
    if free <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give a temperature change or shrinkage.",
            hint="Without them the floor keeps its length.",
        )
    inertia = v["column_width"] * v["column_depth"] ** 3 / 12.0
    factor = 12.0 if v["column_base"] == "fixed" else 3.0
    bending = v["stiffness_factor"] * v["elastic_modulus"] * inertia
    spring = factor * bending / (height * 1000.0) ** 3
    places = [(j - bays / 2.0) * bay for j in range(bays + 1) if j > bays / 2.0]
    move = free * places[-1] * 1000.0
    shear = spring * move / 1000.0
    pull = sum(spring * free * x * 1000.0 for x in places) / 1000.0
    result = {
        "end_movement": move,
        "column_shear": shear,
        "column_moment": shear * height * (0.5 if v["column_base"] == "fixed" else 1.0),
        "floor_force": pull,
        "free_strain": 1000.0 * free,
        "column_stiffness": spring,
    }
    if v["floor_area"] is not None:
        result["floor_stress"] = 1000.0 * pull / v["floor_area"]
        give = pull * 1000.0 / (v["floor_area"] * v["elastic_modulus"])
        if give > 0.1 * free:
            ctx.warn(
                "floor_gives_way",
                "The columns are so stiff that the floor itself stretches a lot. The real forces are smaller than these.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Forces in a frame when its floor shortens or grows",
        version="1.0.0",
        summary="Shear force and bending moment in the columns and the pull in the floor of a long frame when the floor cools, shrinks or warms.",
        keywords=(
            "temperature load",
            "shrinkage",
            "long building",
            "restraint",
            "frame",
            "expansion joint",
            "columns",
            "温度作用",
            "收缩",
            "超长结构",
            "框架柱温度内力",
            "伸缩缝",
            "间接作用",
        ),
        inputs=(
            Param("bays", "Number of equal bays along the floor.", whole=True, unit="1", symbol="n", hard_min=1),
            positive("bay_length", "Length of one bay.", "m", "L"),
            positive("storey_height", "Clear height of the columns under the floor.", "m", "H"),
            Param(
                "column_base",
                "fixed: both ends of the columns are held. pinned: the foot can turn.",
                kind="choice",
                choices=("fixed", "pinned"),
                default="fixed",
                default_reason="columns that go into stiff foundations",
            ),
            positive("column_depth", "Size of the column along the building.", "mm", "h_c"),
            positive("column_width", "Size of the column across the building.", "mm", "b_c"),
            positive("elastic_modulus", "Modulus of elasticity of the concrete.", "MPa", "E_c"),
            Param(
                "stiffness_factor",
                "Share of the full stiffness that cracks and creep leave to the columns.",
                unit="1",
                symbol="β",
                default=1.0,
                default_reason="full stiffness, the safe side for the forces",
                hard_min=0.05,
                hard_max=1.0,
            ),
            zero(
                "temperature_change",
                "Drop of the temperature of the floor against the time of casting. For warming enter the rise.",
                "K",
                "ΔT",
                "no change of temperature",
            ),
            zero(
                "shrinkage",
                "Shrinkage of the floor against the lower floor. Do not add it to a rise of the temperature.",
                "mm/m",
                "ε_cs",
                "no shrinkage",
            ),
            Param(
                "expansion",
                "Coefficient of thermal expansion.",
                unit="um/(m*K)",
                symbol="α_T",
                default=10.0,
                default_reason="value of GB/T 50010, 4.1.8, for concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "floor_area",
                "Section area of beam and slab per frame, for the stress in the floor.",
                "mm**2",
                "A_f",
                False,
            ),
        ),
        outputs=(
            Output("column_moment", "Bending moment at the head of the end column.", "kN*m", "M"),
            Output("column_shear", "Shear force in the end column.", "kN", "V"),
            Output("end_movement", "Movement of the end of the floor.", "mm", "Δ"),
            Output(
                "floor_force",
                "Force in the floor at the middle of the building. It is a pull when the floor shortens.",
                "kN",
                "N",
            ),
            Output("floor_stress", "Stress in the floor from this force.", "MPa", "σ_f"),
            Output("free_strain", "Strain of the free floor.", "mm/m", "ε"),
            Output("column_stiffness", "Force per movement of one column.", "N/mm", "k"),
        ),
        formulas=(
            "ε = α_T·ΔT + ε_cs",
            "Δ = ε·n·L/2",
            "k = 12·β·E_c·I/H³ for a fixed foot, 3·β·E_c·I/H³ for a pinned foot, I = b_c·h_c³/12",
            "V = k·Δ",
            "M = V·H/2 for a fixed foot, V·H for a pinned foot",
            "N = Σ k·ε·x_i, over the columns on one side of the middle",
            "σ_f = N/A_f",
        ),
        assumptions=(
            "All columns are equal, so the middle of the building does not move.",
            "The beams are much stiffer than the columns, and the floor itself does not stretch. Both raise the forces.",
            "The foundations and the floor below do not move.",
        ),
        limitations=(
            "GB/T 50010 asks for cracks and creep in this analysis (5.7.2), but gives no number for them. Enter your own stiffness_factor.",
            "A stiff core or wall away from the middle moves the point of rest and makes the far end move more.",
            "The forces are not multiplied by load factors.",
        ),
        sources=(
            gb50010("5.7.1 and 5.7.2", "When to count temperature and shrinkage, with cracks and creep."),
            gb50010("4.1.8", "Coefficient of thermal expansion."),
            statics,
        ),
        related=(
            "mechanical/R-1106",
            "mechanical/R-9107",
        ),
        formula=_formula,
    )
)
