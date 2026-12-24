"""mechanical/A-5304 — upright and lengthwise web stiffeners (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, positive
from ._is8147 import IS_NOTE, is8147

CALC_ID = "mechanical/A-5304"


def _formula(v, ctx):
    d, t, b = v["clear_depth"], v["web_thickness"], v["spacing"]
    out = {
        "upright_inertia": 1.3 * d**3 * t**3 / b**2,
        "lengthwise_inertia": 4.0 * d * t**3,
        "largest_spacing": 1.5 * d,
    }
    if b > 1.5 * d * (1.0 + EPS):
        ctx.warn("spacing", "Stiffeners farther apart than 1.5 times the web depth are neither economical nor needed.")
    required = out["upright_inertia"] if v["direction"] == "upright" else out["lengthwise_inertia"]
    out["required_inertia"] = required
    if v["inertia"] is not None:
        out["utilization"] = required / v["inertia"]
        if out["utilization"] > 1.0 + EPS:
            ctx.warn("limit_exceeded", "The stiffener is not stiff enough.")
    if v["leg_width"] is not None:
        leg = v["leg_width"]
        out["least_thickness"] = leg / 12.0
        out["shear_flow"] = 123.0 * t**2 / leg
        if v["stiffener_thickness"] is not None and leg / v["stiffener_thickness"] > 12.0 * (1.0 + EPS):
            ctx.warn("slender_leg", "The outstanding leg is wider than 12 times its thickness. It needs a lip or bulb.")
    if v["stiffener_thickness"] is not None:
        out["largest_offset"] = 13.5 * v["stiffener_thickness"] ** 2 / t
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Web stiffeners of built-up aluminium girders (IS 8147)",
        version="1.0.0",
        summary=(
            "Stiffness, leg thickness, fastener position and connection force of upright and lengthwise "
            "stiffeners on aluminium girder webs, by IS 8147."
        ),
        keywords=(
            "IS 8147 transverse stiffener second moment of area",
            "aluminium longitudinal web stiffener 4 d t3",
            "aluminium stiffener connection shear per length",
            "铝合金 印标 横向加劲肋 纵向加劲肋",
            "铝合金 IS 8147 加劲肋 惯性矩",
        ),
        inputs=(
            choice("direction", "upright (across the beam) or lengthwise.", "upright", "lengthwise"),
            positive("clear_depth", "Clear depth of the web between fillets or toes of the flange angles.", "mm", "d"),
            positive("web_thickness", "Thickness of the web.", "mm", "t"),
            positive(
                "spacing",
                (
                    "Spacing of the upright stiffeners: between lines of attachment for single ones, clear distance "
                    "for pairs at least as thick as the web."
                ),
                "mm",
                "b",
            ),
            positive(
                "inertia",
                (
                    "Actual second moment of area: about the web face for a single stiffener, about the middle of "
                    "the web for a pair."
                ),
                "mm**4",
                "I",
                required=False,
            ),
            positive("leg_width", "Free width of the outstanding leg.", "mm", "s", required=False),
            positive(
                "stiffener_thickness",
                "Thickness of the stiffener, attached and outstanding leg.",
                "mm",
                "t_s",
                required=False,
            ),
        ),
        outputs=(
            Output("required_inertia", "Required second moment of area for the chosen direction.", "mm**4", "I_req"),
            Output("utilization", "Required over actual value; at most 1.", "1", "U"),
            Output("upright_inertia", "Value for upright stiffeners.", "mm**4", "I_u"),
            Output("lengthwise_inertia", "Value for lengthwise stiffeners.", "mm**4", "I_l"),
            Output("largest_spacing", "Largest sensible spacing of upright stiffeners.", "mm", "b_max"),
            Output("least_thickness", "Least thickness of an outstanding leg without lip or bulb.", "mm", "t_s,min"),
            Output(
                "largest_offset",
                "Largest distance from the line of attachment to the far face of the outstanding leg.",
                "mm",
                "e_max",
            ),
            Output("shear_flow", "Shear force per length between stiffener and web, without outer loads.", "N/mm", "q"),
        ),
        formulas=(
            "I_u = 1.3·d³·t³/b²",
            "I_l = 4·d·t³",
            "U = I_req/I",
            "b_max = 1.5·d, t_s,min = s/12",
            "e_max = 13.5·t_s²/t",
            "q = 123·t²/s, in N/mm with t and s in mm",
        ),
        assumptions=("Stiffeners reach from flange to flange, but need no joint to the flanges.",),
        limitations=(
            IS_NOTE,
            "Outer loads on the stiffener add to the shear force between stiffener and web.",
            (
                "If the web is thicker or the spacing smaller than needed, the stiffness for the needed values "
                "is enough."
            ),
            "Stiffeners at point loads and supports: see A-3504.",
        ),
        sources=(is8147("8.3.6.4 to 8.3.6.7", "Web stiffeners."),),
        related=(
            "mechanical/A-5208",
            "mechanical/A-3504",
            "mechanical/A-5302",
            "mechanical/A-5303",
        ),
        formula=_formula,
    )
)
