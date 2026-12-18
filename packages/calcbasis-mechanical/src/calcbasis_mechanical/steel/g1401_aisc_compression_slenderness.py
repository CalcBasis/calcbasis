"""mechanical/G-1401 — width-to-thickness limit λr of elements in axial compression, AISC 360 table B4.1a."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1401"

# element: coefficient on √(E/F_y); round HSS and built-up flanges are handled apart
COEFFICIENTS = {
    "rolled_flange": 0.56,
    "built_up_flange": 0.64,
    "angle_leg": 0.45,
    "tee_stem": 0.75,
    "i_web": 1.49,
    "hss_wall": 1.40,
    "cover_plate": 1.40,
    "other_stiffened": 1.49,
    "round_hss": 0.11,
}

AISC_B4 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, section B4.1 and table B4.1a "
    "(width-to-thickness ratios of compression elements, members subject to axial compression)",
    publisher="AISC",
    license_status="method_cited",
    note="Limiting ratios λ_r between nonslender and slender elements. Method cited; the table is not "
    "reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def limit(element: str, e: float, fy: float, web_ratio: float | None) -> tuple[float, float | None]:
    """λ_r and, for a built-up flange, the factor k_c."""
    if element == "round_hss":
        return 0.11 * e / fy, None
    if element == "built_up_flange":
        kc = min(0.76, max(0.35, 4.0 / math.sqrt(web_ratio)))
        return 0.64 * math.sqrt(kc * e / fy), kc
    return COEFFICIENTS[element] * math.sqrt(e / fy), None


def _formula(v, ctx):
    element, ratio = v["element"], v["width_to_thickness"]
    if element == "built_up_flange" and v["web_slenderness"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a built-up flange needs web_slenderness (h/t_w of the web), which sets the factor k_c.",
            hint="Give web_slenderness, the clear web depth over the web thickness.",
        )
    lam_r, kc = limit(element, v["elastic_modulus"], v["yield_strength"], v["web_slenderness"])
    out = {"limit": lam_r, "ratio_to_limit": ratio / lam_r, "slender": 1.0 if ratio > lam_r else 0.0}
    if kc is not None:
        out["kc"] = kc
    if ratio > lam_r:
        ctx.warn(
            "slender_element",
            f"The ratio {ratio:g} is above λ_r = {lam_r:.1f}: the element is slender, and the member's "
            "compressive strength must be reduced for local buckling (AISC 360 section E7).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slender element limit λr in compression (AISC 360 B4.1a)",
        version="1.0.0",
        summary=(
            "Limiting width-to-thickness ratio λ_r of a plate element of a steel member in axial compression "
            "by AISC 360 table B4.1a, and whether the element is nonslender or slender. It covers flanges of "
            "rolled and built-up I shapes, angle legs, tee stems, webs, walls of rectangular HSS, cover plates "
            "and round HSS. A member with any slender element needs the local buckling reduction of section E7."
        ),
        keywords=(
            "AISC 360",
            "table B4.1a",
            "width to thickness ratio",
            "slender element",
            "nonslender",
            "local buckling",
            "b/t limit",
            "lambda r",
            "美标",
            "宽厚比",
            "宽厚比限值",
            "薄柔板件",
            "局部屈曲",
            "受压板件",
        ),
        inputs=(
            Param(
                "element",
                "Type of element. rolled_flange: flanges of rolled I shapes, channels and tees, and legs of "
                "double angles in continuous contact (b/t). built_up_flange: flanges of built-up I shapes (b/t). "
                "angle_leg: legs of single angles and other unstiffened elements (b/t). tee_stem: stems of tees "
                "(d/t). i_web: webs of doubly symmetric I shapes and channels (h/t_w). hss_wall: walls of "
                "rectangular HSS (b/t). cover_plate: flange cover plates between lines of fasteners or welds "
                "(b/t). other_stiffened: all other stiffened elements (b/t). round_hss: round HSS (D/t).",
                kind="choice",
                choices=tuple(COEFFICIENTS),
            ),
            Param(
                "width_to_thickness",
                "Width-to-thickness ratio of the element as the table defines it (b/t, h/t_w or D/t).",
                symbol="λ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by the Specification have yield stresses of about 36 to 100 ksi.",
            ),
            Param(
                "web_slenderness",
                "h/t_w of the web, for a built-up flange only: it sets k_c = 4/√(h/t_w), kept between 0.35 and 0.76.",
                symbol="h/t_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("limit", "Limiting ratio between nonslender and slender.", "1", "λ_r"),
            Output("ratio_to_limit", "λ/λ_r; above 1 the element is slender.", "1"),
            Output("slender", "1 when the element is slender, 0 when nonslender.", "1"),
            Output("kc", "Factor k_c of a built-up flange.", "1", "k_c", intermediate=True),
        ),
        formulas=(
            "λ_r = C·√(E/F_y),   C by element type (0.56, 0.45, 0.75, 1.49, 1.40)",
            "built-up flange: λ_r = 0.64·√(k_c·E/F_y),   k_c = 4/√(h/t_w), 0.35 ≤ k_c ≤ 0.76",
            "round HSS: λ_r = 0.11·E/F_y",
            "slender when λ > λ_r",
        ),
        assumptions=("The member is in uniform axial compression.",),
        limitations=(
            "Compression members only; the limits for flexure (table B4.1b) are a separate check.",
            "It classifies one element; a member is slender if any of its elements is.",
        ),
        sources=(AISC_B4,),
        related=("mechanical/G-2101", "mechanical/G-1403", "mechanical/G-1201", "mechanical/G-1202"),
        formula=_formula,
    )
)
