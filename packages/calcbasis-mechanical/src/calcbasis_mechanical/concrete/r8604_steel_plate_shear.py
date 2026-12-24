"""mechanical/R-8604 — Beam strengthened with glued steel strips: shear (GB 50367)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    web_factor,
)
from ._strengthen import (
    OLD_CONCRETE,
    SCOPE_STRENGTHEN,
    SPARE,
    gb50367,
)

CALC_ID = "mechanical/R-8604"
# table 9.3.3: even load or λ ≥ 3, and λ ≤ 1.5
STRIPS = {"closed": (1.00, 0.68), "u_anchored": (0.92, 0.63), "u_plain": (0.85, 0.58)}


def _formula(v, ctx):
    if (v["load"] == "point") == (v["shear_ratio"] is None):
        raise CalcError(
            "missing_input" if v["load"] == "point" else "invalid_value",
            f"{CALC_ID}: shear_ratio goes with point loads only.",
            hint="Give shear_ratio for point loads and leave it out otherwise.",
        )
    b, h0 = v["width"], v["effective_depth"]
    high, low = STRIPS[v["wrap"]]
    factor = high
    if v["load"] == "point":
        factor = low + (high - low) * (min(max(v["shear_ratio"], 1.5), 3.0) - 1.5) / 1.5
    if v["strip_width"] > v["strip_spacing"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the strips overlap.", hint="strip_spacing goes from centre to centre."
        )
    area = 2.0 * v["strip_width"] * v["strip_thickness"]
    along = factor * v["strip_strength"] * area * v["strip_height"] / 1e3
    added = along / v["strip_spacing"]
    web = v["web_height"] or h0
    limit = web_factor(web / b) * v["old_concrete_strength"] * b * h0 / 1e3
    whole = v["old_strength"] + added
    strength = min(whole, limit)
    result = {
        "utilization": 100.0 * v["shear"] / strength,
        "strength": strength,
        "strip_part": added,
        "section_limit": limit,
        "strip_factor": factor,
        "strip_area": area,
    }
    lack = v["shear"] - v["old_strength"]
    if lack > 0.0:
        result["needed_spacing"] = along / lack
    if v["shear"] > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The shear force is above what the section can take. Strips do not help; make the section larger.",
        )
    elif v["shear"] > whole * (1.0 + 1e-9):
        ctx.warn("too_weak", "The strengthened beam is still too weak. Put the strips closer or take thicker ones.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam strengthened with glued steel strips: shear (GB 50367)",
        version="1.0.0",
        summary="Shear strength that steel strips glued as closed or U-shaped stirrups add to a concrete beam, the spacing the strips need, and the largest shear force of the section, to GB 50367.",
        keywords=(
            "strengthening",
            "bonded steel plate",
            "glued steel strips",
            "U-shaped strip",
            "shear strength",
            "beam",
            "粘贴钢板加固",
            "粘钢加固",
            "受剪",
            "箍板",
            "U形箍",
            "抗剪加固",
            "GB 50367",
        ),
        inputs=(
            positive("shear", "Design shear force after the work.", "kN", "V"),
            not_negative("old_strength", "Shear strength of the old beam (mechanical/R-2102).", "kN", "V_b0"),
            positive("width", "Width of the section, for a tee section that of the web.", "mm", "b"),
            positive("effective_depth", "Effective depth.", "mm", "h_0"),
            positive(
                "web_height",
                "Clear height of the web. Left out: the effective depth, right for a rectangle.",
                "mm",
                "h_w",
                False,
            ),
            OLD_CONCRETE,
            Param(
                "wrap",
                "closed: closed strips with anchors. u_anchored: a U held by glued anchors or an anchored steel strip. u_plain: a plain U, only for small forces.",
                kind="choice",
                choices=("closed", "u_anchored", "u_plain"),
            ),
            Param(
                "load",
                "distributed load, or point loads that cause most of the shear force.",
                kind="choice",
                choices=("distributed", "point"),
                default="distributed",
                default_reason="usual floor beam",
            ),
            positive("shear_ratio", "Shear span over effective depth, for point loads.", "1", "λ", False),
            positive("strip_width", "Width of one strip along the beam.", "mm", "b_sp"),
            positive("strip_thickness", "Thickness of the strip.", "mm", "t_sp"),
            positive("strip_spacing", "Spacing of the strips, from centre to centre.", "mm", "s_sp"),
            positive("strip_height", "Height of one leg that is glued to the side of the beam.", "mm", "h_sp"),
            Param(
                "strip_strength",
                "Design strength of the strip.",
                unit="MPa",
                symbol="f_sp",
                default=215.0,
                default_reason="Q235 up to 16 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Shear force against the strength.", "percent", "η"),
            Output("strength", "Shear strength after the work.", "kN", "V_u"),
            Output("strip_part", "Part of the strips.", "kN", "V_sp"),
            Output("section_limit", "Largest shear force of the section.", "kN", "V_max"),
            Output("needed_spacing", "Largest spacing at which these strips are enough.", "mm", "s_n"),
            Output("strip_factor", "Factor for the kind of strip and the load.", "1", "ψ_vb"),
            Output("strip_area", "Both legs of one strip.", "mm**2", "A_sp"),
        ),
        formulas=(
            "V_u = min(V_b0 + V_sp, V_max)",
            "V_sp = ψ_vb·f_sp·A_sp·h_sp/s_sp, A_sp = 2·b_sp·t_sp",
            "ψ_vb = 1.00, 0.92 or 0.85 for even load or λ ≥ 3; 0.68, 0.63 or 0.58 for λ ≤ 1.5; linear between",
            "V_max = k·f_c0·b·h_0, k = 0.25 for h_w/b ≤ 4, 0.20 from 6 on",
            "s_n = ψ_vb·f_sp·A_sp·h_sp/(V − V_b0)",
        ),
        assumptions=("The strips stand upright. The code does not allow sloping ones.",),
        limitations=(
            SCOPE_STRENGTHEN,
            SPARE,
            "The old concrete goes up to C50, so β_c = 1.",
            "The clear distance of the strips has limits of its own in 9.6 of the code.",
            "The strength of the old beam comes from its real concrete and stirrups.",
        ),
        sources=(gb50367("9.3.1 to 9.3.3", "Shear strength with glued steel strips."),),
        related=(
            "mechanical/R-8601",
            "mechanical/R-8607",
            "mechanical/R-8502",
            "mechanical/R-2102",
        ),
        formula=_formula,
    )
)
