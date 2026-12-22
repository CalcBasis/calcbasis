"""mechanical/M-1213 — stresses in a curved beam: hooks, C-frames and links."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._strength import need, optional

CALC_ID = "mechanical/M-1213"
WINKLER = Source(
    title="Bending of a beam with a strongly curved axis (Winkler and Bach)",
    license_status="own_derivation",
    note="Plane sections stay plane, but the fibres on the inside are shorter, so the stress follows a hyperbola: "
    "σ = N/A + M·(r_n − r)/(A·e·r) with the neutral radius r_n = A/∫dA/r and e = r_c − r_n.",
)


def _section(v) -> tuple[float, float, float]:
    """(area, height, distance of the centroid from the inner edge) in mm."""
    kind = v["section"]
    if kind == "circle":
        need(CALC_ID, v, "a round section", "diameter")
        d = v["diameter"]
        return math.pi / 4.0 * d * d, d, d / 2.0
    if kind == "rectangle":
        need(CALC_ID, v, "a rectangle", "height", "inner_width")
        wide = v["inner_width"]
    else:
        need(CALC_ID, v, "a trapezoid", "height", "inner_width", "outer_width")
        wide = v["outer_width"]
    a, h = v["inner_width"], v["height"]
    return h * (a + wide) / 2.0, h, h * (a + 2.0 * wide) / (3.0 * (a + wide))


def _shift(v, area: float, height: float) -> float:
    """r_n, distance of the neutral fibre from the centre of curvature."""
    inner = v["inner_radius"]
    outer = inner + height
    if v["section"] == "circle":
        middle = inner + height / 2.0
        return (middle + math.sqrt(middle**2 - height**2 / 4.0)) / 2.0
    a = v["inner_width"]
    b = a if v["section"] == "rectangle" else v["outer_width"]
    slope = (b - a) / height
    # ∫ (a + slope·(r − r_i))/r dr
    return area / ((a - slope * inner) * math.log(outer / inner) + slope * height)


def _formula(v, ctx):
    force, moment = v["force"] * 1e3, v["moment"] * 1e3
    if force == 0.0 and moment == 0.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: there is no load.", hint="Give force, moment or both.")
    area, height, depth = _section(v)
    inner = v["inner_radius"]
    outer, middle = inner + height, inner + depth
    neutral = _shift(v, area, height)
    offset = middle - neutral
    arm = middle if v["load_distance"] is None else v["load_distance"]
    total = force * arm + moment
    direct = force / area
    at_inner = direct + total * (neutral - inner) / (area * offset * inner)
    at_outer = direct - total * (outer - neutral) / (area * offset * outer)
    if v["section"] == "circle":
        second = math.pi * height**4 / 64.0
    else:
        a = v["inner_width"]
        b = a if v["section"] == "rectangle" else v["outer_width"]
        second = height**3 * (a * a + 4.0 * a * b + b * b) / (36.0 * (a + b))
    out = {
        "stress_inner": at_inner,
        "stress_outer": at_outer,
        "largest_stress": max(abs(at_inner), abs(at_outer)),
        "bending_moment": total / 1e3,
        "area": area,
        "centroid_radius": middle,
        "neutral_radius": neutral,
        "neutral_offset": offset,
        "inner_factor": (neutral - inner) / (area * offset * inner) / (depth / second),
        "outer_factor": (outer - neutral) / (area * offset * outer) / ((height - depth) / second),
    }
    if v["allowable_stress"] is not None:
        out["utilization"] = out["largest_stress"] / v["allowable_stress"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("overstressed", "The largest stress is above the allowable stress.")
    if middle / height > 10.0:
        ctx.warn(
            "nearly_straight",
            "The radius is more than ten times the height; the formulas of a straight beam give almost the same stress.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Curved beam stress: hooks, C-frames and links",
        version="1.0.0",
        summary="Stress at the inside and the outside of a strongly curved bar with round, rectangular or trapezoidal section, for "
        "crane hooks, C-frames, clamps and links.",
        keywords=(
            "curved beam",
            "crane hook stress",
            "c-frame stress",
            "winkler bach",
            "curved bar bending",
            "曲梁应力",
            "吊钩应力",
            "c 形架强度",
            "大曲率梁",
        ),
        inputs=(
            Param(
                "section",
                "Shape of the section.",
                kind="choice",
                choices=("circle", "rectangle", "trapezoid"),
                default="rectangle",
                default_reason="the simplest section",
            ),
            Param(
                "inner_radius",
                "Radius of the inside of the bend.",
                unit="mm",
                symbol="r_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            optional("diameter", "Diameter of a round section.", "mm", "d"),
            optional("height", "Height of the section in the plane of the bend.", "mm", "h"),
            optional("inner_width", "Width of the section at the inside.", "mm", "b_i"),
            optional("outer_width", "Width of a trapezoid at the outside.", "mm", "b_o"),
            Param(
                "force",
                "Force at right angles to the section; plus opens the bend like a load on a hook.",
                unit="kN",
                symbol="F",
                default=0.0,
                default_reason="only a moment",
            ),
            Param(
                "load_distance",
                "Distance from the line of the force to the centroid of the section, on the side of the centre of curvature. "
                "Without it the force goes through the centre of curvature.",
                unit="mm",
                symbol="l",
                required=False,
            ),
            Param(
                "moment",
                "Additional moment at the section; plus opens the bend.",
                unit="N*m",
                symbol="M_0",
                default=0.0,
                default_reason="only a force",
            ),
            optional("allowable_stress", "Allowable stress.", "MPa", "σ_zul"),
        ),
        outputs=(
            Output("stress_inner", "Stress at the inside of the bend; plus is tension.", "MPa", "σ_i"),
            Output("stress_outer", "Stress at the outside of the bend.", "MPa", "σ_o"),
            Output("largest_stress", "Larger of the two without its sign.", "MPa", "σ_max"),
            Output("utilization", "Largest over allowable stress.", "1", "u"),
            Output("bending_moment", "Moment about the centroid of the section.", "N*m", "M"),
            Output("area", "Area of the section.", "mm**2", "A"),
            Output("centroid_radius", "Radius of the centroid.", "mm", "r_c"),
            Output("neutral_radius", "Radius of the neutral fibre.", "mm", "r_n"),
            Output("neutral_offset", "Centroid radius minus neutral radius.", "mm", "e"),
            Output("inner_factor", "Bending stress at the inside over that of a straight beam.", "1", "K_i"),
            Output("outer_factor", "Bending stress at the outside over that of a straight beam.", "1", "K_o"),
        ),
        formulas=(
            "M = F·l + M_0, l = r_c if it is not given",
            "r_n = A/∫(b/r)dr, e = r_c − r_n, r_o = r_i + h",
            "σ_i = F/A + M·(r_n − r_i)/(A·e·r_i)",
            "σ_o = F/A − M·(r_o − r_n)/(A·e·r_o)",
            "circle: r_n = (r_c + √(r_c² − d²/4))/2",
            "rectangle: r_n = h/ln(r_o/r_i)",
            "trapezoid: r_n = A/((b_i − s·r_i)·ln(r_o/r_i) + s·h), s = (b_o − b_i)/h",
        ),
        assumptions=(
            "Plane sections stay plane; the bar bends in the plane of its curvature and the section is symmetric to it.",
            "The material stays elastic.",
        ),
        limitations=(
            "Radial stress is not included. It matters for thin webs and for cast parts that are pulled open.",
            "Thin flanges bend and do not carry the full stress; T and I sections are not covered.",
            "A closed link or ring is statically indeterminate; find its moment first and give it as moment.",
        ),
        sources=(WINKLER,),
        related=("mechanical/M-1503", "mechanical/M-1113"),
        formula=_formula,
    )
)
