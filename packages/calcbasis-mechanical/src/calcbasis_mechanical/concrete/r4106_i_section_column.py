"""mechanical/R-4106 — I- or T-section column with a moment (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    BOTTOM_FLANGE,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    TOP_FLANGE,
    compressed,
    flanges,
    gb50010,
    limit_depth,
    stress_block,
)
from ._column import extra_eccentricity, solve

CALC_ID = "mechanical/R-4106"


def _formula(v, ctx):
    b, h, far, near = v["width"], v["height"], v["tension_cover"], v["compression_cover"]
    wide, thick, low_wide, low_thick = flanges(v, CALC_ID)
    if near is None:
        near = far
    grade = v["concrete"]
    alpha, beta = stress_block(grade)
    fc = CONCRETE[grade][0]
    stress = alpha * fc
    _, fy, _ = STEEL[v["steel"]]
    h0 = h - far
    limit = limit_depth(grade, v["steel"])
    if far + near >= h or 2.0 * near > limit * h0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bars lie too deep in the section, those near the force would not yield.",
            hint="Reduce the covers or make the section higher.",
        )
    force = v["force"] * 1e3
    lower, upper = v["tension_steel"], v["compression_steel"]
    pieces = ((b, h, h / 2.0), (wide - b, thick, thick / 2.0), (low_wide - b, low_thick, h - low_thick / 2.0))
    area = sum(p * q for p, q, _ in pieces)
    centre = sum(p * q * y for p, q, y in pieces) / area

    def zone(x):
        depth = min(x, h)
        push, first = compressed(depth, b, wide, thick)
        deep = max(depth - (h - low_thick), 0.0)
        return push + (low_wide - b) * deep, first + (low_wide - b) * deep * (h - low_thick + deep / 2.0)

    def bar_stress(x):
        ratio = x / h0
        return fy if ratio <= limit else max(fy * (ratio - beta) / (limit - beta), -fy)

    last = (2.0 * beta - limit) * h0
    whole = stress * area + fy * (lower + upper)
    if force >= whole:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the force alone is above the strength of the section.",
            hint="Use a larger section or more bars.",
        )
    x = solve(lambda depth: stress * zone(depth)[0] + fy * upper - bar_stress(depth) * lower - force, 0.0, max(last, h))
    if x < 2.0 * near:
        start = fy * lower * (h0 - near) / force + centre - near
    else:
        push, first = zone(x)
        start = (stress * (push * h0 - first) + fy * upper * (h0 - near)) / force - (h0 - centre)
    extra = extra_eccentricity(h)
    strength = force * max(start - extra, 0.0) / 1e6
    result = {
        "moment_strength": strength,
        "pressed_depth": min(x, h),
        "relative_depth": min(x, h) / h0,
        "limit_ratio": limit,
        "bar_stress": bar_stress(x),
        "start_eccentricity": start,
        "extra_eccentricity": extra,
        "centroid": centre,
        "area": area,
        "axial_ratio": force / (fc * area),
    }
    if v["moment"] is not None:
        if strength <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: with this force the section carries no moment beyond the extra eccentricity.",
                hint="Use a larger section or more bars.",
            )
        result["utilization"] = 100.0 * v["moment"] / strength
        if v["moment"] > strength * (1.0 + 1e-9):
            ctx.warn("overloaded", "The moment is above the strength together with this force.")
        if force > fc * area and lower != upper:
            inner = h - near
            arm = centre - near - (v["moment"] * 1e6 / force - extra)
            hold = fc * (
                b * h * (inner - h / 2.0)
                + (low_wide - b) * low_thick * (inner - low_thick / 2.0)
                + (wide - b) * thick * (thick / 2.0 - near)
            ) + fy * lower * (inner - far)
            result["reverse_utilization"] = 100.0 * force * arm / hold
            if force * arm > hold * (1.0 + 1e-9):
                ctx.warn("far_side_crushes", "The side away from the force may crush first. Add bars there.")
    if x > limit * h0:
        ctx.warn("small_eccentricity", "The far bars do not yield in tension. The section fails by crushing.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="I- or T-section column with a moment (GB/T 50010)",
        version="1.0.0",
        summary="Moment that an I-, T- or box-shaped column section can carry together with an axial compression, to GB/T 50010, 6.2.18.",
        keywords=(
            "I-section column",
            "T-section column",
            "eccentric compression",
            "axial force and bending",
            "flange",
            "GB/T 50010",
            "I形截面柱",
            "工字形柱",
            "T形截面偏心受压",
            "偏心受压构件",
            "正截面受压承载力",
        ),
        inputs=(
            positive("force", "Design axial compression.", "kN", "N"),
            positive(
                "moment",
                "Design moment with the second-order part (mechanical/R-4103), for a check.",
                "kN*m",
                "M",
                False,
            ),
            positive("width", "Width of the web. For a box, the width of both webs together.", "mm", "b"),
            positive("height", "Height of the section in the direction of bending.", "mm", "h"),
            *TOP_FLANGE,
            *BOTTOM_FLANGE,
            positive("tension_steel", "Area of the bars on the side away from the force.", "mm**2", "A_s"),
            positive("compression_steel", "Area of the bars on the side of the force.", "mm**2", "A'_s"),
            positive("tension_cover", "From the far edge to the centre of the bars there.", "mm", "a_s"),
            positive(
                "compression_cover",
                "From the edge near the force to the centre of the bars there. Left out: as on the other side.",
                "mm",
                "a'_s",
                False,
            ),
            CONCRETE_GRADE,
            BARS,
        ),
        outputs=(
            Output("moment_strength", "Moment that the section carries with this force.", "kN*m", "M_u"),
            Output("utilization", "Moment over this strength.", "percent", "η"),
            Output(
                "reverse_utilization", "Check of the far side, only if N > f_c·A and the bars differ.", "percent", "η_r"
            ),
            Output("pressed_depth", "Depth of the stress block.", "mm", "x"),
            Output("relative_depth", "The same over the effective depth.", "1", "ξ"),
            Output("limit_ratio", "Largest relative depth with yielding bars.", "1", "ξ_b"),
            Output("bar_stress", "Stress of the far bars, tension positive.", "MPa", "σ_s"),
            Output("start_eccentricity", "Eccentricity that the section carries.", "mm", "e_i"),
            Output("extra_eccentricity", "Extra eccentricity of the code.", "mm", "e_a"),
            Output("centroid", "From the edge near the force to the centroid.", "mm", "y"),
            Output("area", "Area of the section.", "mm**2", "A"),
            Output("axial_ratio", "Force over f_c·A.", "1", "n"),
        ),
        formulas=(
            "N = α_1·f_c·A_c(x) + f'_y·A'_s - σ_s·A_s, A_c: the parts of web and flanges within x",
            "σ_s = f_y for ξ ≤ ξ_b, else f_y·(ξ - β_1)/(ξ_b - β_1) ≥ -f'_y",
            "N·(e_i + h_0 - y) = α_1·f_c·S_c(x) + f'_y·A'_s·(h_0 - a'_s), S_c: first moment of A_c about the far bars",
            "x < 2·a'_s: N·(e_i - y + a'_s) = f_y·A_s·(h_0 - a'_s)",
            "M_u = N·(e_i - e_a), e_a = max(20 mm, h/30)",
            "η_r = N·(y - a'_s - e_0 + e_a)/(f_c·[b·h·(h'_0 - h/2) + (b_f - b)·h_f·(h'_0 - h_f/2) + (b'_f - b)·h'_f·(h'_f/2 - a'_s)] + f'_y·A_s·(h'_0 - a_s))",
        ),
        assumptions=(
            "Plane sections stay plane, and concrete carries no tension.",
            "The force lies on the axis of symmetry of the section, on the side of the pressed flange.",
        ),
        limitations=(
            SCOPE,
            "The width of a flange that counts is limited, see R-1409.",
            "Bars along the web are left out; see R-4107 for a rectangle.",
            "Check the strength without a moment across the section as well (6.2.15).",
        ),
        sources=(
            gb50010("6.2.17, 6.2.18", "Eccentric compression of I-sections."),
            gb50010("6.2.5, 6.2.8", "Extra eccentricity and stress of the far bars."),
        ),
        related=(
            "mechanical/R-4105",
            "mechanical/R-4107",
            "mechanical/R-1409",
        ),
        formula=_formula,
    )
)
