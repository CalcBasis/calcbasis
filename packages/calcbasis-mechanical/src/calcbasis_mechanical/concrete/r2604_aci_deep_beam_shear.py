"""mechanical/R-2604 — Shear strength of a deep beam on two supports (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._aci import (
    FC,
    FY_TIE,
    INCH,
    PSI,
    SCOPE_CODES,
    SHEAR,
    aci318,
    check_depth,
    check_range,
    root_stress,
    tie_yield,
)

CALC_ID = "mechanical/R-2604"


def _formula(v, ctx):
    f, d, h, b, span = v["concrete_strength"], v["effective_depth"], v["height"], v["width"], v["clear_span"] * 1000.0
    check_range("aci318_95", f, None, CALC_ID)
    check_depth(d, h, CALC_ID)
    slender = span / d
    if slender >= 5.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the clear span is {slender:.3g} times the effective depth, so this is not a deep beam.",
            hint="Use the rules for common beams from 5 times on.",
        )
    if (v["uniform_load"] is None) == (v["point_load"] is None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give either uniform_load or point_load.",
            hint="point_load is one of two equal loads at the same distance from both supports.",
        )
    if v["uniform_load"] is not None:
        if v["load_distance"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: load_distance belongs to point_load.",
                hint="Leave it out with uniform_load.",
            )
        x = min(0.15 * span, d)
        force = v["uniform_load"] * (span / 2.0 - x)
        moment = v["uniform_load"] * x * (span - x) / 2.0
    else:
        a = v["load_distance"]
        if a is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: point_load needs load_distance.",
                hint="Distance from the face of the support to the load, in mm.",
            )
        if a > span / 2.0 * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: load_distance must not be above half of the clear span.",
                hint="Measure from the nearer support.",
            )
        x = min(0.5 * a, d)
        force = v["point_load"] * 1000.0
        moment = force * x
    root = root_stress(f)
    lever = moment / (force * d)
    factor = 1.0
    if v["method"] == "simple":
        stress = 2.0 * root
    else:
        if v["bending_steel"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the detailed method needs bending_steel.",
                hint="Give the area of the tension bars, or choose method simple.",
            )
        factor = min(max(3.5 - 2.5 * lever, 1.0), 2.5)
        stress = min(factor * (1.9 * root + 2500.0 * PSI * v["bending_steel"] / (b * d) / lever), 6.0 * root)
    fy = tie_yield(v["tie_strength"])
    s, s2 = v["vertical_spacing"], v["horizontal_spacing"]
    steel = (
        (v["vertical_area"] / s * (1.0 + slender) / 12.0 + v["horizontal_area"] / s2 * (11.0 - slender) / 12.0) * fy * d
    )
    most = (8.0 if slender < 2.0 else 2.0 / 3.0 * (10.0 + slender)) * root * b * d
    total = min(stress * b * d + steel, most)
    if stress * b * d + steel > most * (1.0 + 1e-9):
        ctx.warn("size_governs", "The size of the section limits the strength. More web steel does not help (11.8.4).")
    use = 100.0 * force / (SHEAR * total)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("shear_too_high", f"The shear force uses {use:.4g} % of the design strength.")
    if v["vertical_area"] < 0.0015 * b * s * (1.0 - 1e-9) or v["horizontal_area"] < 0.0025 * b * s2 * (1.0 - 1e-9):
        ctx.warn(
            "too_little_web_steel",
            "The web needs at least 0.0015 vertical and 0.0025 horizontal steel (11.8.9 and 11.8.10).",
        )
    if s > min(d / 5.0, 18.0 * INCH) * (1.0 + 1e-9) or s2 > min(d / 3.0, 18.0 * INCH) * (1.0 + 1e-9):
        ctx.warn("spacing_too_large", "The web bars are too far apart (11.8.9 and 11.8.10).")
    if h / span > 0.8 * (1.0 + 1e-9):
        ctx.warn(
            "deep_in_bending",
            "The height is above 0.8 of the clear span. Design the bending steel for strains that are not linear (10.7.1).",
        )
    return {
        "utilization": use,
        "design_strength": SHEAR * total / 1000.0,
        "shear_force": force / 1000.0,
        "critical_distance": x,
        "critical_moment": moment / 1e6,
        "concrete_part": SHEAR * stress * b * d / 1000.0,
        "steel_part": SHEAR * steel / 1000.0,
        "largest_strength": SHEAR * most / 1000.0,
        "deep_factor": factor,
        "slenderness": slender,
        "least_vertical": 1000.0 * 0.0015 * b,
        "least_horizontal": 1000.0 * 0.0025 * b,
        "vertical_limit": min(d / 5.0, 18.0 * INCH),
        "horizontal_limit": min(d / 3.0, 18.0 * INCH),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of a deep beam on two supports (ACI 318-95)",
        version="1.0.0",
        summary="Design shear force of a simply supported deep beam with an even load or two equal point loads on top, with vertical and horizontal bars in the web, to ACI 318-95, 11.8.",
        keywords=(
            "deep beam",
            "shear strength",
            "web reinforcement",
            "horizontal bars",
            "transfer girder",
            "point loads",
            "span to depth",
            "ACI 318",
            "深梁",
            "深受弯构件",
            "美标深梁",
            "受剪承载力",
            "水平分布筋",
            "转换梁",
        ),
        inputs=(
            positive("clear_span", "Clear span between the faces of the supports.", "m", "l_n"),
            positive("width", "Width of the beam.", "mm", "b_w"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("effective_depth", "Effective depth.", "mm", "d"),
            positive("uniform_load", "Factored load spread evenly on top of the beam.", "kN/m", "w_u", False),
            positive(
                "point_load",
                "One of two equal factored loads on top. Two loads in the middle of the span make one load of twice this size.",
                "kN",
                "P_u",
                False,
            ),
            positive("load_distance", "From the face of the support to the point load.", "mm", "a", False),
            FC,
            positive("vertical_area", "Area of the vertical web bars at one place, all faces.", "mm**2", "A_v"),
            positive("vertical_spacing", "Spacing of the vertical bars along the beam.", "mm", "s"),
            positive("horizontal_area", "Area of the horizontal web bars at one level, all faces.", "mm**2", "A_vh"),
            positive("horizontal_spacing", "Spacing of the horizontal bars over the height.", "mm", "s_2"),
            FY_TIE,
            Param(
                "method",
                "simple: concrete part from its strength only. detailed: with the moment and the bending steel.",
                kind="choice",
                choices=("simple", "detailed"),
                default="simple",
                default_reason="safe and short",
            ),
            positive("bending_steel", "detailed: area of the tension bars.", "mm**2", "A_s", False),
        ),
        outputs=(
            Output("utilization", "Shear force over the design shear force.", "percent", "η"),
            Output("design_strength", "Design shear force with φ = 0.85.", "kN", "φV_n"),
            Output("shear_force", "Factored shear force at the critical section.", "kN", "V_u"),
            Output("critical_distance", "From the face of the support to the critical section.", "mm", "x"),
            Output("critical_moment", "Factored moment there.", "kN*m", "M_u"),
            Output("concrete_part", "Part of the concrete.", "kN", "φV_c"),
            Output("steel_part", "Part of the web steel.", "kN", "φV_s"),
            Output("largest_strength", "Largest design shear force of this section.", "kN", "V_max"),
            Output("deep_factor", "Gain of the concrete part from the small span.", "1", "k"),
            Output("slenderness", "Clear span over effective depth.", "1", "λ"),
            Output("least_vertical", "Least vertical web steel per metre.", "mm**2/m", "a_v"),
            Output("least_horizontal", "Least horizontal web steel per metre.", "mm**2/m", "a_h"),
            Output("vertical_limit", "Largest spacing of the vertical bars.", "mm", "s_max"),
            Output("horizontal_limit", "Largest spacing of the horizontal bars.", "mm", "s_2m"),
        ),
        formulas=(
            "x = 0.15·l_n for an even load, 0.5·a for point loads, x ≤ d",
            "V_u = w_u·(l_n/2 − x) or P_u",
            "M_u = w_u·x·(l_n − x)/2 or P_u·x",
            "φV_n = φV_c + φV_s ≤ V_max, λ = l_n/d",
            "simple: φV_c = 0.85·2·√f_ck·b_w·d, in psi",
            "detailed: φV_c = 0.85·k·[1.9·√f_ck + 2500·A_s/(b_w·d)·V_u·d/M_u]·b_w·d ≤ 0.85·6·√f_ck·b_w·d",
            "k = 3.5 − 2.5·M_u/(V_u·d), 1 to 2.5",
            "φV_s = 0.85·[A_v/s·(1 + λ)/12 + A_vh/s_2·(11 − λ)/12]·f_yv·d",
            "V_max = 0.85·8·√f_ck·b_w·d for λ < 2, else 0.85·(2/3)·(10 + λ)·√f_ck·b_w·d",
            "a_v = 0.0015·b_w, s_max = d/5 ≤ 18 in",
            "a_h = 0.0025·b_w, s_2m = d/3 ≤ 18 in",
        ),
        assumptions=(
            "The loads press the top and the supports press the bottom, so that struts can form between them.",
            "The web steel found at the critical section runs through the whole span (11.8.10).",
        ),
        limitations=(
            SCOPE_CODES,
            "Simply supported beams only. Continuous deep beams have their own rule (11.8.3).",
            "For normal weight concrete. The bending steel and its anchorage at the supports are not checked.",
            "The own weight of the beam belongs to the load.",
        ),
        sources=(
            aci318("11.8", "Shear strength of deep beams."),
            aci318("10.7", "Deep beams in bending."),
        ),
        related=(
            "mechanical/R-2602",
            "mechanical/R-2706",
        ),
        formula=_formula,
    )
)
