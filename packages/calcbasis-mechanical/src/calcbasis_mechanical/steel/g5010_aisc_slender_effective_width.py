"""mechanical/G-5010 — effective width of a slender element in compression, AISC 360 section E7.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1401_aisc_compression_slenderness import COEFFICIENTS, limit

CALC_ID = "mechanical/G-5010"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_E7 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter E, section E7.1 and table "
    "E7.1, with table B4.1a",
    publisher="AISC",
    license_status="method_cited",
    section="E7, equations E7-1 to E7-5; table E7.1; table B4.1a",
    note="b_e = b when λ ≤ λ_r·√(F_y/F_cr); otherwise b_e = b·(1 − c_1·√(F_el/F_cr))·√(F_el/F_cr) with F_el "
    "= (c_2·λ_r/λ)²·F_y and c_2 = (1 − √(1 − 4c_1))/(2c_1). c_1 = 0.18 for stiffened elements other "
    "than walls of rectangular HSS, 0.20 for walls of square and rectangular HSS, 0.22 for all other "
    "elements. λ_r from table B4.1a. The member strength is P_n = F_cr·A_e (E7-1, where the 2022 "
    "edition writes F_n) with A_e = A_g − Σ(b − b_e)·t. Method cited; text not reproduced. Checked "
    "against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)

# table E7.1 case by element of table B4.1a
C1 = {"i_web": 0.18, "cover_plate": 0.18, "other_stiffened": 0.18, "hss_wall": 0.20}
C1_VALUES = (0.18, 0.20, 0.22)
ELEMENTS = tuple(k for k in COEFFICIENTS if k != "round_hss")


def c2_factor(c1: float) -> float:
    """c_2 of equation E7-4."""
    return (1.0 - math.sqrt(1.0 - 4.0 * c1)) / (2.0 * c1)


def effective_width(b: float, lam: float, lam_r: float, fy: float, fcr: float, c1: float) -> tuple[float, float, float]:
    """(b_e, F_el, λ_r·√(F_y/F_cr)) by E7-2 to E7-5."""
    edge = lam_r * math.sqrt(fy / fcr)
    fel = (c2_factor(c1) * lam_r / lam) ** 2 * fy
    if lam <= edge:
        return b, fel, edge
    root = math.sqrt(fel / fcr)
    return b * (1.0 - c1 * root) * root, fel, edge


def _formula(v, ctx):
    element, b, t = v["element"], v["width"], v["thickness"]
    fy, fcr, e = v["yield_strength"], v["critical_stress"], v["elastic_modulus"]
    if fcr > fy * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: F_cr = {fcr:g} MPa is above F_y = {fy:g} MPa; the critical stress from section E3 or E4 "
            "never exceeds F_y. No result is returned.",
            hint="Give F_cr from section E3 or E4 for the member as a whole.",
        )
    if element == "built_up_flange" and v["web_slenderness"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a built-up flange needs web_slenderness (h/t_w), which sets k_c. No result is returned.",
            hint="Give web_slenderness, the clear web depth over the web thickness.",
        )
    lam = b / t
    lam_r, _ = limit(element, e, fy, v["web_slenderness"])
    c1 = C1.get(element, 0.22)
    be, fel, edge = effective_width(b, lam, lam_r, fy, fcr, c1)
    if be < b:
        ctx.warn(
            "width_reduced",
            f"λ = {lam:.1f} is above λ_r·√(F_y/F_cr) = {edge:.1f}: only {be / b:.3f} of the width is effective.",
        )
    return {
        "effective_width": be,
        "width_ratio": be / b,
        "area_reduction": (b - be) * t,
        "slenderness": lam,
        "limit": lam_r,
        "reduction_limit": edge,
        "elastic_local_stress": fel,
        "c1": c1,
        "c2": c2_factor(c1),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of a slender compression element (AISC 360 E7.1)",
        version="1.1.0",
        summary=(
            "Effective width b_e of one plate element of a compression member by AISC 360 section E7.1, from its "
            "width-to-thickness ratio, the limit λ_r of table B4.1a and the member's critical stress F_cr. The "
            "imperfection factors c_1 and c_2 follow table E7.1 for the element type. The area lost, (b − b_e)·t, "
            "is subtracted from the gross area to get A_e for P_n = F_cr·A_e."
        ),
        keywords=(
            "AISC 360",
            "E7",
            "effective width",
            "slender element",
            "c1 c2",
            "local buckling",
            "effective area",
            "美标",
            "有效宽度",
            "薄柔板件",
            "局部屈曲",
            "有效面积",
        ),
        inputs=(
            Param(
                "element",
                "Type of element, as in table B4.1a. rolled_flange: flanges of rolled I shapes, channels and "
                "tees, legs of double angles in contact. built_up_flange: flanges of built-up I shapes. "
                "angle_leg: legs of single angles and other unstiffened elements. tee_stem: stems of tees. "
                "i_web: webs of doubly symmetric I shapes and channels. hss_wall: walls of rectangular HSS. "
                "cover_plate: cover plates between lines of fasteners or welds. other_stiffened: all other "
                "stiffened elements.",
                kind="choice",
                choices=ELEMENTS,
            ),
            Param(
                "width",
                "Width of the element as section B4.1 defines it (b, d for tee stems, h for webs).",
                unit="mm",
                symbol="b",
                **_POS,
            ),
            Param("thickness", "Thickness of the element.", unit="mm", symbol="t", **_POS),
            Param(
                "yield_strength",
                "Specified minimum yield stress. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "critical_stress",
                "Critical stress of the member from section E3 or E4 (for single angles, E3 only), found with the "
                "gross section.",
                unit="MPa",
                symbol="F_cr",
                **_POS,
            ),
            Param(
                "web_slenderness",
                "h/t_w of the web, for a built-up flange only: it sets k_c = 4/√(h/t_w), kept between 0.35 and 0.76.",
                symbol="h/t_w",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_width", "Effective width b_e.", "mm", "b_e"),
            Output("width_ratio", "b_e/b.", "1", "b_e/b"),
            Output("area_reduction", "Area to subtract from A_g, (b − b_e)·t.", "mm**2", "ΔA"),
            Output("slenderness", "Width-to-thickness ratio λ = b/t.", "1", "λ", intermediate=True),
            Output("limit", "λ_r from table B4.1a.", "1", "λ_r", intermediate=True),
            Output("reduction_limit", "λ_r·√(F_y/F_cr), above which the width is reduced.", "1", intermediate=True),
            Output("elastic_local_stress", "F_el from E7-5.", "MPa", "F_el", intermediate=True),
            Output("c1", "Imperfection factor c_1 from table E7.1.", "1", "c_1", intermediate=True),
            Output("c2", "c_2 from E7-4.", "1", "c_2", intermediate=True),
        ),
        formulas=(
            "λ ≤ λ_r·√(F_y/F_cr): b_e = b",
            "λ > λ_r·√(F_y/F_cr): b_e = b·(1 − c_1·√(F_el/F_cr))·√(F_el/F_cr)",
            "F_el = (c_2·λ_r/λ)²·F_y",
            "c_2 = (1 − √(1 − 4·c_1))/(2·c_1)",
            "c_1 = 0.18 (stiffened), 0.20 (rectangular HSS walls), 0.22 (other)",
            "A_e = A_g − Σ(b − b_e)·t, P_n = F_cr·A_e",
        ),
        assumptions=(
            "F_el is taken from E7-5; an elastic local buckling analysis, which E7 also permits, is not made.",
            "c_1 follows the element type: webs, cover plates and other stiffened elements 0.18, rectangular HSS "
            "walls 0.20, flanges, angle legs and tee stems 0.22.",
        ),
        limitations=(
            "Round HSS use E7.2 instead; see G-2105.",
            "F_cr is an input; G-2105 finds it from section E3 and sums the whole section.",
            "The 2022 edition writes the member's nominal stress as F_n; F_cr is kept here.",
        ),
        sources=(AISC_E7,),
        related=("mechanical/G-1401", "mechanical/G-2105", "mechanical/G-2101", "mechanical/G-2102"),
        formula=_formula,
    )
)
