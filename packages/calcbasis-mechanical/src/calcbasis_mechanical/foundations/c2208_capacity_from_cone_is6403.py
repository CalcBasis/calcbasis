"""mechanical/C-2208 — Bearing capacity of a footing from cone tests (IS 6403)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import SAFETY, is6403
from ._gb import not_negative, positive

CALC_ID = "mechanical/C-2208"
SCOPE = "Follows IS 6403:1981. A newer edition may differ."
KGF = 98.0665  # kPa for 1 kgf/cm2
LEVELS = (0.0246, 0.0625, 0.125, 0.1875, 0.25)
# footing width in cm at which the lines of Figure 2 reach these levels, for depth/width of 0, 0.5 and 1
CURVES = (
    (0.0, (36.3, 88.5, 179.0, 264.0, 350.5)),
    (0.5, (25.3, 60.4, 121.4, 181.3, 240.7)),
    (1.0, (22.5, 46.7, 89.0, 132.4, 175.8)),
)
CLAY = {"normally_consolidated_clay": (18.0, 15.0), "overconsolidated_clay": (26.0, 22.0)}
SHAPES = {"strip": 1.0, "square": 1.3, "circle": 1.3}


def _chart(width, ratio):
    """q_d/q_c of Figure 2 at a width in cm, straight lines between the read points and between the curves."""

    def on(curve):
        for x1, x2, y1, y2 in zip(curve, curve[1:], LEVELS, LEVELS[1:], strict=False):
            if width <= x2:
                return y1 + (y2 - y1) * (width - x1) / (x2 - x1)
        return None

    if width < CURVES[0][1][0] * (1.0 - 1e-9):
        return None
    for (r1, low), (r2, high) in zip(CURVES, CURVES[1:], strict=False):
        if ratio <= r2:
            a, b = on(low), on(high) if ratio > r1 else on(low)
            return None if a is None or b is None else a + (b - a) * (ratio - r1) / (r2 - r1)
    return None


def _formula(v, ctx):
    cone, width, depth = v["cone_resistance"], v["width"], v["depth"]
    ratio = depth / width
    if v["soil"] == "sand":
        if ratio > 1.0:
            ctx.warn("depth_limited", "The chart ends at a depth equal to the width. This depth is used.")
        factor = _chart(100.0 * width, min(ratio, 1.0))
        if factor is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: Figure 2 does not reach this width ({width:.4g} m at a depth of {min(ratio, 1.0):.3g} widths).",
                hint="The chart runs from about 0.36 m to 3.5 m for a footing on the surface, and to 1.76 m at a depth equal to the width. Use the friction angle and mechanical/C-2304.",
            )
        if v["shape"] != "strip":
            ctx.warn("strip_chart", "The chart is for strip footings. It is used here without a shape factor.")
        ultimate, result = factor * cone, {"cone_factor": factor}
    else:
        weak, strong = CLAY[v["soil"]]
        limit = 20.0 * KGF
        if (v["soil"] == "normally_consolidated_clay") != (cone < limit):
            ctx.warn(
                "soil_and_cone_differ",
                f"The standard ties normally consolidated clay to a cone resistance below {limit / 1000.0:.3g} MPa and overconsolidated clay to values above it.",
            )
        shape = v["shape"]
        if shape == "rectangle":
            length = v["length"]
            if length is None or length < width:
                raise CalcError(
                    "missing_input" if length is None else "invalid_value",
                    f"{CALC_ID}: a rectangle needs length, and it must not be below width.",
                    hint="width is the shorter side.",
                )
            sc = 1.0 + 0.2 * width / length
        else:
            sc = SHAPES[shape]
        ultimate = 5.14 * cone / weak * sc
        result = {"undrained_strength": cone / weak, "upper_strength": cone / strong, "shape_factor": sc}
    return {
        "net_ultimate_capacity": ultimate,
        "net_safe_capacity": ultimate / v["safety_factor"],
        "depth_ratio": ratio,
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing capacity of a footing from cone tests (IS 6403)",
        version="1.0.0",
        summary="Ultimate bearing capacity of a shallow footing from the static cone resistance, for sand by the chart of IS 6403:1981 and for clay through the undrained strength.",
        keywords=(
            "cone penetration test",
            "static cone",
            "CPT bearing capacity",
            "IS 6403",
            "cone resistance",
            "undrained strength from cone",
            "静力触探承载力",
            "锥尖阻力",
            "静力触探估算地基承载力",
            "印度规范承载力",
        ),
        inputs=(
            Param(
                "soil",
                "Soil below the footing.",
                kind="choice",
                choices=("sand", "normally_consolidated_clay", "overconsolidated_clay"),
            ),
            positive(
                "cone_resistance",
                "Static cone resistance: for each sounding the mean from the base down to 1.5 to 2 widths, then the lowest of these means.",
                "kPa",
                "q_c",
            ),
            positive("width", "Width of the footing.", "m", "B"),
            not_negative("depth", "Depth of the base below the ground.", "m", "D_f"),
            Param("shape", "Shape of the base.", kind="choice", choices=("strip", "rectangle", "square", "circle")),
            positive("length", "Longer side of a rectangle.", "m", "L", False),
            SAFETY,
        ),
        outputs=(
            Output("net_ultimate_capacity", "Net ultimate bearing capacity.", "kPa", "q_d"),
            Output("net_safe_capacity", "Net ultimate capacity over the safety factor.", "kPa", "q_ns"),
            Output("cone_factor", "Sand: ratio of bearing capacity to cone resistance from the chart.", "1", "k_c"),
            Output("undrained_strength", "Clay: undrained strength, lower end of the range.", "kPa", "c"),
            Output("upper_strength", "Clay: undrained strength, upper end of the range.", "kPa", "c_2"),
            Output("shape_factor", "Clay: shape factor.", "1", "s_c"),
            Output("depth_ratio", "Depth over width.", "1", "t_D"),
        ),
        formulas=(
            "sand: q_d = k_c·q_c, k_c from Figure 2 for B and t_D = D_f/B ≤ 1",
            "clay: c = q_c/18 to c_2 = q_c/15 (normally consolidated)",
            "clay: c = q_c/26 to c_2 = q_c/22 (overconsolidated)",
            "clay: q_d = 5.14·c·s_c, s_c = 1 + 0.2·B/L; square and circle 1.3",
            "q_ns = q_d/F_S",
        ),
        assumptions=(
            "The sand has no cohesion; the clay is saturated and loaded quickly.",
            "Between the curves of the chart the factor is linear in the depth.",
        ),
        limitations=(
            SCOPE,
            "The chart was read from a scan, to about 2 %. Along the curve for the surface it is close to B/14 m.",
            "The depth factor of clay is left out, on the safe side. With the soil put back and compacted use mechanical/C-2304.",
            "Settlement decides for wide footings on sand, see mechanical/C-3102.",
        ),
        sources=(
            is6403(
                "5.2.3 with Figure 2, 5.3.1.1 and 5.3.1.2",
                "Cone method for sand, undrained strength from the cone for clay.",
            ),
        ),
        related=(
            "mechanical/C-2304",
            "mechanical/C-1204",
            "mechanical/C-2305",
            "mechanical/C-3102",
        ),
        formula=_formula,
    )
)
