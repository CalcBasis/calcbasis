"""mechanical/F-1002 — two pistons joined by oil."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

G = 9.80665

CALC_ID = "mechanical/F-1002"

PASCAL = Source(
    title="CalcBasis derivation: Pascal's law and the weight of the oil column",
    license_status="own_derivation",
    note="At rest the pressure is the same everywhere apart from the weight of the oil between two levels.",
)


def _formula(v, ctx):
    small = math.pi / 4.0 * v["small_piston_diameter"] ** 2  # mm²
    large = math.pi / 4.0 * v["large_piston_diameter"] ** 2
    if (v["input_force"] is None) == (v["load_force"] is None):
        raise CalcError(
            "missing_input" if v["input_force"] is None else "invalid_value",
            f"{CALC_ID}: give either input_force or load_force, not both and not neither.",
            hint="The other force follows from the two pistons.",
        )
    column = v["density"] * G * v["height_difference"] / 1e5  # bar
    share = v["efficiency"]
    if v["input_force"] is not None:
        first = 10.0 * share * v["input_force"] / small  # bar
        second = first - column
        if second <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the oil column needs {column:.4g} bar, more than the small piston gives. No result is "
                "returned.",
                hint="Raise the input force or lower the large piston.",
            )
        push, load = v["input_force"], share * second * large / 1e4
    else:
        load = v["load_force"]
        second = 1e4 * load / (share * large)
        first = second + column
        if first <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the oil column alone lifts the load: no input force is needed. No result is returned.",
                hint="Check the sign of height_difference: it is positive when the large piston is higher.",
            )
        push = first * small / 10.0 / share
    out = {
        "small_piston_pressure": first,
        "large_piston_pressure": second,
        "column_pressure": column,
        "input_force_needed": push,
        "load_force_carried": load,
        "force_ratio": 1000.0 * load / push,
        "area_ratio": large / small,
    }
    if v["small_piston_stroke"] is not None:
        out["large_piston_stroke"] = v["small_piston_stroke"] * small / large
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pascal's law: force and pressure of two connected pistons",
        version="1.0.0",
        summary=(
            "Force on a large piston from the force on a small one through the oil between them, or the other way "
            "round, with the pressure at both, the weight of the oil column when they stand at different heights, "
            "seal friction and the strokes."
        ),
        keywords=(
            "Pascal's law",
            "hydraulic press principle",
            "two connected pistons",
            "force multiplication by oil",
            "static head of oil",
            "帕斯卡原理",
            "液压传力",
            "大小活塞",
            "油柱静压",
            "安装高度压差",
        ),
        inputs=(
            positive("small_piston_diameter", "Diameter of the piston that is pushed.", "mm", "d_1"),
            positive("large_piston_diameter", "Diameter of the piston that carries the load.", "mm", "d_2"),
            positive("input_force", "Force on the small piston; give this or load_force.", "N", "F_1", required=False),
            positive("load_force", "Load on the large piston; give this or input_force.", "kN", "F_2", required=False),
            Param(
                "height_difference",
                "Height of the large piston above the small one; negative when it stands lower.",
                unit="m",
                symbol="h",
                required=False,
                default=0.0,
                default_reason="same height",
                soft_min=-100.0,
                soft_max=100.0,
                range_reason="height inside one building; check the unit",
            ),
            Param(
                "efficiency",
                "Share of the force that each piston passes on in spite of the friction of its seals.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="no friction",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive(
                "small_piston_stroke",
                "Stroke of the small piston, to get that of the large one.",
                "mm",
                "s_1",
                required=False,
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("load_force_carried", "Load the large piston carries.", "kN", "F_L"),
            Output("input_force_needed", "Force on the small piston.", "N", "F_E"),
            Output("small_piston_pressure", "Gauge pressure at the small piston.", "bar", "p_1"),
            Output("large_piston_pressure", "Gauge pressure at the large piston.", "bar", "p_2"),
            Output("column_pressure", "Pressure of the oil column between the two.", "bar", "Δp_h"),
            Output("force_ratio", "Load over input force.", "1", "i_F"),
            Output("area_ratio", "Area of the large piston over that of the small one.", "1", "i_A"),
            Output("large_piston_stroke", "Stroke of the large piston.", "mm", "s_2"),
        ),
        formulas=(
            "A_1 = π·d_1²/4, A_2 = π·d_2²/4, i_A = A_2/A_1",
            "Δp_h = ρ·g·h",
            "p_1 = η·F_1/A_1, p_2 = p_1 − Δp_h",
            "F_L = η·p_2·A_2, i_F = F_L/F_E",
            "load given: p_2 = F_2/(η·A_2), p_1 = p_2 + Δp_h, F_E = p_1·A_1/η",
            "s_2 = s_1·A_1/A_2",
        ),
        assumptions=(
            ("The oil is at rest and does not give way."),
            ("Both pistons push against the atmosphere on their outer side."),
        ),
        limitations=(
            ("The weight of the pistons is part of the forces that are entered."),
            ("With moving oil the losses of the lines come on top: see mechanical/F-5003."),
        ),
        sources=(PASCAL,),
        related=(
            "mechanical/F-2017",
            "mechanical/F-3002",
            "mechanical/F-3013",
            "mechanical/F-5003",
        ),
        formula=_formula,
    )
)
