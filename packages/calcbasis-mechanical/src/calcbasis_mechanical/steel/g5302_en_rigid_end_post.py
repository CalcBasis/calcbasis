"""mechanical/G-5302 — EN 1993-1-5 rigid end post of a plate girder."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5302"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="9.3.1(2) and (3), figures 5.1 and 9.6 (2006 edition with corrigendum AC:2009)",
    note="Each double-sided stiffener of flats in a rigid end post needs a cross-sectional area of at least "
    "4·h_w·t²/e, with e the centre-to-centre distance of the stiffeners and e > 0.1·h_w; a rolled section used "
    "as end post needs a section modulus of at least 4·h_w·t² about a horizontal axis perpendicular to the web. "
    "Method cited; text not reproduced. Checked against the text of EN 1993-1-5:2006 (BS EN copy with the "
    "corrigendum) on 2026-12-18.",
)


def _formula(v, ctx):
    hw, t = v["web_depth"], v["web_thickness"]
    e, area, modulus = v["stiffener_distance"], v["stiffener_area"], v["section_modulus"]
    out = {"minimum_distance": 0.1 * hw, "required_section_modulus": 4.0 * hw * t**2}
    if e is None and modulus is None:
        raise CalcError(
            "invalid_value",
            "Give the distance between the two stiffeners of the end post, or the section modulus of a "
            "rolled section used as end post.",
            hint="Enter stiffener_distance for an end post of two double-sided stiffeners, or "
            "section_modulus for an inserted rolled section.",
        )
    if e is not None:
        out["required_area"] = 4.0 * hw * t**2 / e
        if e <= 0.1 * hw:
            ctx.warn(
                "stiffeners_too_close",
                f"The distance between the stiffeners, {e:.0f} mm, has to be more than 0.1·h_w = "
                f"{0.1 * hw:.0f} mm for the end post to count as rigid.",
            )
        if area is not None:
            out["area_utilization"] = out["required_area"] / area
            if out["area_utilization"] > 1.0:
                ctx.warn(
                    "stiffener_area_too_small",
                    f"Each double-sided stiffener needs {out['required_area']:.0f} mm²; {area:.0f} mm² is provided.",
                )
    if modulus is not None:
        out["modulus_utilization"] = out["required_section_modulus"] / modulus
        if out["modulus_utilization"] > 1.0:
            ctx.warn(
                "section_modulus_too_small",
                f"The end-post section needs a section modulus of {out['required_section_modulus']:.0f} mm³; "
                f"{modulus:.0f} mm³ is provided.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 rigid end post of a plate girder",
        version="1.0.0",
        summary=(
            "Minimum size of a rigid end post, which lets the end panel of a plate girder web develop its "
            "post-buckling shear resistance, to EN 1993-1-5 clause 9.3.1. For an end post of two double-sided "
            "stiffeners: area of each at least 4·h_w·t²/e with their distance e more than 0.1·h_w. For a rolled "
            "section used as end post: section modulus at least 4·h_w·t²."
        ),
        keywords=(
            "rigid end post",
            "end post plate girder",
            "end stiffener area",
            "EN 1993-1-5 clause 9.3.1",
            "anchorage of tension field at girder end",
            "刚性端柱",
            "板梁端部加劲肋",
            "端柱最小面积",
            "欧标支承加劲肋",
        ),
        inputs=(
            Param("web_depth", "Clear depth of the web.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t", **_POS),
            Param(
                "stiffener_distance",
                "Centre-to-centre distance between the two double-sided stiffeners of the end post.",
                unit="mm",
                symbol="e",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_area",
                "Cross-sectional area of each double-sided stiffener (both flats together).",
                unit="mm**2",
                symbol="A_e",
                required=False,
                **_POS,
            ),
            Param(
                "section_modulus",
                "Section modulus of a rolled section used as end post, for bending about a horizontal axis "
                "perpendicular to the web.",
                unit="mm**3",
                symbol="W",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("required_area", "Minimum area of each double-sided stiffener.", "mm**2", "A_e,min"),
            Output("area_utilization", "Required area divided by the area provided.", "1", "A_e,min/A_e"),
            Output("minimum_distance", "Distance that e has to exceed.", "mm", "e_min"),
            Output("required_section_modulus", "Minimum section modulus of a rolled end post.", "mm**3", "W_min"),
            Output("modulus_utilization", "Required section modulus divided by that provided.", "1", "W_min/W"),
        ),
        formulas=(
            "A_e,min = 4·h_w·t²/e",
            "e_min = 0.1·h_w",
            "W_min = 4·h_w·t²",
        ),
        assumptions=(
            "The end post is either two double-sided transverse stiffeners of flats that form the flanges of "
            "a short beam of length h_w, with the web strip between them as its web, or a rolled section "
            "connected to the end of the web.",
        ),
        limitations=(
            "The end post also acts as a bearing stiffener and has to carry the support reaction (clause "
            "9.4); that check is not part of this calculation.",
            "A girder end with a single double-sided stiffener is a non-rigid end post; use that option in G-5101.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5101", "mechanical/G-5305", "mechanical/G-5206"),
        formula=_formula,
    )
)
