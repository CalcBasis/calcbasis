"""mechanical/J-6302 — deflection of a tapered glulam beam (GB/T 50708)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GLU_E, GLU_SCOPE, TIMBER_STATICS, gb50708, missing, scope_error, wrong

CALC_ID = "mechanical/J-6302"


_STEPS = 1200
_FACTORS = {"double": (1.0, 0.66, 3.0, 0.62), "single": (1.1, 0.46, 2.0, 0.43)}  # Table 5.2.5


def _bend(v, line: float, point: float, at: float) -> float:
    """Largest deflection in mm of a simple beam with a varying depth, by the moment-area rule."""
    span, step = v["span"], v["span"] / _STEPS
    low, more = v["end_depth"], v["largest_depth"] - v["end_depth"]
    areas, first = [0.0], [0.0]
    for k in range(_STEPS):
        x = (k + 0.5) * step
        share = 1.0 - abs(1.0 - 2.0 * x / span) if v["shape"] == "double" else x / span
        moment = line * x * (span - x) / 2.0 + point * (x * (span - at) if x < at else at * (span - x)) / span
        bend = 12e12 * moment / (v["modulus"] * v["width"] * (low + more * share) ** 3) * step  # mrad
        areas.append(areas[-1] + bend)
        first.append(first[-1] + bend * x)
    start = areas[-1] - first[-1] / span
    return max(start * k * step - (areas[k] * k * step - first[k]) for k in range(_STEPS + 1))


def _formula(v, ctx):
    low, high, span = v["end_depth"], v["largest_depth"], v["span"]
    if low >= high:
        raise wrong(CALC_ID, "end_depth must be below largest_depth.", "A beam of even depth is mechanical/J-6104.")
    if v["line_load"] == 0.0 and v["point_load"] == 0.0:
        raise missing(CALC_ID, "there is no load.", "Give line_load or point_load.")
    at = v["load_position"]
    if v["point_load"] > 0.0:
        if at is None:
            raise missing(CALC_ID, "point_load needs load_position.", "Give its distance from the lower end.")
        if at >= span:
            raise wrong(CALC_ID, "the load is beyond the span.", "Check load_position.")
    growth = (high - low) / low
    middle, first, end, second = _FACTORS[v["shape"]]
    if growth > end * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"the table ends at C_h = {end:.0f}.", "Use a deeper end.")
    factor = 1.0 + (first if growth <= middle else second) * growth
    equal = factor * low
    even = 5e12 * v["line_load"] * span**4 / (32.0 * v["modulus"] * v["width"] * equal**3)
    total = even + (_bend(v, 0.0, v["point_load"], at) if v["point_load"] > 0.0 else 0.0)
    limit = 1000.0 * span / v["limit_ratio"]
    if total > limit * (1.0 + 1e-9):
        ctx.warn("too_flexible", "The deflection is above the limit.")
    return {
        "deflection": total,
        "exact_deflection": _bend(v, v["line_load"], v["point_load"], at or 0.0),
        "equivalent_depth": equal,
        "depth_factor": factor,
        "growth": growth,
        "limit": limit,
        "utilization": total / limit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of a tapered glulam beam (GB/T 50708)",
        version="1.0.0",
        summary="Deflection of a glulam beam with one or two slopes from its equivalent depth, with an exact integration beside it that also takes a point load.",
        keywords=(
            "deflection",
            "tapered beam",
            "equivalent depth",
            "挠度",
            "变截面梁",
            "等效截面高度",
            "折算系数",
            "GB/T 50708",
            "glulam",
            "glued laminated timber",
            "胶合木",
            "木结构",
        ),
        inputs=(
            Param(
                "shape",
                "single: the depth grows from one support to the other. double: equal slopes that meet at midspan.",
                kind="choice",
                choices=("single", "double"),
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "end_depth", "Depth at the lower end.", unit="mm", symbol="h_a", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "largest_depth",
                "Depth at the high end, or at midspan of a double slope.",
                unit="mm",
                symbol="h_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("span", "Span.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "line_load",
                "Even characteristic load.",
                unit="kN/m",
                symbol="q_k",
                required=False,
                default=0.0,
                default_reason="no even load",
                hard_min=0.0,
            ),
            Param(
                "point_load",
                "Characteristic point load.",
                unit="kN",
                symbol="P_k",
                required=False,
                default=0.0,
                default_reason="no point load",
                hard_min=0.0,
            ),
            Param(
                "load_position",
                "Distance of the point load from the lower end.",
                unit="m",
                symbol="c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GLU_E,
            Param(
                "limit_ratio",
                "Span over the allowed deflection, for example 250 for floor beams.",
                symbol="l/w",
                required=False,
                default=250.0,
                default_reason="floor beams",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "deflection",
                "Deflection: the even load by the equivalent depth, plus the point load by integration.",
                "mm",
                "w",
            ),
            Output("exact_deflection", "Largest deflection of all loads by integration.", "mm", "w_x"),
            Output("equivalent_depth", "Depth of an even beam with the same deflection.", "mm", "h_c"),
            Output("depth_factor", "Factor of the depth at the lower end.", "1", "k_c"),
            Output("growth", "Growth of the depth.", "1", "C_h"),
            Output("limit", "Allowed deflection.", "mm", "w_lim"),
            Output("utilization", "Largest utilization.", "1", "U"),
        ),
        formulas=(
            "h_c = k_c·h_a, C_h = (h_b - h_a)/h_a",
            "double: k_c = 1 + 0.66·C_h (C_h ≤ 1), 1 + 0.62·C_h (C_h ≤ 3)",
            "single: k_c = 1 + 0.46·C_h (C_h ≤ 1.1), 1 + 0.43·C_h (C_h ≤ 2)",
            "w_q = 5·q_k·l⁴/(32·E·b·h_c³)",
            "w'' = -M(x)/(E·I(x)) for the point load and the exact value",
        ),
        assumptions=(
            "Simple beam; bending only, without the deformation from shear and without creep.",
            "The point load adds its own largest deflection, on the safe side.",
        ),
        limitations=(
            GLU_SCOPE,
            "The factor k_c holds for an even load. The integration holds for both loads.",
        ),
        sources=(
            gb50708("4.2.5, 5.2.5, Table 5.2.5", "Equation 5.2.5. Point loads are left to elastic theory."),
            TIMBER_STATICS,
        ),
        related=(
            "mechanical/J-6301",
            "mechanical/J-6104",
            "mechanical/J-6706",
            "mechanical/J-6408",
        ),
        formula=_formula,
    )
)
