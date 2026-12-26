"""mechanical/J-6301 — tapered glulam beam: bending, shear and bearing at the slope (GB/T 50708)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GLU_SCOPE, gb50708, glu_beam, missing, wrong

CALC_ID = "mechanical/J-6301"


def _formula(v, ctx):
    low, high, span, width = v["end_depth"], v["largest_depth"], v["span"], v["width"]
    if low >= high:
        raise wrong(CALC_ID, "end_depth must be below largest_depth.", "A beam of even depth is mechanical/J-6101.")
    if (v["line_load"] is None) == (v["point_load"] is None):
        raise wrong(CALC_ID, "give either line_load or point_load.", "The standard has a rule for each alone.")
    double = v["shape"] == "double"
    rise = (high - low) / (span / 2.0 if double else span)  # mm per m
    tangent = rise / 1000.0
    if v["line_load"] is not None:
        place = span * low / (2.0 * low + span * rise)
        moment = v["line_load"] * place * (span - place) / 2.0
        shear = v["line_load"] * span / 2.0
    else:
        at = v["load_position"]
        if at is None:
            raise missing(CALC_ID, "point_load needs load_position.", "Give its distance from the lower end.")
        if at >= span or (double and at > span / 2.0 * (1.0 + 1e-9)):
            raise wrong(
                CALC_ID,
                "the load is beyond the span or past midspan of a double slope.",
                "For a double slope measure from the nearer end.",
            )
        shear = v["point_load"] * (span - at) / span
        place = min(at, low / rise)
        moment = shear * place
    depth = low + rise * place
    stress = 6e6 * moment / (width * depth**2)
    bending, sliding, across = v["bending_strength"], v["shear_strength"], v["bearing_strength_90"]
    cross = (bending * tangent**2 / across) ** 2
    factor = 1.0 / math.sqrt(1.0 + (bending * tangent / sliding) ** 2 + cross)
    tip = 1.0
    if v["lateral_length"] is not None:
        if v["modulus"] is None:
            raise missing(CALC_ID, "lateral_length needs modulus.", "Give the modulus of elasticity.")
        tip = glu_beam(CALC_ID, 1000.0 * v["lateral_length"], high, width, v["modulus"], bending)[2]
    uses = {
        "bending_use": stress / (min(tip * factor, v["volume_factor"]) * bending),
        "slope_shear_use": stress * tangent / sliding,
        "slope_bearing_use": stress * tangent**2 / across,
        "support_shear_use": 1500.0 * shear / (width * low) / sliding,
    }
    use = max(uses.values())
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The beam is not strong enough.")
    return {
        "utilization": use,
        "critical_position": place,
        "critical_depth": depth,
        "bending_stress": stress,
        "interaction_factor": factor,
        "printed_factor": 1.0 / math.sqrt(1.0 + (bending * tangent**2 / sliding) ** 2 + cross),
        "beam_factor": tip,
        "slope": math.degrees(math.atan(tangent)),
    } | uses


register(
    Calculation(
        id=CALC_ID,
        name="Tapered glulam beam: bending, shear and bearing at the slope (GB/T 50708)",
        version="1.0.0",
        summary="Finds the worst section of a glulam beam with one or two slopes on top, under an even load or one point load, and checks bending, shear and pressure along the slope.",
        keywords=(
            "tapered beam",
            "single taper",
            "double taper",
            "interaction factor",
            "变截面梁",
            "单坡梁",
            "双坡梁",
            "相互作用调整系数",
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
                "Even design load.",
                unit="kN/m",
                symbol="q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "point_load",
                "Single design load, in place of the even one.",
                unit="kN",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_position",
                "Distance of the point load from the lower end, for a double slope from the nearer end.",
                unit="m",
                symbol="c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Design bending strength without the factor for size.",
                unit="MPa",
                symbol="f_m'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume_factor",
                "Factor for the size of the beam, from mechanical/J-5007.",
                symbol="k_v",
                required=False,
                default=1.0,
                default_reason="depth up to 300 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "shear_strength",
                "Design shear strength.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_strength_90",
                "Design bearing strength across the grain.",
                unit="MPa",
                symbol="f_c,90",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lateral_length",
                "Effective length for tipping sideways from Table 5.1.4, for example 1.63·l_u + 3·h for an even load on a simple beam held at distances l_u of at least 7·h. Leave it out for a beam that is held all along.",
                unit="m",
                symbol="l_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Design modulus of elasticity. Needed with lateral_length.",
                unit="MPa",
                symbol="E",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("critical_position", "Distance of the worst section from the lower end.", "m", "z"),
            Output("critical_depth", "Depth there.", "mm", "h_z"),
            Output("bending_stress", "Bending stress there.", "MPa", "σ_m"),
            Output("interaction_factor", "Factor for bending, shear and pressure together at the slope.", "1", "k_i"),
            Output("printed_factor", "The same factor with tan²θ in the shear term, as printed.", "1", "k_i,p"),
            Output("beam_factor", "Factor for tipping.", "1", "φ_l"),
            Output("bending_use", "Utilization in bending.", "1", "U_m"),
            Output("slope_shear_use", "Utilization in shear along the slope.", "1", "U_v"),
            Output("slope_bearing_use", "Utilization across the grain at the slope.", "1", "U_90"),
            Output("support_shear_use", "Utilization in shear at the lower end.", "1", "U_A"),
            Output("slope", "Angle of the slope.", "deg", "θ"),
        ),
        formulas=(
            "z = l·h_a/(2·h_a + l·tan θ), h_z = 2·h_a·(h_a + l·tan θ)/(2·h_a + l·tan θ) (even load)",
            "σ_m = 3·q·l²/(4·b·h_a·(h_a + l·tan θ)) (even load)",
            "point load: z = c, or h_a/tan θ where the depth at the load is above 2·h_a; σ_m = 6·M/(b·h_z²)",
            "σ_m ≤ min(φ_l·k_i, k_v)·f_m'",
            "k_i = 1/√(1 + (f_m'·tan θ/f_v)² + (f_m'·tan²θ/f_c,90)²)",
            "σ_m·tan θ ≤ f_v, σ_m·tan²θ ≤ f_c,90, 3·V/(2·b·h_a) ≤ f_v",
        ),
        assumptions=(
            "Simple beam. The slope is on the compressed side and was cut in the works.",
            "The standard prints tan²θ in the shear term of k_i. The shear stress at the slope is σ_m·tan θ, as equation 5.2.2-5 of the same standard says, and the American rule has tan θ there. That gives the lower strength and is used here.",
            "For tipping the largest depth counts, on the safe side.",
        ),
        limitations=(
            GLU_SCOPE,
            "The slope must not be on the stretched side.",
            "The factor for size counts on its own, not together with k_i. At the ridge of a double slope tension across the grain appears; the standard has no rule for it, Eurocode 5 does: mechanical/J-6409.",
        ),
        sources=(gb50708("5.1.5, 5.2.1 to 5.2.4", "Equations 5.2.2-1 to 5.2.4-2."),),
        related=(
            "mechanical/J-6302",
            "mechanical/J-6408",
            "mechanical/J-6706",
            "mechanical/J-5007",
        ),
        formula=_formula,
    )
)
