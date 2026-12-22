"""mechanical/M-6103 — number of V-belts of a drive."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._drive import GEOMETRY, IS_2494, centre_distance, check_order, positive, wraps

CALC_ID = "mechanical/M-6103"


def _formula(v, ctx):
    small, large = v["small_diameter"], v["large_diameter"]
    check_order(CALC_ID, small, large)
    centre = centre_distance(CALC_ID, small, large, v["belt_length"])
    wrap = math.degrees(wraps(small, large, centre)[0])
    design = v["power"] * v["service_factor"]
    single = (v["rated_power"] + v["ratio_power"]) * v["length_factor"] * v["arc_factor"]
    exact = design / single
    count = max(1.0, math.ceil(exact * (1.0 - 1e-9)))
    if wrap < 120.0 * (1.0 - 1e-12):
        ctx.warn(
            "small_wrap",
            f"The arc of contact on the small pulley is {wrap:.4g}°. The arc factors of IS 2494 end at 120°; take a "
            "longer belt.",
        )
    return {
        "belt_count": count,
        "belt_count_exact": exact,
        "design_power": design,
        "power_per_belt": single,
        "utilisation": exact / count,
        "arc_of_contact": wrap,
        "centre_distance": centre,
        "belt_speed": math.pi * small * v["small_pulley_speed"] / 60000.0,
        "speed_ratio": large / small,
        "arc_argument": (large - small) / centre,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Number of V-belts for a drive (IS 2494)",
        version="1.0.0",
        summary=(
            "Number of V-belts from design power and rated power per belt with the factors for service, belt length and arc "
            "of contact, together with the arc, centre distance and belt speed needed to read these values from the tables."
        ),
        keywords=(
            "V-belt selection",
            "number of belts",
            "V-belt drive",
            "service factor",
            "arc of contact factor",
            "belt length factor",
            "rated power per belt",
            "IS 2494",
            "V带根数",
            "V带选型",
            "三角带",
            "设计功率",
            "工况系数",
            "包角系数",
            "长度系数",
        ),
        inputs=(
            positive("power", "Power of the drive.", "kW", "P"),
            positive("service_factor", "Service factor for machine, motor and hours per day (table 6).", None, "F_a"),
            positive("small_diameter", "Pitch diameter of the small pulley.", "mm", "d"),
            positive("large_diameter", "Pitch diameter of the large pulley.", "mm", "D"),
            positive("belt_length", "Pitch length of the chosen belt.", "mm", "L"),
            positive("small_pulley_speed", "Speed of the small pulley.", "rpm", "n"),
            positive(
                "rated_power",
                "Power rating of one belt at 180° for the small pulley and its speed (tables 9 to 14 or the belt maker).",
                "kW",
                "P_r",
            ),
            Param(
                "ratio_power",
                "Additional power per belt for the speed ratio, from the same table.",
                unit="kW",
                symbol="P_d",
                default=0.0,
                default_reason="speed ratio 1, or addition left out to be safe",
                hard_min=0.0,
            ),
            positive("length_factor", "Correction factor for the belt length (table 7).", None, "F_c"),
            positive(
                "arc_factor",
                "Correction factor for the arc of contact (table 8), at most 1.",
                None,
                "F_d",
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("belt_count", "Number of belts, rounded up.", "1", "N"),
            Output("belt_count_exact", "Number of belts before rounding.", "1", "N_0"),
            Output("design_power", "Design power.", "kW", "P_a"),
            Output("power_per_belt", "Power one belt can carry in this drive.", "kW", "P_1"),
            Output("utilisation", "Share of the capacity that is used.", "1", "N_0/N"),
            Output("arc_of_contact", "Arc of contact on the small pulley, for the arc factor.", "deg", "β"),
            Output("centre_distance", "Centre distance for this belt length.", "mm", "C"),
            Output("belt_speed", "Belt speed.", "m/s", "v"),
            Output("speed_ratio", "Speed ratio, for the additional power.", "1", "S"),
            Output("arc_argument", "(D − d)/C, the entry of table 8.", "1", intermediate=True),
        ),
        formulas=(
            "P_a = P·F_a",
            "P_1 = (P_r + P_d)·F_c·F_d",
            "N_0 = P_a/P_1, N = N_0 rounded up",
            "β = 2·arccos[(D − d)/(2·C)]",
            "v = π·d·n/60, S = D/d",
        ),
        assumptions=(
            "Belts of one set are matched in length and share the load equally.",
            "The centre distance follows from the exact belt geometry; the standard gives an approximation for it.",
        ),
        limitations=(
            "The ratings and factors are inputs: read them from the standard or the belt maker for the chosen section.",
            "Do not mix ratings of one maker with the factors of another standard.",
            "The initial tension is not covered; see mechanical/M-6005.",
        ),
        sources=(IS_2494, GEOMETRY),
        related=("mechanical/M-6001", "mechanical/M-6003", "mechanical/M-6005"),
        formula=_formula,
    )
)
