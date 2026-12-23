"""mechanical/M-6107 — number of ribs, belt tension and shaft load of a ribbed belt drive."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import GEOMETRY, centre_distance, check_order, positive, wraps

CALC_ID = "mechanical/M-6107"
OPTIBELT = Source(
    title="Technical Manual: Ribbed Belt Drives",
    publisher="Optibelt GmbH",
    license_status="method_cited",
    section="Drive design, pages 15 to 24; pulleys, page 36; ribbed belt tension, pages 48 to 50",
    url="https://www.allworldmachinery.com/customer/docs/OPTIBELT_TECH_MANUAL_RIBBED_BELTS.pdf",
    note="Read on 2026-12-23. The factor for the arc of contact is a line through eight values of its table 1 and stays within 0.008 "
    "of all 33. The length factor is its formula. Two values of its table 2 (PH 559 mm, PK 2235 mm) do not follow that formula. "
    "The tables of the power ratings are not reproduced.",
)
# profile: pitch of the ribs, effective line difference, smallest pulley, highest speed, base length, k
PROFILES = {
    "PH": (1.60, 0.80, 13.0, 60.0, 813.0, 0.005),
    "PJ": (2.34, 1.25, 20.0, 60.0, 1016.0, 0.009),
    "PK": (3.56, 1.60, 45.0, 50.0, 1600.0, 0.020),
    "PL": (4.70, 3.50, 75.0, 40.0, 2096.0, 0.036),
    "PM": (9.40, 5.00, 180.0, 35.0, 4089.0, 0.123),
}
ARC = (
    (180.0, 1.0),
    (150.0, 0.98),
    (133.0, 0.95),
    (119.0, 0.93),
    (112.0, 0.92),
    (100.0, 0.89),
    (88.0, 0.85),
    (77.0, 0.80),
)


def _arc_factor(arc: float) -> float:
    for (high, a), (low, b) in zip(ARC, ARC[1:], strict=False):
        if arc >= low:
            return b + (arc - low) / (high - low) * (a - b)
    return ARC[-1][1]


def _formula(v, ctx):
    pitch, line, least, fastest, base, k = PROFILES[v["profile"]]
    small, large = v["small_diameter"], v["large_diameter"]
    check_order(CALC_ID, small, large)
    centre = centre_distance(CALC_ID, small, large, v["belt_length"])
    arc = math.degrees(wraps(small, large, centre)[0])
    arc_factor = _arc_factor(arc)
    length_factor = 1.0 + 2.4 * ((v["belt_length"] / base) ** 0.09 - 1.0)
    design = v["power"] * v["service_factor"]
    exact = design / (v["rated_power"] * arc_factor * length_factor)
    ribs = max(1.0, math.ceil(exact * (1.0 - 1e-9)))
    speed = (small + 2.0 * line) * v["small_pulley_speed"] * math.pi / 60000.0
    tension = 500.0 * (2.03 - arc_factor) * design / (arc_factor * ribs * speed) + k * speed**2
    width = ribs * pitch
    if arc < 77.0 * (1.0 - 1e-12):
        ctx.warn(
            "small_wrap", f"The arc of contact of {arc:.4g}° is below 77°, the end of the table. Use a longer belt."
        )
    if small < least * (1.0 - 1e-12):
        ctx.warn("small_pulley", f"The smallest pulley for this profile has {least:g} mm.")
    if speed > fastest * (1.0 + 1e-12):
        ctx.warn(
            "belt_speed", f"The belt speed of {speed:.4g} m/s is above {fastest:g} m/s, the limit of this profile."
        )
    if width > small * (1.0 + 1e-12):
        ctx.warn(
            "wide_belt", "The belt is wider than the small pulley is thick. Take a larger pulley or a larger profile."
        )
    span = centre * math.sin(math.radians(arc / 2.0))
    return {
        "rib_count": ribs,
        "rib_count_exact": exact,
        "static_tension": tension,
        "first_tension": 1.3 * tension,
        "shaft_load": 2.0 * tension * ribs * math.sin(math.radians(arc / 2.0)),
        "belt_speed": speed,
        "belt_width": width,
        "centre_distance": centre,
        "speed_ratio": (large + 2.0 * line) / (small + 2.0 * line),
        "design_power": design,
        "arc_of_contact": arc,
        "arc_factor": arc_factor,
        "length_factor": length_factor,
        "span_length": span,
        "utilisation": exact / ribs,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ribbed belt drive: ribs, tension and shaft load",
        version="1.0.0",
        summary="Number of ribs of a ribbed (poly-V) belt from power, pulleys and belt length, with the tension at rest, the load on "
        "the shafts, the centre distance and the belt speed.",
        keywords=(
            "ribbed belt",
            "poly-V belt",
            "multi-rib belt",
            "number of ribs",
            "ribbed belt tension",
            "PJ PK PL belt",
            "serpentine belt drive",
            "DIN 7867",
            "多楔带",
            "多楔带选型",
            "多沟带",
            "楔数计算",
            "多楔带张紧力",
        ),
        inputs=(
            Param(
                "profile",
                "Profile of the belt.",
                kind="choice",
                choices=tuple(PROFILES),
                symbol="profile",
            ),
            positive("power", "Power of the drive.", "kW", "P"),
            positive(
                "service_factor",
                "Service factor for machine, motor and hours per day, usually 1.1 to 2.0.",
                None,
                "c_2",
            ),
            positive("small_diameter", "Effective diameter of the small pulley.", "mm", "d_k"),
            positive("large_diameter", "Effective diameter of the large pulley.", "mm", "d_g"),
            positive("belt_length", "Effective length of the belt.", "mm", "L_b"),
            positive("small_pulley_speed", "Speed of the small pulley.", "rpm", "n_k"),
            positive(
                "rated_power",
                "Power of one rib from the table of the belt maker, for the small pulley, its speed and the speed ratio, at 180°.",
                "kW",
                "P_N",
            ),
        ),
        outputs=(
            Output("rib_count", "Number of ribs, rounded up.", "1", "z"),
            Output("static_tension", "Lowest tension of one rib at rest.", "N", "T"),
            Output("first_tension", "Tension of one rib when the belt is new.", "N", "T_1"),
            Output("shaft_load", "Load on each shaft at rest, at the lowest tension.", "N", "S_a"),
            Output("centre_distance", "Centre distance for this belt length.", "mm", "a"),
            Output("belt_speed", "Belt speed.", "m/s", "v"),
            Output("belt_width", "Width of the belt.", "mm", "b"),
            Output("speed_ratio", "Speed of the small pulley over that of the large one.", "1", "i"),
            Output("utilisation", "Share of the capacity that is used.", "1", "z_0/z"),
            Output("rib_count_exact", "Number of ribs before rounding.", "1", "z_0", True),
            Output("design_power", "Design power.", "kW", "P_B", True),
            Output("arc_of_contact", "Arc of contact on the small pulley.", "deg", "β", True),
            Output("arc_factor", "Factor for the arc of contact.", "1", "c_1", True),
            Output("length_factor", "Factor for the belt length.", "1", "c_3", True),
            Output("span_length", "Free length of the belt between the pulleys.", "mm", "L", True),
        ),
        formulas=(
            "z = P·c_2/(P_N·c_1·c_3), rounded up",
            "c_1 = 1 at 180°, 0.98 at 150°, 0.93 at 119°, 0.89 at 100°, 0.80 at 77°",
            "c_3 = 1 + 2.4·[(L_b/L_0)^0.09 − 1], L_0 = 813 (PH), 1016 (PJ), 1600 (PK), 2096 (PL), 4089 mm (PM)",
            "v = π·(d_k + 2·h_b)·n_k/60000, h_b = 0.8, 1.25, 1.6, 3.5, 5 mm",
            "T = 500·(2.03 − c_1)·P·c_2/(c_1·z·v) + k·v², k = 0.005, 0.009, 0.020, 0.036, 0.123",
            "S_a = 2·T·z·sin(β/2), T_1 = 1.3·T",
        ),
        assumptions=(
            "Two grooved pulleys on parallel shafts, open belt, no idler.",
            "The rating is for the small pulley and an arc of contact of 180°.",
        ),
        limitations=(
            "The power rating differs between belt makers. Take it from the table of the belt that you buy.",
            "Factors and tension formula come from one maker (Optibelt).",
            "Check the tension again after 0.5 to 4 hours at full load and after about 24 hours.",
            "It is not for elastic belts or for a flat large pulley.",
        ),
        sources=(OPTIBELT, GEOMETRY),
        related=("mechanical/M-6103", "mechanical/M-6007", "mechanical/M-6001"),
        formula=_formula,
    )
)
