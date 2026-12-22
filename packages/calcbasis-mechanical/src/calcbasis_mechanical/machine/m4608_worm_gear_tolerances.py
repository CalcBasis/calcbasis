"""mechanical/M-4608 — permissible errors and backlash of worm gears (IS 11863)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-4608"
IS_11863 = Source(
    title="IS 11863:1986, Tolerances for worm gears",
    publisher="Bureau of Indian Standards, 1986",
    license_status="cite_only",
    section="4.1, 4.2 and 5",
    url="https://law.resource.org/pub/in/bis/S01/is.11863.1986.pdf",
    note="Derived from BS 721:1963. Classes A for master gears, B for precision, C for semi-precision and D for coarse gears.",
)
# each pair (a, b) stands for a + b·x in micrometres
LEAD = {"A": (5.0, 1.6), "B": (8.0, 2.5), "C": (13.0, 4.0), "D": (20.0, 6.0)}
START = {"A": (5.0, 1.5), "B": (8.0, 2.4), "C": (13.0, 3.8), "D": (20.0, 6.0)}
THICKNESS = {"A": (20.0, 0.8), "B": (33.0, 1.1), "C": (51.0, 2.0), "D": (81.0, 3.2)}
PROFILE = {"A": (3.0, 0.25), "B": (4.0, 0.4), "C": (6.0, 1.0), "D": (15.0, 2.5)}
WHEEL = {"A": (3.0, 1.0), "B": (6.0, 2.5), "C": (16.0, 6.5), "D": (41.0, 16.0)}
RUNOUT = {"A": (25.0, 50.0), "B": (50.0, 75.0), "C": (75.0, 100.0), "D": (100.0, 150.0)}
BACKLASH = {
    "1": (7.0, 13.0, 20.0, 50.0),
    "2": (7.0, 13.0, 40.0, 50.0),
    "3": (15.0, 25.0, 50.0, 65.0),
    "4": (15.0, 40.0, 65.0, 100.0),
    "5": (15.0, 40.0, 80.0, 150.0),
}


def _formula(v, ctx):
    m, d1 = v["module"], v["worm_diameter"]
    z1 = whole(CALC_ID, v["starts"], "the number of starts", 1)
    z2 = whole(CALC_ID, v["wheel_teeth"], "the number of teeth of the wheel", z1)
    group = v["accuracy_class"]
    pitch = math.pi * m
    span = pitch if v["axial_span"] is None else v["axial_span"]
    arc = pitch if v["wheel_arc"] is None else v["wheel_arc"]
    if arc > pitch * z2 / 2.0 * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: an arc of {arc:g} mm is more than half of the wheel's circumference.",
            hint=f"Give a wheel_arc of at most {pitch * z2 / 2.0:.6g} mm.",
        )
    centre = (d1 + m * z2) / 2.0 if v["centre_distance"] is None else v["centre_distance"]
    lead = math.degrees(math.atan(m * z1 / d1))

    def line(table, x):
        a, b = table[group]
        return a + b * x

    c1, a1, c2, a2 = BACKLASH[v["backlash_grade"]]
    least, most = 0.25 * m * (z2 + c1) + a1, 0.25 * m * (z2 + c2) + a2
    loss = 0.0035 * m * (z2 + 7) * (v["working_temperature"] - 20.0)
    out = {
        "axial_error": line(LEAD, math.sqrt(span)),
        "wheel_pitch_error": line(WHEEL, math.sqrt(arc)),
        "wheel_runout": RUNOUT[group][centre >= 150.0],
        "min_backlash": least,
        "max_backlash": most,
        "warm_backlash": least - loss,
        "lead_angle": lead,
        "axial_pitch": pitch,
        "centre_distance_used": centre,
    }
    if z1 > 1:
        out["start_error"] = line(START, math.sqrt(d1 / z1))
    if lead <= 45.0:
        out |= {"thread_thickness_tolerance": line(THICKNESS, pitch), "profile_error": line(PROFILE, m)}
    else:
        ctx.warn(
            "steep_worm", "Above a lead angle of 45° the standard gives no tolerance for thread thickness and profile."
        )
    if least - loss <= 0.0:
        ctx.warn(
            "no_warm_backlash", "At this temperature the smallest backlash is used up. Choose a wider backlash grade."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Worm gear tolerances and backlash (IS 11863)",
        version="1.0.0",
        summary="Permissible errors of axial pitch, starts, thread thickness and profile of a worm, of pitch and run-out of the wheel, and the "
        "backlash cold and warm, for four accuracy classes.",
        keywords=(
            "worm gear tolerance",
            "worm gear accuracy class",
            "worm lead error",
            "worm wheel run-out",
            "worm gear backlash",
            "BS 721 tolerance",
            "DIN 3974",
            "蜗杆精度",
            "蜗轮公差",
            "蜗杆蜗轮侧隙",
            "蜗轮齿圈跳动",
            "蜗杆轴向齿距偏差",
        ),
        inputs=(
            positive("module", "Axial module of the worm.", "mm", "m"),
            positive("starts", "Number of starts of the worm.", None, "z_1"),
            positive("wheel_teeth", "Number of teeth of the wheel.", None, "z_2"),
            positive("worm_diameter", "Reference diameter of the worm.", "mm", "d_1"),
            Param(
                "accuracy_class",
                "Accuracy class: A master, B precision, C semi-precision, D coarse gears.",
                kind="choice",
                choices=tuple(LEAD),
                default="C",
                default_reason="usual industrial gears",
            ),
            Param(
                "backlash_grade",
                "Backlash grade: 1 timing gears, 2 machine tools, 3 industry, 4 axle gears, 5 for about 120 °C.",
                kind="choice",
                choices=tuple(BACKLASH),
                default="3",
                default_reason="industrial applications",
            ),
            optional(
                "axial_span",
                "Axial distance of the two points where the pitch is measured; one axial pitch if left out.",
                "mm",
                "p_z",
            ),
            optional(
                "wheel_arc", "Arc of the wheel's pitch circle that is measured; one pitch if left out.", "mm", "p_c"
            ),
            optional("centre_distance", "Centre distance, if the wheel has a profile shift.", "mm", "a"),
            Param(
                "working_temperature",
                "Working temperature of a bronze wheel in an iron or steel housing.",
                unit="degC",
                symbol="t_u",
                default=20.0,
                default_reason="workshop temperature",
                hard_min=20.0,
            ),
        ),
        outputs=(
            Output(
                "axial_error", "Permissible error (plus or minus) of the axial distance of the threads.", "um", "f_z"
            ),
            Output("start_error", "Permissible error (plus or minus) between neighbouring starts.", "um", "f_s"),
            Output("thread_thickness_tolerance", "How much thinner than designed the thread may be.", "um", "T_s"),
            Output("profile_error", "How far the flank may fall back from its tangent at mid-depth.", "um", "f_f"),
            Output("wheel_pitch_error", "Permissible pitch error of the wheel over the measured arc.", "um", "f_p"),
            Output("wheel_runout", "Permissible run-out of the wheel with a ball check.", "um", "F_r"),
            Output("min_backlash", "Smallest normal backlash at 20 °C.", "um", "j_min"),
            Output("max_backlash", "Largest normal backlash at 20 °C.", "um", "j_max"),
            Output("warm_backlash", "Smallest backlash left at the working temperature.", "um", "j_u"),
            Output("lead_angle", "Lead angle of the worm.", "deg", "γ", intermediate=True),
            Output("axial_pitch", "Axial pitch.", "mm", "p_x"),
            Output("centre_distance_used", "Centre distance for the run-out.", "mm", "a_1", intermediate=True),
        ),
        formulas=(
            "classes A, B, C, D: f_z = 5 + 1.6·√p_z, 8 + 2.5·√p_z, 13 + 4·√p_z, 20 + 6·√p_z",
            "f_s = 5 + 1.5·q, 8 + 2.4·q, 13 + 3.8·q, 20 + 6·q, q = √(d_1/z_1)",
            "T_s = 0.8·p_x + 20, 1.1·p_x + 33, 2·p_x + 51, 3.2·p_x + 81",
            "f_f = 0.25·m + 3, 0.4·m + 4, m + 6, 2.5·m + 15",
            "f_p = 3 + √p_c, 6 + 2.5·√p_c, 16 + 6.5·√p_c, 41 + 16·√p_c",
            "F_r = 25, 50, 75, 100 below a = 150 mm, else 50, 75, 100, 150",
            "j_min = 0.25·m·(z_2 + c) + k; 1 to 5: c = 7, 7, 15, 15, 15, k = 13, 13, 25, 40, 40",
            "j_max = 0.25·m·(z_2 + c) + k; c = 20, 40, 50, 65, 80, k = 50, 50, 65, 100, 150",
            "j_u = j_min − 0.0035·m·(z_2 + 7)·(t_u − 20)",
        ),
        assumptions=("Lengths in mm and results in µm, machine-cut worm gears.",),
        limitations=(
            "The run-out of the worm's tip diameter follows from IT7 and is not listed here.",
            "DIN 3974 and ISO 10828 were not read. Their classes do not match the classes A to D.",
            "The loss of backlash by heat holds for a bronze wheel in an iron or steel housing.",
        ),
        sources=(IS_11863,),
        related=("mechanical/M-4601", "mechanical/M-4602", "mechanical/M-4603"),
        formula=_formula,
    )
)
