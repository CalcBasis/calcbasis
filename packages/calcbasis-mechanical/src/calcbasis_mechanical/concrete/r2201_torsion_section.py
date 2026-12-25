"""mechanical/R-2201 — Torsion modulus of a section and its limits for torsion and shear (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    BOTTOM_FLANGE,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    TOP_FLANGE,
    beam_torsion,
    crushing,
    flanges,
    gb50010,
    section_factor,
    web_factor,
)

CALC_ID = "mechanical/R-2201"


def _formula(v, ctx):
    if v["effective_depth"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    grade, b, h, h0, wall = v["concrete"], v["width"], v["height"], v["effective_depth"], v["wall"]
    sizes = flanges(v, CALC_ID)
    fc, ft, _ = CONCRETE[grade]
    result = {}
    if wall is None:
        if v["slab_wall"] is not None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: slab_wall needs wall as well.", hint="Give both only for a box section."
            )
        if sizes[1] >= h0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the flange reaches below the tension bars.",
                hint="Check flange_height and effective_depth.",
            )
        parts = beam_torsion(b, h, sizes)
        modulus = sum(part[1] for part in parts)
        for name, value, _, _ in parts:
            result[f"{name}_modulus"] = value
        web, _ = section_factor(h0, sizes[1], sizes[3], h, b)
        thick = b
        area = b * h + (sizes[0] - b) * sizes[1] + (sizes[2] - b) * sizes[3]
    else:
        if sizes[1] > 0.0 or sizes[3] > 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a box section has no flanges here.",
                hint="Leave the flanges out, or leave wall out.",
            )
        slab = v["slab_wall"] if v["slab_wall"] is not None else wall
        if slab < wall:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the rules hold for side walls that are not thicker than the walls at top and bottom.",
                hint="Figure 6.4.1 shows a box with t_w ≤ t'_w.",
            )
        if 2.0 * wall >= b or 2.0 * slab >= h:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the walls fill the whole section.",
                hint="Leave wall out for a solid section.",
            )
        if wall < b / 7.0 * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the side walls must be at least a seventh of the width, {b / 7.0:.4g} mm.",
                hint="Make the walls thicker (6.4.1).",
            )
        if b > h:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the formula takes the width of the box as its short side.",
                hint="The box must be at least as high as it is wide.",
            )
        web, thick = h - 2.0 * slab, 2.0 * wall
        hole = b - 2.0 * wall
        modulus = b**2 / 6.0 * (3.0 * h - b) - hole**2 / 6.0 * (3.0 * web - hole)
        area = b * h - hole * web
        result["wall_factor"] = min(2.5 * wall / b, 1.0)
    slender = web / (wall if wall is not None else b)
    if slender > 6.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the web is more than six times as high as it is thick.",
            hint="6.4.1 leaves such thin webs to special rules.",
        )
    shear, torsion = v["shear"] * 1000.0, v["torsion"] * 1e6
    direct = shear / (thick * h0)
    pressed = min(v["axial_force"] * 1000.0, 0.3 * fc * area)
    limit = web_factor(slender) * crushing(grade) * fc
    free = 0.7 * ft + 0.07 * pressed / (thick * h0)
    result.update(
        {
            "torsion_modulus": modulus,
            "limit_use": 100.0 * (direct + torsion / (0.8 * modulus)) / limit,
            "minimum_use": 100.0 * (direct + torsion / modulus) / free,
            "stress": direct + torsion / modulus,
            "limit_stress": limit,
            "free_stress": free,
            "slenderness": slender,
            "negligible_torsion": 0.175 * ft * modulus * result.get("wall_factor", 1.0) / 1e6,
        }
    )
    if result["limit_use"] > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The concrete crushes before the steel yields. Make the section larger or use stronger concrete.",
        )
    if result["minimum_use"] > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "design_steel", "The smallest stirrups and bars are not enough. Design the steel for shear and torsion."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Torsion modulus of a section and its limits for torsion and shear (GB/T 50010)",
        version="1.0.0",
        summary="Plastic torsion modulus of a rectangle, T-, I- or box section, the check that the section is large enough for shear with torsion, and whether the smallest stirrups are enough, to GB/T 50010, 6.4.1 to 6.4.3.",
        keywords=(
            "torsion",
            "plastic torsion modulus",
            "box section",
            "section limit",
            "shear and torsion",
            "edge beam",
            "受扭塑性抵抗矩",
            "Wt",
            "箱形截面",
            "弯剪扭",
            "截面限制条件",
            "构造配筋条件",
            "扭矩",
            "GB 50010",
        ),
        inputs=(
            positive("width", "Width of the beam, or of its web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            CONCRETE_GRADE,
            not_negative("torsion", "Design torsion moment.", "kN*m", "T"),
            zero("shear", "Design shear force at the same section.", "kN", "V", "torsion alone"),
            *TOP_FLANGE,
            *BOTTOM_FLANGE,
            positive("wall", "Thickness of each side wall, for a box section.", "mm", "t_w", False),
            positive(
                "slab_wall",
                "Thickness of the walls at top and bottom of a box. Left out: as the side walls.",
                "mm",
                "t'_w",
                False,
            ),
            zero("axial_force", "Design compression force along the member.", "kN", "N", "a beam without axial force"),
        ),
        outputs=(
            Output("torsion_modulus", "Plastic torsion modulus of the section.", "mm**3", "W_t"),
            Output("limit_use", "Use of the section limit.", "percent", "η_1"),
            Output("minimum_use", "Up to 100 % the smallest steel is enough.", "percent", "η_2"),
            Output("stress", "Stress from shear and torsion.", "MPa", "τ"),
            Output("limit_stress", "Limit for the section.", "MPa", "τ_1"),
            Output("free_stress", "Stress up to which the smallest steel is enough.", "MPa", "τ_2"),
            Output("web_modulus", "Part of the web.", "mm**3", "W_tw"),
            Output("flange_modulus", "Part of the compressed flange.", "mm**3", "W'_tf"),
            Output("tension_flange_modulus", "Part of the tension flange.", "mm**3", "W_tf"),
            Output("wall_factor", "Factor for the walls of a box.", "1", "α_h"),
            Output("slenderness", "Height of the web over its thickness.", "1", "r_w"),
            Output(
                "negligible_torsion", "Torsion that may be neglected beside bending and shear (6.4.12).", "kN*m", "T_0"
            ),
        ),
        formulas=(
            "rectangle: W_t = b²/6·(3·h − b), b the short side",
            "T and I: W_t = W_tw + W'_tf + W_tf, W'_tf = h'_f²/2·(b'_f − b), W_tf = h_f²/2·(b_f − b)",
            "box: W_t = b²/6·(3·h − b) − (b − 2·t_w)²/6·(3·h_w − (b − 2·t_w))",
            "η_1 = (V/(b_w·h_0) + T/(0.8·W_t))/τ_1, τ_1 = k_s·β_c·f_c",
            "k_s = 0.25 for r_w ≤ 4, 0.20 for r_w = 6, linear between",
            "τ = V/(b_w·h_0) + T/W_t, η_2 = τ/τ_2, τ_2 = 0.7·f_t + 0.07·N/(b_w·h_0), N ≤ 0.3·f_c·A",
            "b_w = b, box: 2·t_w; r_w = h_w/b, box: h_w/t_w",
            "T_0 = 0.175·α_h·f_t·W_t, α_h = 2.5·t_w/b ≤ 1",
        ),
        assumptions=(
            "The flanges count for torsion up to 6 times their thickness beyond the web, on both sides together (6.4.3).",
        ),
        limitations=(
            SCOPE,
            "The height of the web must not be above 6 times its thickness.",
            "No prestress.",
            "Even when the smallest steel is enough, 9.2.5 and 9.2.10 set its amount (R-2205).",
        ),
        sources=(gb50010("6.4.1 to 6.4.3, 6.4.6 and 6.4.12", "Section limits, plastic modulus and small torsion."),),
        related=(
            "mechanical/R-2202",
            "mechanical/R-2204",
            "mechanical/R-2205",
            "mechanical/R-2101",
        ),
        formula=_formula,
    )
)
