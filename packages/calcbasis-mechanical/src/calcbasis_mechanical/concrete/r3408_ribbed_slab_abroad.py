"""mechanical/R-3408 — Ribbed slab: sizes and shear (EN 1992-1-1, IS 456)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    SCOPE_EN,
    check_range,
    en1992,
    en_shear,
    is456,
    is_shear,
)

CALC_ID = "mechanical/R-3408"


def _formula(v, ctx):
    euro = v["code"] == "en1992"
    f, b, gap, height, flange = (
        v["concrete_strength"],
        v["rib_width"],
        v["rib_spacing"],
        v["height"],
        v["flange_thickness"],
    )
    check_range(v["code"], f, None, CALC_ID)
    d = v["effective_depth"]
    if flange >= height or d >= height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: flange_thickness and effective_depth must be below height.",
            hint="height is the whole depth of the slab.",
        )
    if gap <= b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: rib_spacing must be above rib_width.",
            hint="Measure from centre to centre of the ribs.",
        )
    rib = height - flange
    result = {"rib_depth": rib, "spacing_use": 100.0 * gap / 1500.0, "depth_use": 100.0 * rib / (4.0 * b)}
    fits = gap <= 1500.0 * (1.0 + 1e-9) and rib <= 4.0 * b * (1.0 + 1e-9)
    if euro:
        if v["block_wall"] > 0.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: block_wall counts only in IS 456.", hint="Leave it out for EN 1992-1-1."
            )
        least = 40.0 if v["blocks"] == "yes" else max((gap - b) / 10.0, 50.0)
        result["least_flange"] = max(least, (gap - b) / 10.0)
        fits = fits and flange >= result["least_flange"] * (1.0 - 1e-9)
        result["cross_rib_gap"] = 10.0 * height
        if v["cross_rib_spacing"] is not None:
            result["cross_rib_use"] = 100.0 * v["cross_rib_spacing"] / (10.0 * height)
            fits = fits and v["cross_rib_spacing"] <= 10.0 * height * (1.0 + 1e-9)
        width = b
        ratio = 100.0 * v["steel_area"] / (b * d)
        stress = en_shear(f, ratio, d)
    else:
        result["least_rib"] = 65.0
        fits = fits and b >= 65.0 * (1.0 - 1e-9)
        width = b + v["block_wall"]
        ratio = 100.0 * v["steel_area"] / (width * d)
        stress = is_shear(f, ratio)
    result.update(
        {
            "shear_width": width,
            "steel_ratio": ratio,
            "shear_stress_limit": stress,
            "shear_strength": stress * width * d / 1e3,
            "sizes_ok": 1.0 if fits else 0.0,
        }
    )
    if not fits:
        ctx.warn(
            "size_limits",
            "At least one size is outside the limits. Then check the parts of the slab one by one, as beams with a slab between them.",
        )
    if v["shear"] is not None:
        result["utilization"] = 100.0 * v["shear"] / result["shear_strength"]
        if v["shear"] > result["shear_strength"] * (1.0 + 1e-9):
            ctx.warn("links_needed", "The rib needs links, or wider ribs near the supports.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ribbed slab: sizes and shear (EN 1992-1-1, IS 456)",
        version="1.0.0",
        summary="Limits for the ribs, the flange and the cross ribs of a ribbed or waffle slab, and the shear strength of one rib without links, to EN 1992-1-1 or IS 456:2000.",
        keywords=(
            "ribbed slab",
            "waffle slab",
            "hollow block slab",
            "rib spacing",
            "topping",
            "EN 1992-1-1",
            "IS 456",
            "Eurocode 2",
            "欧标",
            "印度规范",
            "密肋板",
            "肋间距",
        ),
        inputs=(
            Param("code", "en1992: EN 1992-1-1. is456: IS 456:2000.", kind="choice", choices=("en1992", "is456")),
            positive("rib_width", "Smallest width of a rib.", "mm", "b_w"),
            positive("rib_spacing", "Distance between the centres of the ribs.", "mm", "s"),
            positive("height", "Whole depth of the slab.", "mm", "h"),
            positive("flange_thickness", "Thickness of the slab over the ribs.", "mm", "h_f"),
            Param(
                "blocks",
                "yes: blocks stay between the ribs for good.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="ribs cast on forms that are taken away",
            ),
            zero(
                "block_wall",
                "Thickness of the wall of a hollow block on one side of the rib, for the shear strength to IS 456.",
                "mm",
                "t_b",
                "no blocks count",
            ),
            positive(
                "cross_rib_spacing", "Clear distance between the ribs across, for EN 1992-1-1.", "mm", "s_T", False
            ),
            positive("effective_depth", "Effective depth of the rib.", "mm", "d"),
            positive("steel_area", "Bars in tension in one rib, fully anchored past the section.", "mm**2", "A_s"),
            Param(
                "concrete_strength",
                "Characteristic strength: of cylinders for EN 1992-1-1, of cubes for IS 456.",
                unit="MPa",
                symbol="f_ck",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("shear", "Design shear force of one rib, for a check.", "kN", "V", False),
        ),
        outputs=(
            Output("sizes_ok", "1 if all sizes are within the limits, else 0.", "1", "k_s"),
            Output("shear_strength", "Shear strength of one rib without links.", "kN", "V_c"),
            Output("utilization", "Shear force over strength.", "percent", "η"),
            Output("rib_depth", "Depth of the rib below the flange.", "mm", "h_r"),
            Output("spacing_use", "Rib spacing over 1500 mm.", "percent", "η_s"),
            Output("depth_use", "Rib depth over four times its width.", "percent", "η_r"),
            Output("least_flange", "EN 1992-1-1: least thickness of the flange.", "mm", "h_fmin"),
            Output("cross_rib_gap", "EN 1992-1-1: largest clear distance of the ribs across.", "mm", "s_Tmax"),
            Output("cross_rib_use", "Given over largest distance.", "percent", "η_T"),
            Output("least_rib", "IS 456: least width of a rib that is cast on site.", "mm", "b_min"),
            Output("shear_width", "Width that counts for shear.", "mm", "b_v"),
            Output("steel_ratio", "Bars over this width times the depth.", "percent", "ρ"),
            Output("shear_stress_limit", "Shear strength as a stress.", "MPa", "v_c"),
        ),
        formulas=(
            "s ≤ 1500 mm, h_r = h − h_f ≤ 4·b_w",
            "EN 1992-1-1: h_fmin = max((s − b_w)/10, 50 mm), with lasting blocks 40 mm in place of 50 mm; s_Tmax = 10·h",
            "IS 456: b_w ≥ 65 mm, b_v = b_w + t_b",
            "EN 1992-1-1: v_c = max[0.12·k·(100·ρ·f_ck)^(1/3), 0.035·k^1.5·√f_ck], k = 1 + √(200/d) ≤ 2",
            "IS 456: v_c from Table 19 for ρ and f_ck",
            "V_c = v_c·b_v·d",
        ),
        assumptions=(
            "Loads spread between the ribs, so that ribs may go without the least links of beams (EN 1992-1-1, 6.2.1 (4)).",
        ),
        limitations=(
            SCOPE_EN,
            "IS 456 uses the strength of cubes and has its partial factors inside the formulas.",
            "EN 1992-1-1 uses the size limits to decide if the slab may be analysed as a solid slab. Outside them other models are allowed.",
            "The bending strength of the rib with its flange is in mechanical/R-2502 and mechanical/R-2701. Check the bending of the flange between the ribs too.",
            "IS 456 also asks for a rib along each edge.",
        ),
        sources=(
            en1992("5.3.1 (6) and 6.2.1 (4)", "Ribbed slabs."),
            en1992("6.2.2", "Shear strength without links."),
            is456("30.1 to 30.5", "Ribbed slabs."),
            is456("40.2 and Table 19", "Shear strength."),
        ),
        related=(
            "mechanical/R-3407",
            "mechanical/R-3005",
            "mechanical/R-2502",
            "mechanical/R-2702",
        ),
        formula=_formula,
    )
)
