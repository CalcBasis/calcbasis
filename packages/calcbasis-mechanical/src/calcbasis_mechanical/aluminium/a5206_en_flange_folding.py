"""mechanical/A-5206 — flange pushing into the web of aluminium girders (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, YOUNG, choice, en1999, passes, positive

CALC_ID = "mechanical/A-5206"


def _formula(v, ctx):
    ratio = v["web_depth"] / v["web_thickness"]
    grade = {"plastic_rotation": 0.3, "plastic": 0.4, "elastic": 0.55}[v["flange_class"]]
    strength = v["flange_strength"]
    limit = grade * YOUNG / strength * sqrt(v["web_depth"] * v["web_thickness"] / v["flange_area"])
    if v["radius"] is not None:
        limit /= sqrt(1.0 + v["web_depth"] * YOUNG / (3.0 * v["radius"] * strength))
    if v["stiffener_spacing"] is not None:
        limit *= 1.0 + (v["web_depth"] / v["stiffener_spacing"]) ** 2
    use = ratio / limit
    passes(ctx, use, "The web")
    return {"utilization": use, "web_ratio": ratio, "web_limit": limit, "grade_factor": grade}


register(
    Calculation(
        id=CALC_ID,
        name="Compression flange pushing into the web of aluminium girders (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Largest depth to thickness of the web so that the compression flange of an aluminium girder "
            "does not buckle into the web, by Eurocode 9. Also for girders curved in elevation."
        ),
        keywords=(
            "flange induced buckling aluminium web",
            "vertical buckling of compression flange into web aluminum",
            "EN 1999 6.7.7 web slenderness limit",
            "铝合金 翼缘 压入腹板 高厚比限值",
            "欧标 铝梁 翼缘引起的腹板屈曲",
        ),
        inputs=(
            positive("web_depth", "Straight depth of the web.", "mm", "b_w"),
            positive("web_thickness", "Web thickness.", "mm", "t_w"),
            positive("flange_area", "Area of the compression flange.", "mm**2", "A_fc"),
            positive("flange_strength", "0.2 % proof strength of the compression flange.", "MPa", "f_of"),
            choice(
                "flange_class",
                (
                    "plastic_rotation for class 1 flanges that must rotate, plastic if the plastic moment is used "
                    "(class 2), elastic for classes 3 and 4."
                ),
                "plastic_rotation",
                "plastic",
                "elastic",
            ),
            positive(
                "radius",
                "Radius of a girder curved in elevation with the compression flange inside.",
                "mm",
                "r",
                required=False,
            ),
            positive("stiffener_spacing", "Distance between stiffeners across the web.", "mm", "a", required=False),
        ),
        outputs=(
            Output("utilization", "Depth to thickness over its limit; at most 1.", "1", "U"),
            Output("web_ratio", "Depth to thickness of the web.", "1", "b_w/t_w"),
            Output("web_limit", "Largest depth to thickness.", "1", "λ_max"),
            Output("grade_factor", "Factor for the kind of moment resistance.", "1", "k", intermediate=True),
        ),
        formulas=(
            "λ_max = k·E/f_of·√(b_w·t_w/A_fc)",
            "k = 0.3 (plastic rotation), 0.4 (plastic moment), 0.55 (elastic moment)",
            "curved: λ_max/√(1 + b_w·E/(3·r·f_of))",
            "stiffeners across the web: λ_max·(1 + (b_w/a)²)",
            "U = (b_w/t_w)/λ_max",
        ),
        assumptions=("E = 70000 MPa.",),
        limitations=(
            EN_NOTE,
            "Curved girders: the compression flange lies on the inside of the curve.",
            "Point loads need A-3501 or A-5204 as well.",
        ),
        sources=(en1999("6.7.7", "Flange induced buckling."),),
        related=(
            "mechanical/A-5201",
            "mechanical/A-3501",
            "mechanical/A-5203",
        ),
        formula=_formula,
    )
)
