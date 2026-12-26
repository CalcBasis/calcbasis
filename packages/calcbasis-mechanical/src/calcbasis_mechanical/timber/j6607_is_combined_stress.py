"""mechanical/J-6607 — timber member in bending and axial load (IS 883)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, is883, missing

CALC_ID = "mechanical/J-6607"


def _formula(v, ctx):
    width, depth, force = v["width"], v["depth"], v["force"]
    if v["action"] == "none":
        force = 0.0
    if force + v["moment"] + v["moment_weak"] == 0.0:
        raise missing(CALC_ID, "there is no load.", "Give a force or a moment.")
    if force > 0.0 and v["axial_strength"] is None:
        raise missing(CALC_ID, "an axial force needs axial_strength.", "Take it from J-6604 or J-5201.")
    area = width * depth
    if v["action"] == "tension" and v["net_area"] is not None:
        area = v["net_area"]
    axial = 1000.0 * force / area
    bending = 6e6 * (v["moment"] / (width * depth**2) + v["moment_weak"] / (depth * width**2))
    first = axial / v["axial_strength"] if force > 0.0 else 0.0
    second = bending / v["bending_strength"]
    if first + second > 1.0 + 1e-9:
        ctx.warn("overloaded", "The combined stress is too high.")
    return {
        "utilization": first + second,
        "axial_part": first,
        "bending_part": second,
        "axial_stress": axial,
        "bending_stress": bending,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber member in bending and axial load (IS 883)",
        version="1.0.0",
        summary="Combined check of a rectangular timber member under compression or tension with bending about one or both axes.",
        keywords=(
            "combined stress",
            "beam-column",
            "tension and bending",
            "top chord",
            "purlin",
            "压弯",
            "拉弯",
            "共同作用",
            "双向受弯",
            "IS 883",
            "timber",
            "India",
            "permissible stress",
            "木结构",
            "印度规范",
        ),
        inputs=(
            Param(
                "action",
                "compression, tension, or none for bending alone.",
                kind="choice",
                choices=("compression", "tension", "none"),
            ),
            Param(
                "force",
                "Axial force under working loads.",
                unit="kN",
                symbol="N",
                required=False,
                default=0.0,
                default_reason="bending alone",
                hard_min=0.0,
            ),
            Param(
                "moment",
                "Moment about the strong axis.",
                unit="kN*m",
                symbol="M_x",
                required=False,
                default=0.0,
                default_reason="no moment",
                hard_min=0.0,
            ),
            Param(
                "moment_weak",
                "Moment about the weak axis, for example of a purlin on a slope.",
                unit="kN*m",
                symbol="M_y",
                required=False,
                default=0.0,
                default_reason="no moment",
                hard_min=0.0,
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the section.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "net_area",
                "Net area in tension, without holes and cuts.",
                unit="mm**2",
                symbol="A_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Permissible bending stress with its form factor.",
                unit="MPa",
                symbol="f_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_strength",
                "Permissible axial stress: f_c of mechanical/J-6604 for a column, f_t for a tie.",
                unit="MPa",
                symbol="f_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("axial_part", "Axial part.", "1", "U_a"),
            Output("bending_part", "Bending part.", "1", "U_b"),
            Output("axial_stress", "Axial stress.", "MPa", "f_ac"),
            Output("bending_stress", "Largest bending stress, both axes together.", "MPa", "f_ab"),
        ),
        formulas=(
            "compression: f_ac/f_c + f_ab/f_b ≤ 1",
            "tension: f_at/f_t + f_ab/f_b ≤ 1",
            "f_ac = N/(b·D), f_at = N/A_n",
            "f_ab = 6·M_x/(b·D²) + 6·M_y/(D·b²)",
        ),
        assumptions=("The largest stresses of all loads act at the same corner.",),
        limitations=(
            IS_SCOPE,
            "The code leaves out the extra moment that compression causes in a bent member. For slender members add it to the moment.",
            "A purlin adds the stresses of both directions, as 7.5.9.5 asks.",
        ),
        sources=(
            is883(
                "7.7.1, 7.7.2, 7.5.9.5",
                "Both sums of stresses, and purlins. The equations were read from a scan of the 1994 edition; the text of 2016 has the same clauses.",
            ),
        ),
        related=(
            "mechanical/J-6601",
            "mechanical/J-6604",
            "mechanical/J-6202",
        ),
        formula=_formula,
    )
)
