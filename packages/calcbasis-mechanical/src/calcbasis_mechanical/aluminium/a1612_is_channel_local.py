"""mechanical/A-1612 — local buckling of whole channels and I-sections (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, outside, positive
from ._is8147 import IS_NOTE, PROOF_C, STRESS, ULT, buckling, compare, is8147

CALC_ID = "mechanical/A-1612"


def _formula(v, ctx):
    flange = v["flange_width"] / v["web_depth"]
    gauge = v["web_thickness"] / v["flange_thickness"]
    if flange > 1.0 + EPS:
        raise outside(
            CALC_ID, "the figures of the code end at a flange as wide as the web is deep.", "Use A-1611 for each part."
        )
    low, high = (0.8, 1.4) if v["edges"] == "lipped" else (0.6, 1.8)
    if not low * (1.0 - EPS) <= gauge <= high * (1.0 + EPS):
        raise outside(
            CALC_ID, f"the figures cover web over flange thickness from {low} to {high}.", "Use A-1611 for each part."
        )
    slenderness = v["coefficient"] * v["web_depth"] / v["web_thickness"]
    stress, limit = buckling(slenderness, v["proof_compression"], v["ultimate_strength"])
    out = {
        "slenderness": slenderness,
        "width_ratio": flange,
        "thickness_ratio": gauge,
        "allowable_stress": stress,
        "buckling_limit": limit,
    }
    if v["edges"] == "plain":
        parts = max(1.6 * v["web_depth"] / v["web_thickness"], 5.1 * v["flange_width"] / v["flange_thickness"])
        out["simple_slenderness"] = parts
        out["simple_stress"] = buckling(parts, v["proof_compression"], v["ultimate_strength"])[0]
    compare(ctx, out, v["stress"], stress)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Local buckling of whole aluminium channels and I-sections (IS 8147)",
        version="1.0.1",
        summary=(
            "Permissible compressive stress of thin aluminium channels and I-sections when web and flanges "
            "buckle together, by appendix M of IS 8147, compared with the check part by part."
        ),
        keywords=(
            "IS 8147 appendix M channel I-section",
            "aluminium channel local buckling web flange interaction",
            "thin-walled aluminium section compression m a/t",
            "铝合金 印标 槽形 工字形 局部屈曲 附录M",
            "铝合金 腹板翼缘 相关屈曲 IS 8147",
        ),
        inputs=(
            positive(
                "coefficient",
                (
                    "Coefficient m for the whole section, read from figures 31 to 34 of the code at the two ratios "
                    "b/a and t_1/t_2."
                ),
                "1",
                "m",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=6.0,
            ),
            positive("web_depth", "Depth of the web between the flanges.", "mm", "a"),
            positive("web_thickness", "Thickness of the web.", "mm", "t_1"),
            positive("flange_width", "Width of the flange or half-flange from the face of the web.", "mm", "b"),
            positive("flange_thickness", "Thickness of the flange and lip.", "mm", "t_2"),
            choice("edges", "plain (figures 31 and 32) or lipped (figures 33 and 34).", "plain", "lipped"),
            PROOF_C,
            ULT,
            STRESS,
        ),
        outputs=(
            Output("allowable_stress", "Permissible stress.", "MPa", "p"),
            Output("utilization", "Stress over permissible stress; at most 1.", "1", "U"),
            Output("slenderness", "Local slenderness of the section.", "1", "λ"),
            Output("width_ratio", "Ratio to enter the figure.", "1", "b/a"),
            Output("thickness_ratio", "Ratio to select the curve.", "1", "t_1/t_2"),
            Output("buckling_limit", "Slenderness where the hyperbola starts.", "1", "λ_s"),
            Output("simple_slenderness", "Largest slenderness of the parts taken alone, without lips.", "1", "λ_1"),
            Output("simple_stress", "Permissible stress of the parts taken alone.", "MPa", "p_1"),
        ),
        formulas=(
            "λ = m·a/t_1",
            "λ_1 = max(1.6·a/t_1, 5.1·b/t_2)",
            "λ ≤ 8: p = 0.44·f_2c + 0.09·f_u",
            "8 < λ < λ_s: straight line to p_s = 0.44·f_2c − 0.02·f_u − 15 at λ_s",
            "λ ≥ λ_s: p = 3.4·10⁵/λ²",
            "U = f/p",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "The whole section has the same axial stress.",
        ),
        limitations=(
            IS_NOTE,
            "The figures cover a web over flange thickness of 0.6 to 1.8 for plain and 0.8 to 1.4 for lipped sections.",
            (
                "The code gives m only as curves, so you must read it yourself. For lipped sections the figure "
                "also needs the radius of gyration of the lip."
            ),
            ("The strengths are guaranteed or minimum values of the alloy and temper; enter them yourself."),
        ),
        sources=(is8147("Appendix M and appendix F", "Local buckling of channels and I-sections."),),
        related=(
            "mechanical/A-1611",
            "mechanical/A-1405",
            "mechanical/A-1605",
        ),
        formula=_formula,
    )
)
