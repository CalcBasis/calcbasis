"""mechanical/G-1402 — width-to-thickness limits λp and λr of elements in flexure, AISC 360 table B4.1b."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1402"

# element: (coefficient of λ_p, coefficient of λ_r) on √(E/F_y); round HSS and built-up flanges are handled apart
COEFFICIENTS = {
    "rolled_flange": (0.38, 1.0),
    "built_up_flange": (0.38, 0.95),
    "angle_leg": (0.54, 0.91),
    "minor_axis_flange": (0.38, 1.0),
    "tee_stem": (0.84, 1.52),
    "i_web": (3.76, 5.70),
    "hss_flange": (1.12, 1.40),
    "cover_plate": (1.12, 1.40),
    "box_flange": (1.12, 1.49),
    "hss_web": (2.42, 5.70),
    "round_hss": (0.07, 0.31),
}

AISC_B4 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, section B4.1 and table B4.1b "
    "(width-to-thickness ratios of compression elements, members subject to flexure)",
    publisher="AISC",
    license_status="method_cited",
    note="Limiting ratios λ_p (compact to noncompact) and λ_r (noncompact to slender). Method cited; the table "
    "is not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def limits(element: str, e: float, fy: float, web_ratio: float | None) -> tuple[float, float, float | None]:
    """λ_p, λ_r and, for a built-up flange, the factor k_c."""
    cp, cr = COEFFICIENTS[element]
    if element == "round_hss":
        return cp * e / fy, cr * e / fy, None
    root = math.sqrt(e / fy)
    if element == "built_up_flange":
        kc = min(0.76, max(0.35, 4.0 / math.sqrt(web_ratio)))
        return cp * root, cr * math.sqrt(kc * e / (0.7 * fy)), kc
    return cp * root, cr * root, None


def _formula(v, ctx):
    element, ratio = v["element"], v["width_to_thickness"]
    if element == "built_up_flange" and v["web_slenderness"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a built-up flange needs web_slenderness (h/t_w of the web), which sets the factor k_c.",
            hint="Give web_slenderness, the clear web depth over the web thickness.",
        )
    lam_p, lam_r, kc = limits(element, v["elastic_modulus"], v["yield_strength"], v["web_slenderness"])
    state = 0.0 if ratio <= lam_p else 1.0 if ratio <= lam_r else 2.0
    out = {"limit_compact": lam_p, "limit_noncompact": lam_r, "element_class": state}
    if kc is not None:
        out["kc"] = kc
    if state == 1.0:
        ctx.warn(
            "noncompact_element",
            f"The ratio {ratio:g} is between λ_p = {lam_p:.1f} and λ_r = {lam_r:.1f}: the element is noncompact, "
            "and the flexural strength is below the plastic moment (AISC 360 sections F3 to F8).",
        )
    elif state == 2.0:
        ctx.warn(
            "slender_element",
            f"The ratio {ratio:g} is above λ_r = {lam_r:.1f}: the element is slender, and local buckling "
            "governs the flexural strength (AISC 360 sections F3 to F8).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compact and noncompact limits λp, λr in flexure (AISC 360 B4.1b)",
        version="1.1.0",
        summary=(
            "Limiting width-to-thickness ratios λ_p and λ_r of a compression element of a steel beam by AISC "
            "360 table B4.1b, and whether the element is compact, noncompact or slender. It covers flanges of "
            "rolled and built-up I shapes, angle legs, flanges bent about the minor axis, tee stems, webs of "
            "doubly symmetric I shapes, flanges and webs of rectangular HSS and box sections, and round HSS. A "
            "beam whose flange and web are both compact can reach the plastic moment (section F2)."
        ),
        keywords=(
            "AISC 360",
            "table B4.1b",
            "compact section",
            "noncompact",
            "slender element",
            "width to thickness ratio",
            "lambda p",
            "lambda r",
            "local buckling flexure",
            "美标",
            "宽厚比",
            "受弯构件宽厚比",
            "厚实截面",
            "非厚实截面",
            "薄柔截面",
            "局部屈曲",
        ),
        inputs=(
            Param(
                "element",
                "Type of element. rolled_flange: flanges of rolled I shapes, channels and tees (b/t, with b half "
                "the flange width of an I shape). built_up_flange: flanges of doubly symmetric built-up I shapes "
                "(needs web_slenderness). angle_leg: legs of single angles. minor_axis_flange: flanges of I "
                "shapes and channels bent about the minor axis. tee_stem: stems of tees (d/t). i_web: webs of "
                "doubly symmetric I shapes and channels (h/t_w). hss_flange: flanges of rectangular HSS (b/t). "
                "cover_plate: flange cover plates and diaphragm plates between lines of fasteners or welds (b/t). "
                "box_flange: flanges of box sections (b/t). "
                "hss_web: webs of rectangular HSS and boxes (h/t). round_hss: round HSS (D/t).",
                kind="choice",
                choices=tuple(COEFFICIENTS),
            ),
            Param(
                "width_to_thickness",
                "Width-to-thickness ratio of the element as defined in section B4.1 (D/t for round HSS).",
                symbol="λ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress, for example 50 ksi (345 MPa) for ASTM A992. No default: it "
                "depends on the steel.",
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
        ),
        outputs=(
            Output("element_class", "0: compact; 1: noncompact; 2: slender.", "1"),
            Output("limit_compact", "Limit λ_p between compact and noncompact.", "1", "λ_p"),
            Output("limit_noncompact", "Limit λ_r between noncompact and slender.", "1", "λ_r"),
            Output("kc", "Factor k_c of a built-up flange.", "1", "k_c", intermediate=True),
        ),
        formulas=(
            "flange of a rolled I shape, channel or tee: λ_p = 0.38·√(E/F_y), λ_r = 1.0·√(E/F_y)",
            "flange of a built-up I shape: λ_p = 0.38·√(E/F_y), λ_r = 0.95·√(k_c·E/F_L)",
            "k_c = 4/√(h/t_w), 0.35 ≤ k_c ≤ 0.76, F_L = 0.7·F_y",
            "leg of a single angle: 0.54·√(E/F_y), 0.91·√(E/F_y)",
            "stem of a tee: 0.84·√(E/F_y), 1.52·√(E/F_y)",
            "web of a doubly symmetric I shape or channel: 3.76·√(E/F_y), 5.70·√(E/F_y)",
            "flange of a rectangular HSS: 1.12·√(E/F_y), 1.40·√(E/F_y)",
            "flange cover plate or diaphragm plate: 1.12·√(E/F_y), 1.40·√(E/F_y)",
            "flange of a box: 1.12·√(E/F_y), 1.49·√(E/F_y)",
            "web of a rectangular HSS or box: 2.42·√(E/F_y), 5.70·√(E/F_y)",
            "round HSS: λ_p = 0.07·E/F_y, λ_r = 0.31·E/F_y",
        ),
        assumptions=(
            "For a built-up flange F_L = 0.7·F_y, which holds for major-axis bending of doubly symmetric shapes "
            "and of singly symmetric shapes with S_xt/S_xc ≥ 0.7.",
        ),
        limitations=(
            "Webs of singly symmetric I shapes have limits that depend on the plastic and elastic neutral axes "
            "and are not covered.",
            "Members in axial compression use table B4.1a (G-1401); seismic limits are in AISC 341.",
        ),
        sources=(AISC_B4,),
        related=("mechanical/G-1401", "mechanical/G-3001", "mechanical/G-1201"),
        formula=_formula,
    )
)
