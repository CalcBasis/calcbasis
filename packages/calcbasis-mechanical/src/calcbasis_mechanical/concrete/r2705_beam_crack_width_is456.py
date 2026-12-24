"""mechanical/R-2705 — Crack width of a beam (IS 456)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    CUBE_STRENGTH,
    ES,
    SCOPE_IS,
    Section,
    check_range,
    cracked_section,
    is456,
)

CALC_ID = "mechanical/R-2705"


def _formula(v, ctx):
    f, fy, bar = v["concrete_strength"], v["yield_strength"], v["bar_diameter"]
    check_range("is456", f, fy, CALC_ID)
    b, h, d, steel, cover = v["width"], v["height"], v["effective_depth"], v["steel_area"], v["cover"]
    if d >= h or cover + bar / 2.0 > (h - d) * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth does not fit to height, cover and bar_diameter.",
            hint="height − effective_depth is at least cover + bar_diameter/2.",
        )
    modulus = v["concrete_modulus"] if v["concrete_modulus"] is not None else 5000.0 * math.sqrt(f)
    ratio = ES / modulus
    x, inertia = cracked_section(Section(b, b, 0.0, h, d, steel, 0.0, 0.0), ratio)
    stress = ratio * v["moment"] * 1e6 * (d - x) / inertia
    side = cover if v["side_cover"] is None else v["side_cover"]

    def width(level, away):
        strain = stress / ES * (level - x) / (d - x) - b * (h - x) * (level - x) / (3.0 * ES * steel * (d - x))
        return max(3.0 * away * strain / (1.0 + 2.0 * (away - cover) / (h - x)), 0.0), strain

    under = h - d
    between = max(math.hypot(v["bar_spacing"] / 2.0, under) - bar / 2.0, cover)
    corner = max(math.hypot(side + bar / 2.0, under) - bar / 2.0, cover)
    bottom, strain = width(h, between)
    edge, _ = width(h, corner)
    result = {
        "compression_depth": x,
        "steel_stress": stress,
        "mean_strain": 1e6 * max(strain, 0.0),
        "bottom_distance": between,
        "bottom_width": bottom,
        "corner_distance": corner,
        "corner_width": edge,
    }
    largest = max(bottom, edge)
    level, away = v["side_level"], v["side_distance"]
    if (level is None) != (away is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a point on the side needs side_level and side_distance.",
            hint="Give both, or leave both out.",
        )
    if level is not None:
        if not x < level <= h or away < cover * (1.0 - 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the point on the side must lie in the tension zone, and not closer to a bar than the cover.",
                hint=f"side_level goes from the top edge, here above {x:.4g} mm.",
            )
        result["side_width"], _ = width(level, away)
        largest = max(largest, result["side_width"])
    limit = {"dry": 0.3, "moist": 0.2, "aggressive": 0.1}[v["exposure"]]
    result.update({"crack_width": largest, "limit": limit, "utilization": 100.0 * largest / limit})
    if largest > limit * (1.0 + 1e-9):
        ctx.warn(
            "crack_too_wide", "The cracks are wider than the limit. Use more or thinner bars at a smaller spacing."
        )
    if stress > 0.8 * fy * (1.0 + 1e-9):
        ctx.warn("steel_stress_too_high", "The steel stress is above 0.8·f_y, so the formula does not hold.")
    if largest == 0.0:
        ctx.warn("no_crack", "The formula gives no strain left for a crack, so the beam stays nearly free of cracks.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crack width of a beam (IS 456)",
        version="1.0.0",
        summary="Width of cracks at the bottom edge, at the corner and at a point on the side of a reinforced beam under service loads, to IS 456:2000, Annex F.",
        keywords=(
            "crack width",
            "beam crack",
            "serviceability",
            "Annex F",
            "IS 456",
            "Indian standard",
            "印度规范",
            "裂缝宽度",
            "梁裂缝",
            "正常使用",
        ),
        inputs=(
            positive("moment", "Bending moment under service loads, without load factors.", "kN*m", "M"),
            positive("width", "Width of the beam at the bars in tension.", "mm", "b"),
            positive("height", "Whole height.", "mm", "h"),
            positive("effective_depth", "Effective depth.", "mm", "d"),
            positive("steel_area", "Bars in tension.", "mm**2", "A_s"),
            positive("bar_diameter", "Diameter of these bars.", "mm", "φ"),
            positive(
                "bar_spacing",
                "Largest distance between the centres of two bars next to each other in the bottom layer.",
                "mm",
                "s",
            ),
            positive("cover", "Smallest cover of the long bars.", "mm", "C_min"),
            positive(
                "side_cover", "Cover of the corner bar at the side face, if it is not the same.", "mm", "c_s", False
            ),
            CUBE_STRENGTH,
            Param(
                "yield_strength",
                "Characteristic yield strength of the bars.",
                unit="MPa",
                symbol="f_y",
                default=500.0,
                default_reason="Fe 500",
                hard_min=250.0,
                hard_max=500.0,
            ),
            positive(
                "concrete_modulus",
                "Modulus of the concrete. Left out: 5000·√f_ck. For long loads give a smaller one that includes creep.",
                "MPa",
                "E_c",
                False,
            ),
            Param(
                "exposure",
                "dry: cracks do no harm. moist: weather, water, soil or ground water. aggressive: such as severe exposure in Table 3.",
                kind="choice",
                choices=("dry", "moist", "aggressive"),
                default="dry",
                default_reason="inside a building",
            ),
            positive(
                "side_level", "For a point on the side face: its distance from the pressed edge.", "mm", "a", False
            ),
            positive(
                "side_distance", "Distance from this point to the surface of the nearest long bar.", "mm", "a_cr", False
            ),
        ),
        outputs=(
            Output("crack_width", "Largest of the widths.", "mm", "w_max"),
            Output("limit", "Largest width that the code suggests.", "mm", "w_lim"),
            Output("utilization", "Width over limit.", "percent", "η"),
            Output("bottom_width", "Crack width at the bottom, midway between two bars.", "mm", "w_b"),
            Output("corner_width", "Crack width at the bottom corner.", "mm", "w_c"),
            Output("side_width", "Crack width at the point on the side.", "mm", "w_s"),
            Output("steel_stress", "Stress of the bars in the cracked section.", "MPa", "f_s"),
            Output("compression_depth", "Depth of the neutral axis.", "mm", "x"),
            Output("mean_strain", "Mean strain at the bottom edge, in millionths.", "1", "ε_m"),
            Output("bottom_distance", "Distance from the bottom point to the nearest bar.", "mm", "a_b"),
            Output("corner_distance", "Distance from the corner to the nearest bar.", "mm", "a_c"),
        ),
        formulas=(
            "w = 3·a_cr·ε_m/(1 + 2·(a_cr − C_min)/(h − x))",
            "ε_m = ε_1 − b·(h − x)·(a − x)/(3·E_s·A_s·(d − x)), ε_1 = f_s/E_s·(a − x)/(d − x)",
            "b·x²/2 = m·A_s·(d − x), I = b·x³/3 + m·A_s·(d − x)², f_s = m·M·(d − x)/I, m = E_s/E_c",
            "Bottom and corner: a = h",
            "a_b = √((s/2)² + (h − d)²) − φ/2",
            "a_c = √((c_s + φ/2)² + (h − d)²) − φ/2",
            "w_lim = 0.3, 0.2 or 0.1 mm",
        ),
        assumptions=(
            "A rectangle without bars in the pressed zone. Steel and concrete are elastic, E_s = 200000 MPa.",
            "The concrete between the cracks helps as the printed formula of the code says.",
        ),
        limitations=(
            SCOPE_IS,
            "The formula only holds while the strain of the bars is at most 0.8·f_y/E_s.",
            "The bars of the bottom layer are taken at the effective depth. With more layers the true distance to the nearest bar is smaller.",
            "A real beam can have a few wider cracks.",
        ),
        sources=(
            is456("Annex F", "Crack width and mean strain."),
            is456("35.3.2", "Limits of the crack width."),
            is456("6.2.3.1", "Modulus of the concrete."),
        ),
        related=(
            "mechanical/C-1415",
            "mechanical/R-2704",
            "mechanical/R-2509",
            "mechanical/R-2401",
        ),
        formula=_formula,
    )
)
