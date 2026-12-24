"""mechanical/A-6206 — pull-out of a screw from an extruded screw chase."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._en1999 import EPS, choice, load, outside, passes, positive

CALC_ID = "mechanical/A-6206"
INCH = 25.4  # mm
COEFFICIENT = 0.021 * INCH**2  # mm2; the article gives 0.021 with inches, ksi and kips
REFERENCE_THREADS = 14.0
POINTS = {"unc": 0.050 * INCH, "type_ab": 0.250 * INCH, "type_f": 0.225 * INCH}  # part without full threads, mm
NARROW, WIDE = 0.180 * INCH, 0.220 * INCH
LEAST_WALL, LARGEST_DEPTH = 0.150 * INCH, 0.750 * INCH
KSI = 6.894757  # MPa
TESTED = {20: (0.347 * INCH, 0.461 * INCH), 14: (0.240 * INCH, 0.430 * INCH)}  # engaged lengths in the tests
TESTED_STRENGTH = (32.1 * KSI, 43.4 * KSI)

ARTICLE = Source(
    title="Screw Chase Pull-Out Strength: Old and New Design Equations (J. C. LaBelle, T. A. Dolby), Light Metal Age, "
    "April 2019",
    publisher="Light Metal Age",
    url="https://www.lightmetalage.com/news/industry-news/extrusion/"
    "screw-chase-pull-out-strength-old-and-new-design-equations/",
    license_status="method_cited",
    section="Equation (8) and its limits",
    note="Method cited; text not reproduced. Read in this article on the equation for the Aluminum Design Manual 2020. "
    "Read online on 2026-12-24.",
)


def _formula(v, ctx):
    width = v["clear_width"] + v["rib_height"]
    if not NARROW * (1.0 - EPS) <= width <= WIDE * (1.0 + EPS):
        raise outside(
            CALC_ID,
            f"the nominal chase width is {width:.2f} mm. The equation holds from 4.572 to 5.588 mm.",
            "Change the chase, or test the joint.",
        )
    if v["wall_thickness"] < LEAST_WALL * (1.0 - EPS):
        raise outside(
            CALC_ID, "the walls of the chase are thinner than 3.81 mm.", "Use thicker walls, or test the joint."
        )
    if v["chase_depth"] > LARGEST_DEPTH * (1.0 + EPS):
        raise outside(CALC_ID, "the chase is deeper than 19.05 mm.", "Use a shallower chase, or test the joint.")
    if v["screw_length"] > v["chase_depth"] * (1.0 + EPS):
        raise outside(CALC_ID, "the screw is longer than the chase is deep.", "Use a shorter screw.")
    engaged = v["screw_length"] - v["chamfer"] - POINTS[v["screw_point"]]
    if engaged <= 0.0:
        raise outside(CALC_ID, "no full thread is left in the chase.", "Use a longer screw.")
    threads = int(v["threads_per_inch"])
    per_length = COEFFICIENT * v["ultimate_strength"] * (REFERENCE_THREADS / threads) ** 2 / width / 1.0e3
    nominal = per_length * engaged
    out = {
        "allowable_load": nominal / v["safety_factor"],
        "nominal_strength": nominal,
        "engaged_length": engaged,
        "nominal_width": width,
    }
    short, long = TESTED[threads]
    if not short * (1.0 - EPS) <= engaged <= long * (1.0 + EPS):
        ctx.warn("length_not_tested", f"The tests had {short:.1f} to {long:.1f} mm of thread in the chase.")
    if not TESTED_STRENGTH[0] * (1.0 - EPS) <= v["ultimate_strength"] <= TESTED_STRENGTH[1] * (1.0 + EPS):
        ctx.warn("strength_not_tested", "The metal in the tests had a tensile strength of 221 to 299 MPa.")
    if v["tension"] is not None:
        out["utilization"] = v["tension"] / out["allowable_load"]
        out["needed_length"] = v["tension"] * v["safety_factor"] / per_length
        passes(ctx, out["utilization"], "The screw")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pull-out of a 1/4 inch screw from an extruded aluminium screw chase",
        version="1.0.0",
        summary=(
            "Tension that pulls a 1/4 inch screw out of the open groove (screw chase) of an extruded profile, with the "
            "equation made for the 2020 Aluminum Design Manual."
        ),
        keywords=(
            "screw chase pull-out strength",
            "screw in aluminium extrusion groove tension",
            "curtain wall pressure plate screw pull out",
            "screw port retainer screw 1/4-20 1/4-14",
            "铝型材 螺钉槽 拔出",
            "幕墙 压板螺钉 拔出承载力",
            "铝合金 挤压槽 螺钉 抗拔",
        ),
        inputs=(
            choice("threads_per_inch", "Threads per inch: 20 (1/4-20) or 14 (1/4-14, spaced threads).", "20", "14"),
            choice(
                "screw_point",
                "Point of the screw: unc (machine screw), type_ab (gimlet point) or type_f (blunt cutting point).",
                *POINTS,
            ),
            positive("screw_length", "Length of the screw inside the chase, with its point.", "mm", "L_s"),
            Param(
                "chamfer",
                "Depth of the chamfer at the mouth of the chase.",
                unit="mm",
                symbol="c",
                hard_min=0.0,
                default=0.0,
                default_reason="A chase without a chamfer.",
            ),
            positive("clear_width", "Clear width between the walls, or between the tips of the ribs.", "mm", "w_i"),
            Param(
                "rib_height",
                "Height of one rib on the walls. It may not be larger than the thread depth.",
                unit="mm",
                symbol="h_r",
                hard_min=0.0,
                default=0.0,
                default_reason="Flat walls.",
            ),
            positive("wall_thickness", "Thickness of each wall of the chase.", "mm", "t_w"),
            positive("chase_depth", "Depth of the chase.", "mm", "d_c"),
            positive("ultimate_strength", "Tensile strength of the profile.", "MPa", "F_tu"),
            positive(
                "safety_factor",
                "Safety factor.",
                "1",
                "Ω",
                hard_min=1.0,
                hard_min_exclusive=False,
                default=3.0,
                default_reason="Value of the 2020 manual for screw chases.",
            ),
            load("tension", "Tension in the screw at service load.", "kN", "T", required=False),
        ),
        outputs=(
            Output("allowable_load", "Tension that one screw may carry.", "kN", "R_a"),
            Output("nominal_strength", "Pull-out strength without the safety factor.", "kN", "R_n"),
            Output("engaged_length", "Length of full thread in the chase.", "mm", "L_e"),
            Output("utilization", "Tension over the allowable load.", "1", "U"),
            Output("needed_length", "Length of full thread that the tension needs.", "mm", "L_req"),
            Output("nominal_width", "Width for the equation.", "mm", "w_c", intermediate=True),
        ),
        formulas=(
            "L_e = L_s − c − p, p = 1.27 (unc), 6.35 (type_ab) or 5.715 mm (type_f)",
            "w_c = w_i + h_r",
            "R_n = 13.548 mm²·L_e·F_tu·(14/n)²/w_c",
            "R_a = R_n/Ω",
            "L_req = T·Ω·L_e/R_n",
        ),
        assumptions=(
            "Screw of 1/4 inch (6.35 mm), across the length of the profile. The threads in the walls strip.",
            "The factor 0.021 in² of the article is 13.548 mm².",
        ),
        limitations=(
            "Only for 1/4 inch screws, chases 4.57 to 5.59 mm wide, walls from 3.81 mm and depths to 19.05 mm.",
            "It rests on 150 tests of six profiles. Test your own profile if many screws depend on it.",
            "The strength of the screw and pull-over of its head are separate checks.",
            "Screws that go into the end of a profile, along its length, are not covered.",
        ),
        sources=(ARTICLE,),
        related=("mechanical/A-9401", "mechanical/A-9407", "mechanical/A-6201"),
        formula=_formula,
    )
)
