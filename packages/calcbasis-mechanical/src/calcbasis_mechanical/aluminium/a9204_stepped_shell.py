"""mechanical/A-9204 — external pressure on stepped cylinders (EN 1999-1-5)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import CLASS, EPS, GAMMA_1, PROOF, bad, choice, load, outside, passes, positive
from ._sheet_shell import SHELL_NOTE, TOLERANCE, en1999_5, imperfection
from ._shell_critical import PLAIN, hoop_critical, length_parameter, long_hoop_critical

CALC_ID = "mechanical/A-9204"


def _formula(v, ctx):
    rows = v["courses"]
    radius, proof = v["radius"], v["proof_strength"]
    sizes = [(row["course_height"], row["course_thickness"]) for row in rows]
    if any(b[1] < a[1] * (1.0 - EPS) for a, b in zip(sizes, sizes[1:], strict=False)):
        raise outside(
            CALC_ID,
            "the wall gets thinner from top to bottom.",
            "List the courses from the top; each must be at least as thick as the one above.",
        )
    total, thinnest = sum(h for h, _ in sizes), sizes[0][1]
    top = 0.0
    for height, wall in sizes:
        if wall > 1.5 * thinnest * (1.0 + EPS):
            break
        top += height
    top = min(top, 0.5 * total)
    middle = top if top <= total / 3.0 else 0.5 * (total - top)

    def mean(low, high):
        level, area = 0.0, 0.0
        for height, wall in sizes:
            area += wall * max(0.0, min(high, level + height) - max(low, level))
            level += height
        return area / (high - low)

    first, second, third = mean(0.0, top), mean(top, top + middle), mean(top + middle, total)
    share = top / total
    kappa = v["length_factor"]
    if kappa is None:
        kappa = share
    elif kappa < share * (1.0 - EPS):
        raise bad(
            "The factor κ is below l_a/L, so the equivalent cylinder would be longer than the shell.",
            "Read κ again from figure A.6.",
        )
    effective = top / kappa
    base = hoop_critical(radius, first, effective, PLAIN)
    pressures = []
    for height, wall in sizes:
        critical = first / wall * base
        slim, omega = radius / wall, length_parameter(radius, wall, height)
        if omega >= 1.63 * slim:
            critical = min(critical, long_hoop_critical(slim, omega, 1.0))
        slender = sqrt(proof / critical)
        dent, chi = imperfection("hoop", v["buckling_class"], v["tolerance_class"], slender)
        strength = (0.90 if v["lap_joints"] == "yes" else 1.0) * dent * chi * proof / v["gamma_m1"]
        pressures.append((strength / slim * 1.0e3, strength, critical))
    worst = min(range(len(sizes)), key=lambda k: pressures[k][0])
    limit, strength, critical = pressures[worst]
    out = {
        "pressure_resistance": limit,
        "resistance": strength,
        "critical_stress": critical,
        "governing_course": worst + 1.0,
    }
    out.update(length_top=top, length_middle=middle, length_bottom=total - top - middle, length_share=share)
    out.update(thickness_top=first, thickness_middle_ratio=second / first, thickness_bottom_ratio=third / first)
    out.update(length_factor_used=kappa, effective_length=effective)
    out["utilization"] = v["external_pressure"] / limit
    passes(ctx, out["utilization"], "The shell")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="External pressure on aluminium tank walls with steps in thickness (EN 1999-1-5)",
        version="1.0.0",
        summary=(
            "Buckling of an aluminium cylinder whose wall gets thicker in steps from top to bottom, under "
            "even external pressure, by Eurocode 9 part 1-5."
        ),
        keywords=(
            "stepped wall thickness aluminium cylinder buckling",
            "aluminum tank shell courses external pressure",
            "EN 1999-1-5 A.2 equivalent three section cylinder",
            "铝罐壁 变壁厚 外压 稳定",
            "EN 1999-1-5 阶梯壁厚 圆柱壳 等效长度",
        ),
        inputs=(
            Param(
                "courses",
                "Courses of the wall from the top down.",
                kind="table",
                symbol="j",
                max_rows=20,
                fields=(
                    positive("course_height", "Height of the course.", "mm", "l_j"),
                    positive("course_thickness", "Thickness of the course.", "mm", "t_j"),
                ),
            ),
            positive("radius", "Mean radius of the wall.", "mm", "r"),
            positive(
                "length_factor",
                (
                    "Factor κ of figure A.6 for the ratios l_a/L, t_b/t_a and t_c/t_a. Run once without it to get "
                    "these ratios."
                ),
                "1",
                "κ",
                required=False,
            ),
            PROOF,
            GAMMA_1,
            CLASS,
            TOLERANCE,
            load(
                "external_pressure",
                "Even design pressure from outside, or suction inside.",
                "kPa",
                "q_Ed",
                default=0.0,
                default_reason="Resistance only.",
            ),
            choice(
                "lap_joints",
                "yes for a wall with lap joints.",
                "no",
                "yes",
                default="no",
                default_reason="Butt joints.",
            ),
        ),
        outputs=(
            Output("pressure_resistance", "Even external pressure the wall can resist.", "kPa", "q_Rd"),
            Output("utilization", "Pressure over resistance; at most 1.", "1", "U"),
            Output("governing_course", "Course that governs, counted from the top.", "1", "j_g"),
            Output("length_share", "Length of the top part over the height, for figure A.6.", "1", "r_a"),
            Output("thickness_middle_ratio", "Mean thickness of the middle part over the top part.", "1", "r_b"),
            Output("thickness_bottom_ratio", "Mean thickness of the bottom part over the top part.", "1", "r_c"),
            Output("effective_length", "Length of the equivalent cylinder.", "mm", "l_eff"),
            Output("resistance", "Design resistance stress of the governing course.", "MPa", "σ_θ,Rd"),
            Output("critical_stress", "Critical stress of the governing course.", "MPa", "σ_θ,cr"),
            Output("length_top", "Length of the top part.", "mm", "l_a"),
            Output("length_middle", "Length of the middle part.", "mm", "l_b"),
            Output("length_bottom", "Length of the bottom part.", "mm", "l_c"),
            Output("thickness_top", "Mean thickness of the top part.", "mm", "t_a"),
            Output("length_factor_used", "Factor κ used.", "1", "κ_u", intermediate=True),
        ),
        formulas=(
            "l_a: from the top to the first course with t > 1.5·t_min, at most L/2",
            "l_a ≤ L/3: l_b = l_a, l_c = L − 2·l_a; otherwise l_b = l_c = 0.5·(L − l_a)",
            "t_a, t_b, t_c = Σ(l_j·t_j)/l over each part",
            "l_eff = l_a/κ; without a value κ = l_a/L",
            "σ_θ,cr,eff = 0.92·E·t_a/(ω·r), ω = l_eff/√(r·t_a), or the formula for long shells",
            "σ_θ,cr,j = σ_θ,cr,eff·t_a/t_j; long courses also by their own length",
            "q_Rd = min(α_θ·χ_θ·f_o/γ_M1·t_j/r), times 0.90 with lap joints",
        ),
        assumptions=(
            "Both ends stay round, and the pressure is even over the height.",
            "Offsets between courses are at most 0.5·(t_max − t_min) and 0.5·t_min.",
            "Without κ the whole wall is taken as thick as its top part, which is on the safe side.",
        ),
        limitations=(
            SHELL_NOTE,
            ("The factor κ must be read from figure A.6 of the code; the figure is not reproduced here."),
            "Uneven wind pressure can be entered as its largest value, on the safe side.",
            "Welds that soften the wall are not covered. See mechanical/A-9202 for them.",
        ),
        sources=(
            en1999_5("A.2, A.3.3, tables A.7 and A.8, (A.30) to (A.42)", "Cylinders with steps in wall thickness."),
        ),
        related=(
            "mechanical/A-9202",
            "mechanical/A-9201",
            "mechanical/A-9206",
        ),
        formula=_formula,
    )
)
