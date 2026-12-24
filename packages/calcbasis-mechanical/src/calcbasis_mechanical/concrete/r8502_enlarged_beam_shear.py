"""mechanical/R-8502 — Beam strengthened with more concrete and stirrups: shear (GB 50367)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    web_factor,
)
from ._strengthen import (
    OLD_CONCRETE,
    OLD_TENSION,
    SCOPE_STRENGTHEN,
    SPARE,
    gb50367,
)

CALC_ID = "mechanical/R-8502"


def _formula(v, ctx):
    if (v["load"] == "point") == (v["shear_ratio"] is None):
        raise CalcError(
            "missing_input" if v["load"] == "point" else "invalid_value",
            f"{CALC_ID}: shear_ratio goes with point loads only.",
            hint="Give shear_ratio for point loads and leave it out otherwise.",
        )
    b, old, h0, wide = v["old_width"], v["old_effective_depth"], v["effective_depth"], v["width"]
    layer = v["method"] == "tension_layer"
    if h0 < old or wide < b or (layer and wide != b):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the new section does not fit the old one.",
            hint="effective_depth and width must not be smaller than before. A tension layer is as wide as the beam.",
        )
    share = 0.7 if v["load"] == "distributed" else 1.75 / (min(max(v["shear_ratio"], 1.5), 3.0) + 1.0)
    before = v["old_stirrup_strength"] * v["old_stirrups"] / v["old_stirrup_spacing"]
    result = {}
    if layer:
        fresh = b * (h0 - old)
        concrete = share * (v["old_tension_strength"] * b * old + 0.7 * v["new_tension_strength"] * fresh)
        steel = before * h0
    else:
        if v["new_stirrups"] is None or v["new_stirrup_spacing"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the jacket needs new_stirrups and new_stirrup_spacing.",
                hint="Give the area of all new legs in one section and their spacing.",
            )
        fresh = wide * h0 - b * old
        concrete = share * (v["old_tension_strength"] * b * old + 0.7 * v["new_tension_strength"] * fresh)
        added = 0.9 * v["new_stirrup_strength"] * v["new_stirrups"] / v["new_stirrup_spacing"] * h0
        steel = added + before * old
        result["new_stirrup_part"] = added / 1e3
    strength = (concrete + steel) / 1e3
    web = v["web_height"] or h0
    limit = web_factor(web / wide) * min(v["old_concrete_strength"], v["new_concrete_strength"]) * wide * h0 / 1e3
    first = (share * v["old_tension_strength"] * b * old + before * old) / 1e3
    least = min(strength, limit)
    if v["shear"] > least * (1.0 + 1e-9):
        ctx.warn("too_weak", "The strengthened beam is still too weak in shear.")
    if strength > limit:
        ctx.warn("section_too_small", "The section limits the strength. More stirrups do not help.")
    return {
        "utilization": 100.0 * v["shear"] / least,
        "strength": least,
        "stirrup_strength": strength,
        "section_limit": limit,
        "old_strength": first,
        "gain": 100.0 * (least / first - 1.0),
        "new_concrete_area": fresh,
        "concrete_factor": share,
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam strengthened with more concrete and stirrups: shear (GB 50367)",
        version="1.0.0",
        summary="Shear strength of a concrete beam that was made larger, with a new layer on the tension side or with a jacket on three sides, and the largest shear force of the new section, to GB 50367.",
        keywords=(
            "strengthening",
            "section enlargement",
            "concrete jacket",
            "shear strength",
            "U-shaped stirrups",
            "beam",
            "增大截面加固",
            "受剪",
            "三面围套",
            "U形箍",
            "斜截面承载力",
            "GB 50367",
        ),
        inputs=(
            Param(
                "method",
                "tension_layer: a new layer below, with U-stirrups welded to each old stirrup. three_sides: a jacket on three sides with anchored stirrups.",
                kind="choice",
                choices=("tension_layer", "three_sides"),
            ),
            positive("shear", "Design shear force after the work.", "kN", "V"),
            positive("old_width", "Width of the old beam, for a tee section that of the web.", "mm", "b"),
            positive("old_effective_depth", "Effective depth of the old beam.", "mm", "h_01"),
            positive("width", "Width after the work. The same as before for a tension layer.", "mm", "b_1"),
            positive("effective_depth", "Effective depth after the work.", "mm", "h_0"),
            positive(
                "web_height",
                "Clear height of the web. Left out: the effective depth, right for a rectangle.",
                "mm",
                "h_w",
                False,
            ),
            OLD_CONCRETE,
            OLD_TENSION,
            positive("new_concrete_strength", "Design compressive strength of the new concrete.", "MPa", "f_c"),
            positive("new_tension_strength", "Design tensile strength of the new concrete.", "MPa", "f_t"),
            positive("old_stirrups", "Area of all old stirrup legs in one section.", "mm**2", "A_sv0"),
            positive("old_stirrup_spacing", "Spacing of the old stirrups.", "mm", "s_0"),
            Param(
                "old_stirrup_strength",
                "Design strength of the old stirrups.",
                unit="MPa",
                symbol="f_yv0",
                default=210.0,
                default_reason="old plain bars",
                hard_min=100.0,
                hard_max=360.0,
            ),
            positive(
                "new_stirrups", "Area of all new stirrup legs in one section, for a jacket.", "mm**2", "A_sv", False
            ),
            positive("new_stirrup_spacing", "Spacing of the new stirrups.", "mm", "s", False),
            Param(
                "new_stirrup_strength",
                "Design strength of the new stirrups.",
                unit="MPa",
                symbol="f_yv",
                default=360.0,
                default_reason="HRB400",
                hard_min=100.0,
                hard_max=360.0,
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
        ),
        outputs=(
            Output("utilization", "Shear force against the strength.", "percent", "η"),
            Output("strength", "Shear strength after the work.", "kN", "V_u"),
            Output("stirrup_strength", "Strength of concrete and stirrups.", "kN", "V_cs"),
            Output("section_limit", "Largest shear force of the section.", "kN", "V_max"),
            Output("old_strength", "Shear strength before the work.", "kN", "V_u0"),
            Output("gain", "Gain in strength.", "percent", "g"),
            Output("new_concrete_area", "New concrete that counts.", "mm**2", "A_c"),
            Output("new_stirrup_part", "Part of the new stirrups.", "kN", "V_s"),
            Output("concrete_factor", "Factor of the concrete in shear.", "1", "α_cv"),
        ),
        formulas=(
            "Tension layer: V_cs = α_cv·(f_t0·b·h_01 + 0.7·f_t·A_c) + f_yv0·A_sv0/s_0·h_0, A_c = b·(h_0 − h_01)",
            "Jacket: V_cs = α_cv·(f_t0·b·h_01 + 0.7·f_t·A_c) + V_s + f_yv0·A_sv0/s_0·h_01, A_c = b_1·h_0 − b·h_01",
            "V_s = 0.9·f_yv·A_sv/s·h_0",
            "α_cv = 0.7, with point loads 1.75/(λ + 1), 1.5 ≤ λ ≤ 3",
            "V_max = k·min(f_c0, f_c)·b_1·h_0, k = 0.25 for h_w/b_1 ≤ 4, 0.20 from 6 on",
            "V_u = min(V_cs, V_max), g = V_u/V_u0 − 1",
        ),
        assumptions=(
            "The new concrete works together with the old one. The faces are roughened and the stirrups are welded or anchored as the clause says.",
            "For a jacket the new concrete counts down to the effective depth.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            SPARE,
            "The clause does not say which concrete the section limit uses. The weaker one is taken here, which is safe.",
            "The old concrete goes up to C50, so β_c = 1.",
            "The bending strength after the work is a separate check (R-8501).",
        ),
        sources=(gb50367("5.3.1, 5.3.2", "Shear strength of an enlarged beam and largest shear force."),),
        related=(
            "mechanical/R-8501",
            "mechanical/R-8604",
            "mechanical/R-8607",
            "mechanical/R-2102",
        ),
        formula=_formula,
    )
)
