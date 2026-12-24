"""mechanical/R-7406 — Prestressed concrete beam with a steel section inside (JGJ 369)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    STIRRUP_STEEL,
    gb50010,
    stirrup_strength,
    stress_block,
)
from ._prestress import (
    DESIGN_STRENGTH,
    MODULUS,
    jgj369,
)

CALC_ID = "mechanical/R-7406"
EDGE_STRAIN = 0.003  # strain of the pressed edge (8.2.1)


def _formula(v, ctx):
    b, h = v["width"], v["height"]
    alpha, beta = stress_block(v["concrete"])
    fc, ft = CONCRETE[v["concrete"]][:2]
    _, fy, es = STEEL[v["steel"]]
    fa, ea, web = v["section_strength"], v["section_modulus"], v["web_thickness"]
    top_flange = v["top_flange_width"] * v["top_flange_thickness"]
    low_flange = v["bottom_flange_width"] * v["bottom_flange_thickness"]
    start = v["top_flange_edge"] + v["top_flange_thickness"] / 2.0
    end = h - v["bottom_flange_edge"] - v["bottom_flange_thickness"] / 2.0
    if (
        end <= start
        or max(v["top_flange_width"], v["bottom_flange_width"]) >= b
        or max(v["bar_edge"], v["tendon_edge"], v["top_bar_edge"]) >= h / 2.0
    ):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the steel does not fit in the section.",
            hint="All distances run from the centre of the part to the nearer edge.",
        )
    if v["zero_stress"] >= v["design_strength"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: zero_stress must be below the design strength of the tendon.",
            hint="Take off all losses.",
        )
    pulls = (
        (fa * low_flange, v["bottom_flange_edge"]),
        (fy * v["bar_area"], v["bar_edge"]),
        (v["design_strength"] * v["tendon_area"], v["tendon_edge"]),
    )
    pull = sum(force for force, _ in pulls)
    edge = sum(force * place for force, place in pulls) / pull
    depth = h - edge
    bars_top, flange_top = fy * v["top_bar_area"], fa * top_flange
    x = (pull - bars_top - flange_top + web * fa * (start + end)) / (alpha * fc * b + 2.5 * web * fa)
    if x < start * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressed zone of {x:.4g} mm does not cover the top flange, which ends at {start:.4g} mm.",
            hint="Equation 8.2.3-7 is not met. Use a smaller top flange, more tendons or a section that sits higher.",
        )
    limits = {
        "limit_bars": beta * (h - v["bar_edge"]) / (1.0 + fy / (es * EDGE_STRAIN)),
        "limit_tendons": beta
        * (h - v["tendon_edge"])
        / (1.0 + 0.002 / EDGE_STRAIN + (v["design_strength"] - v["zero_stress"]) / (v["tendon_modulus"] * EDGE_STRAIN)),
        "limit_section": beta * (h - v["bottom_flange_edge"]) / (1.0 + fa / (ea * EDGE_STRAIN)),
    }
    limit = min(limits.values())
    used = min(x, limit)
    if x > limit * (1.0 + 1e-9):
        ctx.warn(
            "too_much_steel",
            "The pressed zone is above its limit, so the beam would fail without warning. The strength is taken at the limit.",
        )
    if not start <= 1.25 * used <= end:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the neutral axis does not cross the web of the steel section.",
            hint="Equations 8.2.3-3 and 8.2.3-4 only hold with the axis in the web.",
        )
    share, first, last = used / depth, start / depth, end / depth
    web_moment = (0.5 * (first**2 + last**2) - (first + last) + 2.5 * share - (1.25 * share) ** 2) * web * depth**2 * fa
    whole = (
        alpha * fc * b * used * (depth - used / 2.0)
        + bars_top * (depth - v["top_bar_edge"])
        + flange_top * (depth - v["top_flange_edge"])
        + web_moment
    )
    printed = whole - pulls[0][0] * (pulls[0][1] - edge) - pulls[2][0] * (pulls[2][1] - edge)
    steel_share = 100.0 * (top_flange + low_flange + web * (end - start)) / (b * h)
    if not 2.0 * (1.0 - 1e-9) <= steel_share <= 15.0 * (1.0 + 1e-9):
        ctx.warn(
            "steel_share", f"The steel section has {steel_share:.3g} % of the area. It should lie between 2 % and 15 %."
        )
    result = {
        "effective_depth": depth,
        "pressed_depth": x,
        **limits,
        "web_force": (2.5 * share - (first + last)) * web * depth * fa / 1000.0,
        "web_moment": web_moment / 1e6,
        "moment_strength": printed / 1e6,
        "statics_strength": whole / 1e6,
        "steel_share": steel_share,
    }
    if (v["stirrup_area"] is None) != (v["stirrup_spacing"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the stirrups need stirrup_area and stirrup_spacing.",
            hint="Give both, or leave both out.",
        )
    if v["stirrup_area"] is not None:
        factor = 0.7 if v["shear_ratio"] is None else 1.75 / (min(max(v["shear_ratio"], 1.5), 3.0) + 1.0)
        shear = (
            factor * ft * b * depth
            + stirrup_strength(v["stirrup_steel"]) * v["stirrup_area"] / v["stirrup_spacing"] * depth
            + 0.58 * fa * web * (end - start)
        )
        result["shear_strength"] = shear / 1000.0
    if v["moment"] is not None:
        result["utilization"] = 100.0 * v["moment"] / result["moment_strength"]
        if result["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("too_weak", "The moment is above the bending strength.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestressed concrete beam with a steel section inside (JGJ 369)",
        version="1.0.0",
        summary="Bending and shear strength of a prestressed concrete beam that holds a rolled or welded I-section, to JGJ 369-2016, 8.2.",
        keywords=(
            "steel reinforced concrete",
            "steel-encased beam",
            "prestressed",
            "composite beam",
            "I-section",
            "JGJ 369",
            "SRC",
            "预应力型钢混凝土梁",
            "型钢混凝土",
            "劲性混凝土",
            "受弯承载力",
            "受剪承载力",
        ),
        inputs=(
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            CONCRETE_GRADE,
            positive("top_flange_width", "Width of the pressed flange of the steel section.", "mm", "b'_af"),
            positive("top_flange_thickness", "Thickness of this flange.", "mm", "t'_f"),
            positive("top_flange_edge", "Distance from the middle of this flange to the pressed edge.", "mm", "a'_a"),
            positive("bottom_flange_width", "Width of the pulled flange.", "mm", "b_af"),
            positive("bottom_flange_thickness", "Thickness of the pulled flange.", "mm", "t_f"),
            positive(
                "bottom_flange_edge", "Distance from the middle of the pulled flange to the pulled edge.", "mm", "a_a"
            ),
            positive("web_thickness", "Thickness of the web.", "mm", "t_w"),
            positive(
                "section_strength", "Design strength of the steel section (GB 50017), such as 305 MPa.", "MPa", "f_a"
            ),
            Param(
                "section_modulus",
                "Elastic modulus of the steel section.",
                unit="MPa",
                symbol="E_a",
                default=206000.0,
                default_reason="structural steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("tendon_area", "Area of the tendons.", "mm**2", "A_p"),
            positive("tendon_edge", "Distance from their centre to the pulled edge.", "mm", "a_p"),
            DESIGN_STRENGTH,
            positive(
                "zero_stress",
                "Stress of the tendons when the concrete around them has no stress (mechanical/R-7101).",
                "MPa",
                "σ_p0",
            ),
            MODULUS,
            not_negative("bar_area", "Area of the pulled bars.", "mm**2", "A_s"),
            positive("bar_edge", "Distance from their centre to the pulled edge.", "mm", "a_s"),
            not_negative("top_bar_area", "Area of the pressed bars.", "mm**2", "A'_s"),
            positive("top_bar_edge", "Distance from their centre to the pressed edge.", "mm", "a'_s"),
            BARS,
            positive("stirrup_area", "Area of all stirrup legs in one section.", "mm**2", "A_sv", False),
            positive("stirrup_spacing", "Spacing of the stirrups.", "mm", "s", False),
            STIRRUP_STEEL,
            positive(
                "shear_ratio",
                "Shear span over effective depth, for a single beam under mainly point loads. Left out: other beams.",
                "1",
                "λ",
                False,
            ),
            positive("moment", "Design moment, with the secondary moment.", "kN*m", "M", False),
        ),
        outputs=(
            Output(
                "effective_depth",
                "Distance from the pressed edge to the centre of all pulled steel except the web.",
                "mm",
                "h_0",
            ),
            Output("pressed_depth", "Depth of the pressed zone.", "mm", "x"),
            Output("limit_bars", "Limit of x at which the bars yield.", "mm", "x_s"),
            Output("limit_tendons", "Limit of x for the tendons.", "mm", "x_p"),
            Output("limit_section", "Limit of x for the pulled flange.", "mm", "x_a"),
            Output("web_force", "Force of the web, positive if it is pressed.", "kN", "N_aw"),
            Output("web_moment", "Moment of the web about the centre of the pulled steel.", "kN*m", "M_aw"),
            Output("moment_strength", "Bending strength by equation 8.2.3-1 as printed.", "kN*m", "M_u"),
            Output("statics_strength", "Bending strength with all forces in balance.", "kN*m", "M_u0"),
            Output("steel_share", "Area of the steel section over the area of the beam.", "percent", "ρ_a"),
            Output("shear_strength", "Shear strength.", "kN", "V_u"),
            Output("utilization", "Needed strength over the design strength.", "percent", "η"),
        ),
        formulas=(
            "h_0 = h − (f_a·A_af·a_a + f_y·A_s·a_s + f_py·A_p·a_p)/(f_a·A_af + f_y·A_s + f_py·A_p)",
            "α_1·f_c·b·x = f_y·A_s + f_py·A_p + f_a·A_af − f_y·A'_s − f_a·A'_af − N_aw",
            "N_aw = [2.5·ξ − (δ_1 + δ_2)]·t_w·h_0·f_a, ξ = x/h_0",
            "M_aw = [0.5·(δ_1² + δ_2²) − (δ_1 + δ_2) + 2.5·ξ − (1.25·ξ)²]·t_w·h_0²·f_a",
            "x_s = β_1·h_s/(1 + f_y/(E_s·ε_cu)), x_a = β_1·h_a/(1 + f_a/(E_a·ε_cu))",
            "x_p = β_1·h_p/(1 + 0.002/ε_cu + (f_py − σ_p0)/(E_p·ε_cu))",
            "M_u0 = α_1·f_c·b·x·(h_0 − x/2) + f_y·A'_s·(h_0 − a'_s) + f_a·A'_af·(h_0 − a'_a) + M_aw",
            "M_u = M_u0 − f_a·A_af·(a_a − a_0) − f_py·A_p·(a_p − a_0), a_0 = h − h_0",
            "V_u = α_cv·f_t·b·h_0 + f_yv·A_sv/s·h_0 + 0.58·f_a·t_w·h_w",
        ),
        assumptions=(
            "ε_cu = 0.003. The web yields over its whole height, with the change at 1.25·x.",
            "δ_1·h_0 and δ_2·h_0 are the ends of the web, measured from the pressed edge.",
            "α_cv is 0.7, or 1.75/(λ + 1) with λ from 1.5 to 3 for a single beam under point loads.",
        ),
        limitations=(
            SCOPE,
            "Equation 8.2.3-1 as printed leaves out the pulled bars in the moments about the centre of the pulled steel. So M_u is a little below M_u0, which has all forces in balance. The page checks against M_u.",
            "The steel section must have a solid web that fills most of the height of the beam.",
            "Cracks and deflection (8.3) and the details of 8.4 are not covered.",
            "A continuous beam also needs the secondary moment, and with stiff columns the secondary force (8.2.3).",
        ),
        sources=(
            jgj369("8.2.1 to 8.2.4", "Bending and shear with a steel section."),
            gb50010("4.1.4 and 4.2.3", "Design strengths."),
        ),
        related=(
            "mechanical/R-7101",
            "mechanical/R-7102",
            "mechanical/R-5601",
        ),
        formula=_formula,
    )
)
